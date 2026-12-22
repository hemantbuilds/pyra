"""Device Broker facade — permission, policy, tools, audit."""

from __future__ import annotations

import secrets
import shutil
import subprocess
import threading
import time
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any, Callable, FrozenSet, Optional

from .audit import AuditLog, new_operation_id
from .paths import PathJailError, resolve_in_roots
from .approval import ApprovalStore
from .reservation import DeviceReservationStore, composite_identity
from .store import BrokerStateStore
from .permissions import (
    ENGINEERING_OS_L2_TOOLS,
    ENGINEERING_OS_L3_TOOLS,
    ENGINEERING_OS_PRINCIPAL,
    MAX_GRANTABLE,
    PHASE3_MAX_GRANTABLE,
    PermissionLevel,
    level_allowed,
)
from .policy import BrokerPolicy
from .tools.registry import ToolRegistry, build_default_registry
from .types import AuditStatus, CallContext, ToolResult


@dataclass(frozen=True)
class BrokerSession:
    """Broker-issued trusted session (Phase 6.1). Opaque session_id is the trust root."""

    session_id: str
    principal: str
    client_name: str
    max_level: PermissionLevel
    l2_tools: FrozenSet[str] = field(default_factory=frozenset)
    l3_tools: FrozenSet[str] = field(default_factory=frozenset)
    created_at: float = 0.0
    expires_at: float = 0.0
    project_scope: Optional[str] = None
    resource_scope: Optional[str] = None
    revoked_at: Optional[float] = None


class DeviceBroker:
    def __init__(
        self,
        policy: BrokerPolicy,
        *,
        audit: AuditLog | None = None,
        project_resolver: Callable[[], Optional[dict[str, Any]]] | None = None,
    ):
        self.policy = policy
        self.policy.ensure_base_dirs()
        audit_path = self.policy.work_root / "broker_audit.db"
        self.audit = audit or AuditLog(audit_path)
        self._project_resolver = project_resolver
        self._extra_read_roots: list[Path] = list(policy.extra_roots)
        self._forced_project_id: Optional[str] = None
        # Injectable backends for tests (Phase 6). Production uses real subprocess/serial.
        self._build_runner = None  # Callable[[list[str], Path, float, dict], dict]
        self._serial_backend = None  # Callable[..., dict]
        self._sessions: dict[str, BrokerSession] = {}
        self._build_locks: dict[str, threading.Lock] = {}
        self._build_locks_guard = threading.Lock()
        self.state = BrokerStateStore(self.policy.work_root / "broker_state.db")
        self.approvals = ApprovalStore(self.state)
        self.reservations = DeviceReservationStore(self.policy.work_root / "broker_reservations.db")
        self._device_identity_map: dict[str, str] = {}
        self.session_ttl_s = 8 * 3600.0
        # Injectable L3 backends for tests (fail-closed when unset).
        self._program_runner = None
        self._erase_runner = None
        self.registry: ToolRegistry = build_default_registry(self)
        try:
            self.reservations.recover_stale()
        except PermissionError:
            pass
        self.recover_uncertain_operations()

    def close(self) -> None:
        self.audit.close()
        self.state.close()
        self.reservations.close()
        self._sessions.clear()

    def create_client(
        self,
        *,
        principal: str = "master",
        client: str = "master",
        max_level: str = "L1",
        l2_tools: FrozenSet[str] | set[str] | None = None,
        l3_tools: FrozenSet[str] | set[str] | None = None,
    ):
        """
        Create a BrokerClient with a Broker-issued session.

        L2/L3 tools are authorized only when listed for this session.
        Spoofing ``principal`` on CallContext without this session_id cannot obtain L2/L3.
        L3 tool execution additionally requires a Broker-minted approval token.
        """
        from .client import BrokerClient

        try:
            ml = PermissionLevel.parse(max_level)
        except ValueError:
            ml = PermissionLevel.L0
        if ml > MAX_GRANTABLE:
            ml = MAX_GRANTABLE
        tools_l2 = frozenset(l2_tools or ())
        tools_l3 = frozenset(l3_tools or ())
        if tools_l2 and ml < PermissionLevel.L2:
            raise ValueError("l2_tools require max_level >= L2")
        if tools_l3 and ml < PermissionLevel.L3:
            raise ValueError("l3_tools require max_level >= L3")
        # Generic agents / non-engineering principals never receive L3 grants.
        if tools_l3 and principal != ENGINEERING_OS_PRINCIPAL:
            raise PermissionError("L3 tool grants are reserved for engineering_os")
        sid = secrets.token_hex(16)
        now = time.time()
        session = BrokerSession(
            session_id=sid,
            principal=principal,
            client_name=client,
            max_level=ml,
            l2_tools=tools_l2,
            l3_tools=tools_l3,
            created_at=now,
            expires_at=now + float(self.session_ttl_s),
        )
        self.state.put_session({
            "session_id": sid,
            "principal": principal,
            "client_name": client,
            "max_level": int(ml),
            "l2_tools": tools_l2,
            "l3_tools": tools_l3,
            "project_scope": None,
            "resource_scope": None,
            "created_at": session.created_at,
            "expires_at": session.expires_at,
            "revoked_at": None,
        })
        self._sessions[sid] = session
        return BrokerClient(
            self,
            session_id=sid,
            default_principal=principal,
            default_client=client,
            default_max_level=ml.label(),
        )

    def create_engineering_client(self):
        """Trusted Engineering OS client with explicit L2 + L3 tool allowlists."""
        return self.create_client(
            principal=ENGINEERING_OS_PRINCIPAL,
            client="engineering_os",
            max_level="L3",
            l2_tools=ENGINEERING_OS_L2_TOOLS,
            l3_tools=ENGINEERING_OS_L3_TOOLS,
        )

    def mint_programming_approval(self, **kwargs):
        """Mint a Broker-owned programming approval (never agent-minted)."""
        return self.approvals.mint(operation="program_firmware", **kwargs)

    def mint_erase_approval(self, **kwargs):
        """Mint a Broker-owned erase approval (separate from programming)."""
        return self.approvals.mint(operation="erase_flash", erase_required=True, **kwargs)

    def _load_session(self, session_id: str) -> Optional[BrokerSession]:
        try:
            row = self.state.get_session(session_id)
        except PermissionError:
            return None
        if row is None:
            return None
        now = time.time()
        if row.get("revoked_at") is not None:
            return None
        if now > float(row["expires_at"]):
            return None
        session = BrokerSession(
            session_id=row["session_id"],
            principal=row["principal"],
            client_name=row["client_name"],
            max_level=PermissionLevel.parse(int(row["max_level"])),
            l2_tools=frozenset(row["l2_tools"]),
            l3_tools=frozenset(row["l3_tools"]),
            created_at=float(row["created_at"]),
            expires_at=float(row["expires_at"]),
            project_scope=row.get("project_scope"),
            resource_scope=row.get("resource_scope"),
            revoked_at=row.get("revoked_at"),
        )
        self._sessions[session_id] = session
        return session

    def recover_uncertain_operations(self) -> list[str]:
        """Mark in-progress operations as uncertain after restart. Never treat as success."""
        recovered: list[str] = []
        try:
            unfinished = self.audit.unfinished_operations()
        except Exception:
            return recovered
        for event in unfinished:
            op_id = str(event.get("operation_id") or "")
            if not op_id:
                continue
            self.audit.record(
                operation_id=op_id,
                status=AuditStatus.UNCERTAIN,
                principal=str(event.get("principal") or "broker"),
                client=str(event.get("client") or "broker"),
                tool=str(event.get("tool") or "unknown"),
                level=str(event.get("level") or "?"),
                args={},
                project_id=event.get("project_id"),
                error="operation outcome uncertain after process restart; not treated as success and not retried",
            )
            recovered.append(op_id)
        return recovered

    def revoke_session(self, session_id: str) -> bool:
        self._sessions.pop(session_id, None)
        return self.state.revoke_session(session_id)

    def resolve_device_identity(self, device: str) -> str:
        if device in self._device_identity_map:
            return self._device_identity_map[device]
        from .tools.discovery_tools import _serial_sysfs_usb

        info = {}
        try:
            info = _serial_sysfs_usb(Path(device))
        except Exception:
            info = {}
        if info.get("vid") and info.get("pid"):
            return composite_identity(
                vid=str(info.get("vid") or ""),
                pid=str(info.get("pid") or ""),
                serial=str(info.get("serial") or ""),
                busnum=str(info.get("busnum") or ""),
                devpath=str(info.get("devpath") or ""),
                sysfs_path=str(info.get("sysfs_path") or ""),
                device_class=str(info.get("bDeviceClass") or ""),
            )
        if self._serial_backend is not None or self._program_runner is not None:
            return composite_identity(sysfs_path=f"testpath:{device}")
        raise PermissionError(f"unable to resolve stable device identity for {device}")

    def workspace_build_lock(self, workspace_key: str) -> threading.Lock:
        with self._build_locks_guard:
            lock = self._build_locks.get(workspace_key)
            if lock is None:
                lock = threading.Lock()
                self._build_locks[workspace_key] = lock
            return lock

    def set_project_resolver(self, fn: Callable[[], Optional[dict[str, Any]]]) -> None:
        self._project_resolver = fn

    def add_extra_root(self, path: Path | str) -> None:
        self._extra_read_roots.append(Path(path).expanduser().resolve())

    def current_project(self) -> Optional[dict[str, Any]]:
        if self._project_resolver:
            try:
                return self._project_resolver()
            except Exception:
                return None
        return None

    def current_project_id(self) -> Optional[str]:
        if self._forced_project_id:
            return self._forced_project_id
        proj = self.current_project()
        return proj["id"] if proj else None

    def approved_roots(self, *, write: bool = False) -> list[Path]:
        """
        Resolve filesystem roots for the current call.

        Write roots: active project workspace (+ explicit extra roots if writable).
        Read roots: project workspace, project tree, global/, extra roots.
        """
        roots: list[Path] = []
        proj = self.current_project()
        if proj:
            ws = Path(proj.get("workspace_path") or "")
            if ws:
                ws.mkdir(parents=True, exist_ok=True)
                roots.append(ws.resolve())
            proj_root = self.policy.projects_root() / proj["id"]
            if proj_root.exists():
                if write:
                    # Phase 4: allow engineering artifacts/reports under the active project
                    for sub in ("artifacts", "reports"):
                        d = proj_root / sub
                        d.mkdir(parents=True, exist_ok=True)
                        roots.append(d.resolve())
                else:
                    roots.append(proj_root.resolve())

        global_root = self.policy.global_root()
        global_root.mkdir(parents=True, exist_ok=True)
        if write:
            # Global is writable for controlled shared assets when no project — or always as secondary root
            roots.append(global_root.resolve())
        else:
            roots.append(global_root.resolve())

        for r in self._extra_read_roots:
            rp = Path(r).resolve()
            if rp not in roots:
                roots.append(rp)

        # Deduplicate while preserving order
        seen: set[str] = set()
        out: list[Path] = []
        for r in roots:
            key = str(r)
            if key not in seen:
                seen.add(key)
                out.append(r)
        return out

    def list_tools(self) -> list[dict[str, Any]]:
        return self.registry.mcp_list()

    def invoke(
        self,
        tool_name: str,
        arguments: dict[str, Any] | None = None,
        *,
        ctx: CallContext | None = None,
    ) -> ToolResult:
        ctx = ctx or CallContext()
        args = dict(arguments or {})
        op_id = new_operation_id()
        project_id = ctx.project_id or self.current_project_id()
        self._forced_project_id = project_id
        self._call_principal = ctx.principal

        self.audit.record(
            operation_id=op_id,
            status=AuditStatus.REQUESTED,
            principal=ctx.principal,
            client=ctx.client,
            tool=tool_name,
            level="?",
            args=args,
            project_id=project_id,
            approval_id=ctx.approval_id,
        )

        spec = self.registry.get(tool_name)
        if spec is None:
            # Explicit denial for dangerous reserved names
            denied = self._deny(
                op_id, ctx, tool_name, "L3", args, project_id,
                f"unknown or unregistered tool: {tool_name}",
            )
            return denied

        required = spec.level
        try:
            max_level = PermissionLevel.parse(ctx.max_level)
        except ValueError:
            max_level = PermissionLevel.L0

        # Cap claimed max_level at grantable ceiling.
        if max_level > MAX_GRANTABLE:
            max_level = MAX_GRANTABLE

        # Phase 6.1 / 7 — principal isolation for L2+: require Broker-issued session
        # with an explicit tool grant. Caller-supplied principal strings are not trust.
        session: Optional[BrokerSession] = None
        if ctx.session_id:
            session = self._load_session(ctx.session_id)
            if session is None:
                return self._deny(
                    op_id, ctx, tool_name, required.label(), args, project_id,
                    "permission denied: unknown, expired or revoked session",
                )
            claimed_principal = (ctx.principal or "").strip()
            claimed_client = (ctx.client or "").strip()
            if claimed_principal and claimed_principal != session.principal:
                return self._deny(
                    op_id, ctx, tool_name, required.label(), args, project_id,
                    "permission denied: session principal mismatch",
                )
            if claimed_client and claimed_client != session.client_name:
                return self._deny(
                    op_id, ctx, tool_name, required.label(), args, project_id,
                    "permission denied: session client mismatch",
                )
            ctx = replace(ctx, principal=session.principal, client=session.client_name)
            self._call_principal = ctx.principal
        if session is not None and max_level > session.max_level:
            max_level = session.max_level
        if session is not None and session.project_scope and project_id and session.project_scope != project_id:
            return self._deny(
                op_id, ctx, tool_name, required.label(), args, project_id,
                "permission denied: session project scope mismatch",
            )

        if required >= PermissionLevel.L3:
            if session is None:
                return self._deny(
                    op_id, ctx, tool_name, required.label(), args, project_id,
                    f"permission denied: {tool_name} requires trusted L3 session "
                    f"(principal string alone is insufficient)",
                )
            if tool_name not in session.l3_tools:
                return self._deny(
                    op_id, ctx, tool_name, required.label(), args, project_id,
                    f"permission denied: {tool_name} is not on this session's L3 allowlist",
                )
            try:
                self.approvals.validate_and_consume(
                    token_id=ctx.approval_id or args.get("approval_id"),
                    operation=tool_name,
                    project_id=project_id,
                    board_id=str(args.get("board_id") or ""),
                    device_identity=str(args.get("device_identity") or ""),
                    artifact_sha256=str(args.get("artifact_sha256") or ""),
                    programmer=str(args.get("programmer") or ""),
                    memory_address=str(args.get("memory_address") or ""),
                    erase_required=bool(args.get("erase_required", tool_name == "erase_flash")),
                )
            except PermissionError as exc:
                return self._deny(
                    op_id, ctx, tool_name, required.label(), args, project_id,
                    f"permission denied: {exc}",
                )
        elif required >= PermissionLevel.L2:
            if session is None:
                return self._deny(
                    op_id, ctx, tool_name, required.label(), args, project_id,
                    f"permission denied: {tool_name} requires trusted L2 session "
                    f"(principal string alone is insufficient)",
                )
            if tool_name not in session.l2_tools:
                return self._deny(
                    op_id, ctx, tool_name, required.label(), args, project_id,
                    f"permission denied: {tool_name} is not on this session's L2 allowlist",
                )

        if not level_allowed(required, max_level):
            return self._deny(
                op_id, ctx, tool_name, required.label(), args, project_id,
                f"permission denied: {tool_name} requires {required.label()}, "
                f"caller max_level={max_level.label()} "
                f"(ceiling {MAX_GRANTABLE.label()})",
            )

        self.audit.record(
            operation_id=op_id,
            status=AuditStatus.VALIDATED,
            principal=ctx.principal,
            client=ctx.client,
            tool=tool_name,
            level=required.label(),
            args=args,
            project_id=project_id,
            approval_id=ctx.approval_id,
        )
        self.audit.record(
            operation_id=op_id,
            status=AuditStatus.EXECUTING,
            principal=ctx.principal,
            client=ctx.client,
            tool=tool_name,
            level=required.label(),
            args=args,
            project_id=project_id,
        )

        started = time.monotonic()
        try:
            data = spec.handler(**args)
            duration_ms = (time.monotonic() - started) * 1000.0
            self.audit.record(
                operation_id=op_id,
                status=AuditStatus.COMPLETED,
                principal=ctx.principal,
                client=ctx.client,
                tool=tool_name,
                level=required.label(),
                args=args,
                project_id=project_id,
                result={"ok": True, "keys": list(data.keys()) if isinstance(data, dict) else []},
                duration_ms=duration_ms,
            )
            speech = self._speech_ok(tool_name, data)
            return ToolResult(
                ok=True,
                tool=tool_name,
                status="completed",
                level=required.label(),
                data=data if isinstance(data, dict) else {"value": data},
                operation_id=op_id,
                project_id=project_id,
                speech=speech,
            )
        except (PathJailError, PermissionError, FileExistsError, ValueError, FileNotFoundError, TimeoutError) as exc:
            duration_ms = (time.monotonic() - started) * 1000.0
            msg = str(exc)
            is_deny = isinstance(exc, (PathJailError, PermissionError))
            self.audit.record(
                operation_id=op_id,
                status=AuditStatus.DENIED if is_deny else AuditStatus.FAILED,
                principal=ctx.principal,
                client=ctx.client,
                tool=tool_name,
                level=required.label(),
                args=args,
                project_id=project_id,
                error=msg,
                duration_ms=duration_ms,
            )
            status = "denied" if is_deny else "failed"
            return ToolResult(
                ok=False,
                tool=tool_name,
                status=status,
                level=required.label(),
                error=msg,
                operation_id=op_id,
                project_id=project_id,
                speech=f"Device Broker {status}: {msg}",
            )
        except Exception as exc:  # noqa: BLE001
            duration_ms = (time.monotonic() - started) * 1000.0
            msg = f"{type(exc).__name__}: {exc}"
            self.audit.record(
                operation_id=op_id,
                status=AuditStatus.FAILED,
                principal=ctx.principal,
                client=ctx.client,
                tool=tool_name,
                level=required.label(),
                args=args,
                project_id=project_id,
                error=msg,
                duration_ms=duration_ms,
            )
            return ToolResult(
                ok=False,
                tool=tool_name,
                status="failed",
                level=required.label(),
                error=msg,
                operation_id=op_id,
                project_id=project_id,
                speech=f"Device Broker failed: {msg}",
            )
        finally:
            self._forced_project_id = None
            self._call_principal = ""

    def _deny(
        self,
        op_id: str,
        ctx: CallContext,
        tool_name: str,
        level: str,
        args: dict,
        project_id: Optional[str],
        message: str,
    ) -> ToolResult:
        self.audit.record(
            operation_id=op_id,
            status=AuditStatus.DENIED,
            principal=ctx.principal,
            client=ctx.client,
            tool=tool_name,
            level=level,
            args=args,
            project_id=project_id,
            error=message,
            approval_id=ctx.approval_id,
        )
        return ToolResult(
            ok=False,
            tool=tool_name,
            status="denied",
            level=level,
            error=message,
            operation_id=op_id,
            project_id=project_id,
            speech=f"Denied: {message}",
        )

    def _speech_ok(self, tool_name: str, data: Any) -> str:
        if tool_name == "list_directory" and isinstance(data, dict):
            return f"Listed {data.get('count', 0)} entries in {data.get('path')}."
        if tool_name == "read_text_file" and isinstance(data, dict):
            return f"Read {data.get('bytes_read', 0)} bytes from {data.get('path')}."
        if tool_name == "create_directory" and isinstance(data, dict):
            return f"Created directory {data.get('path')}."
        if tool_name == "write_text_file" and isinstance(data, dict):
            return f"Wrote {data.get('bytes_written', 0)} bytes to {data.get('path')}."
        if tool_name == "get_system_info" and isinstance(data, dict):
            return f"Host OS: {data.get('system')} {data.get('release')} ({data.get('machine')})."
        if tool_name == "get_available_toolchains" and isinstance(data, dict):
            return f"Found {len(data.get('found') or [])} toolchain binaries on PATH."
        if tool_name == "run_allowed_command" and isinstance(data, dict):
            return f"Command exited {data.get('exit_code')} in {data.get('duration_ms')} ms."
        if tool_name == "west_build" and isinstance(data, dict):
            return (
                f"West build exited {data.get('exit_code')} "
                f"({'success' if data.get('success') else 'failure'})."
            )
        if tool_name == "serial_capture_passive" and isinstance(data, dict):
            return f"Captured {data.get('bytes_captured', 0)} serial bytes."
        if tool_name == "desktop_session_info" and isinstance(data, dict):
            if data.get("desktop_accessible"):
                return (
                    f"Desktop session is {data.get('session_type')} via {data.get('compositor') or 'unknown compositor'} "
                    f"({data.get('wayland_display') or data.get('display')}). "
                    "Keyboard/mouse synthesis is not available on this Wayland session."
                )
            return data.get("explanation") or "Desktop session is not accessible to this process."
        if tool_name == "launch_application" and isinstance(data, dict):
            return (
                f"Launched {data.get('application')} as pid {data.get('pid')} "
                f"in the {data.get('session_type')} session "
                f"(wayland inherited: {data.get('wayland_inherited')})."
            )
        if tool_name == "web_search" and isinstance(data, dict):
            n = data.get("result_count", 0)
            first = (data.get("results") or [{}])[0]
            return f"Web search returned {n} result(s). First: {first.get('title', '')} — {first.get('url', '')}"
        if tool_name == "program_firmware" and isinstance(data, dict):
            return f"Programmed {data.get('board_id')} ({data.get('artifact_sha256', '')[:12]}…)."
        if tool_name == "erase_flash" and isinstance(data, dict):
            return f"Erased flash on {data.get('board_id')}."
        return f"Tool {tool_name} completed."

    def _run_command_impl(
        self,
        argv: list[str],
        *,
        cwd: str | None,
        level_override: str | None = None,
    ) -> dict[str, Any]:
        # Block obvious privilege escalation / shell wrappers
        blocked = {"sudo", "su", "doas", "bash", "sh", "zsh", "fish", "dash", "env", "xargs"}
        if not argv:
            raise ValueError("empty argv")
        if Path(argv[0]).name in blocked:
            raise PermissionError(f"command not permitted: {argv[0]}")

        spec = self.policy.match_command(argv)
        if spec is None:
            raise PermissionError(
                f"command not on allowlist: {argv!r}. "
                "Device Broker does not provide an unrestricted shell."
            )

        required = PermissionLevel.parse(level_override or spec.level)
        if required > MAX_GRANTABLE:
            raise PermissionError(
                f"command level {required.label()} not granted "
                f"(ceiling {MAX_GRANTABLE.label()})"
            )

        workdir: Optional[Path] = None
        if cwd:
            roots = self.approved_roots(write=False)
            workdir = resolve_in_roots(cwd, roots, must_exist=True)
            if not workdir.is_dir():
                raise PathJailError(f"cwd is not a directory: {cwd}")
        else:
            # Prefer active workspace
            roots = self.approved_roots(write=False)
            workdir = roots[0] if roots else self.policy.work_root

        exe = argv[0]
        resolved = shutil.which(exe) if "/" not in exe else exe
        if not resolved or not Path(resolved).exists():
            raise FileNotFoundError(f"executable not found: {exe}")
        # Re-bind argv[0] to absolute path to avoid PATH tricks after check
        final_argv = [resolved, *argv[1:]]

        started = time.monotonic()
        try:
            proc = subprocess.run(
                final_argv,
                cwd=str(workdir),
                capture_output=True,
                timeout=self.policy.command_timeout_s,
                check=False,
                shell=False,
            )
        except subprocess.TimeoutExpired as exc:
            raise TimeoutError(
                f"command timed out after {self.policy.command_timeout_s}s: {argv}"
            ) from exc

        duration_ms = round((time.monotonic() - started) * 1000.0, 2)
        out_limit = self.policy.max_command_output_bytes
        stdout = proc.stdout[:out_limit]
        stderr = proc.stderr[:out_limit]
        return {
            "argv": argv,
            "resolved_argv": final_argv,
            "cwd": str(workdir),
            "exit_code": proc.returncode,
            "duration_ms": duration_ms,
            "stdout": stdout.decode("utf-8", errors="replace"),
            "stderr": stderr.decode("utf-8", errors="replace"),
            "stdout_truncated": len(proc.stdout) > out_limit,
            "stderr_truncated": len(proc.stderr) > out_limit,
            "allowlist": spec.name,
            "level": required.label(),
        }
