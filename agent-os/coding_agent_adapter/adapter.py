"""Provider-independent coding-agent adapter.

Implements specified COD behaviour without importing Cursor SDK types, ACP, or
remote MCP. External coding agents do not own PYRA workflows and cannot grant
permissions.
"""

from __future__ import annotations

import concurrent.futures
import logging
import time
import uuid
from pathlib import Path
from typing import Any, Optional

from project_os.engineering_artifacts import load_latest_artifact, save_engineering_artifact

from .contracts import (
    CodingAgentRunRequest,
    CodingAgentRunResult,
    HostOperation,
    ProposedChange,
)
from .providers import CodingAgentProvider, UnavailableProvider

log = logging.getLogger("pyra.coding_agent_adapter")

_L3_TOOLS = frozenset({"program_firmware", "erase_flash"})
_REDACTED = "[REDACTED]"
_TERMINAL_STATES = frozenset(
    {"CANCELLED", "COMPLETED", "FAILED", "UNAVAILABLE", "RATE_LIMITED", "TIMED_OUT"}
)
_INCOMPLETE_STATES = frozenset(
    {"CREATED", "AUTHENTICATING", "READY", "RUNNING", "WAITING_FOR_INPUT", "CANCELLING"}
)


def _redact(text: str, secrets: list[str]) -> str:
    out = text or ""
    for secret in secrets:
        if secret:
            out = out.replace(secret, _REDACTED)
    return out


class CodingAgentAdapter:
    def __init__(
        self,
        *,
        project_os,
        providers: dict[str, CodingAgentProvider] | None = None,
        broker_client=None,
        credential_store: dict[str, str] | None = None,
    ):
        self.project_os = project_os
        if providers is None:
            from .cursor_local import CursorCloudAgentsProvider, CursorLocalSdkProvider

            self.providers: dict[str, CodingAgentProvider] = {
                "unavailable": UnavailableProvider(),
                "cursor_local_sdk": CursorLocalSdkProvider(),
                "cursor_cloud_agents": CursorCloudAgentsProvider(),
            }
        else:
            self.providers = dict(providers)
        self.broker_client = broker_client
        self.credential_store = dict(credential_store or {})
        self._active: dict[str, CodingAgentProvider] = {}
        self._runs: dict[str, CodingAgentRunResult] = {}
        self._cancelled: set[str] = set()

    def register_provider(self, provider: CodingAgentProvider) -> None:
        self.providers[provider.provider_id] = provider

    def list_providers(self) -> list[dict[str, Any]]:
        out = []
        for provider_id, provider in sorted(self.providers.items()):
            enabled = bool(getattr(provider, "enabled", True))
            out.append(
                {
                    "provider_id": provider_id,
                    "available": bool(provider.available()) and enabled,
                    "enabled": enabled,
                    "blocker": getattr(provider, "blocker", lambda: None)()
                    if hasattr(provider, "blocker")
                    else None,
                }
            )
        return out

    def cancel(self, run_id: str) -> None:
        if run_id:
            self._cancelled.add(run_id)
        provider = self._active.get(run_id)
        if provider is not None:
            provider.cancel(run_id)

    def review_changes(
        self,
        *,
        project_id: str,
        run_id: str,
        decision: str,
        reviewer: str = "operator",
    ) -> CodingAgentRunResult:
        result = self._runs.get(run_id)
        if result is None:
            recovered = self.recover_run(project_id)
            result = recovered if recovered and recovered.run_id == run_id else None
        if result is None:
            raise ValueError("unknown run")
        if result.project_id != project_id:
            raise ValueError("project mismatch")
        decision_norm = str(decision or "").strip().lower()
        if decision_norm not in {"accepted", "rejected"}:
            raise ValueError("decision must be accepted or rejected")
        result.accepted = decision_norm == "accepted"
        result.review_required = False
        result.integrated_to_baseline = False
        result.summary = f"Human review recorded: {decision_norm} by {reviewer}"
        request = CodingAgentRunRequest(
            project_id=result.project_id,
            task_id=result.task_id,
            prompt="",
            provider_id=result.provider_id,
            agent_id=result.agent_id,
            run_id=result.run_id,
            principal=result.principal,
            client=result.client,
        )
        return self._persist(request, result)

    def recover_run(self, project_id: str) -> Optional[CodingAgentRunResult]:
        payload = load_latest_artifact(self.project_os.work_root, project_id, "coding_agent_run")
        if not payload:
            return None
        data = payload.get("data") or {}
        result = CodingAgentRunResult(
            run_id=str(data.get("run_id") or ""),
            provider_id=str(data.get("provider_id") or ""),
            agent_id=str(data.get("agent_id") or ""),
            project_id=str(data.get("project_id") or project_id),
            task_id=str(data.get("task_id") or ""),
            status=str(data.get("status") or "failed"),
            summary=str(data.get("summary") or ""),
            reviewable_changes=list(data.get("reviewable_changes") or []),
            review_required=bool(data.get("review_required", True)),
            integrated_to_baseline=False,
            build_success=data.get("build_success"),
            hardware_verified=False,
            verification_implied=False,
            host_results=list(data.get("host_results") or []),
            errors=list(data.get("errors") or []),
            artifact_path=data.get("artifact_path"),
            state=str(data.get("state") or "CREATED"),
            principal=str(data.get("principal") or "coding_agent_adapter"),
            client=str(data.get("client") or "coding_agent_adapter"),
            accepted=bool(data.get("accepted", False)),
        )
        if result.state in _INCOMPLETE_STATES:
            result.state = "RECOVERY_REQUIRED"
            result.status = "failed"
            result.errors = list(result.errors) + ["recovery_required"]
            result.summary = "Incomplete run recovered after restart; not treated as success"
            request = CodingAgentRunRequest(
                project_id=result.project_id,
                task_id=result.task_id or "recovery",
                prompt="",
                provider_id=result.provider_id or "unavailable",
                agent_id=result.agent_id,
                run_id=result.run_id,
                principal=result.principal,
                client=result.client,
            )
            self._persist(request, result)
            result.state = "UNCERTAIN"
            result.errors = list(result.errors) + ["uncertain"]
            result.summary = "Recovered run outcome is uncertain and is not treated as completed"
            self._persist(request, result)
        self._runs[result.run_id] = result
        return result

    def run(self, request: CodingAgentRunRequest) -> CodingAgentRunResult:
        run_id = request.run_id or f"run_{uuid.uuid4().hex[:12]}"
        request.run_id = run_id
        secrets = self._secrets_for(request)
        existing = self._runs.get(run_id)
        if existing is None:
            try:
                existing_art = load_latest_artifact(
                    self.project_os.work_root, request.project_id, "coding_agent_run"
                )
            except Exception:
                existing_art = None
            if existing_art and (existing_art.get("data") or {}).get("run_id") == run_id:
                existing_state = str((existing_art.get("data") or {}).get("state") or "")
                if existing_state in _TERMINAL_STATES or existing_state == "UNCERTAIN":
                    return self._result(
                        request,
                        run_id,
                        status="blocked",
                        state="FAILED",
                        summary="Duplicate run_id rejected",
                        errors=["duplicate_run_id"],
                    )
        elif existing.state in _TERMINAL_STATES or existing.state == "UNCERTAIN":
            return self._result(
                request,
                run_id,
                status="blocked",
                state="FAILED",
                summary="Duplicate run_id rejected",
                errors=["duplicate_run_id"],
            )

        try:
            project = self._resolve_project(request)
        except Exception as exc:  # noqa: BLE001
            return self._result(
                request,
                run_id,
                status="failed",
                state="FAILED",
                summary="Project resolution failed",
                errors=[_redact(str(exc), secrets)],
            )

        workspace = Path(project["workspace_path"]).resolve()
        if request.workspace_path:
            requested = Path(request.workspace_path).resolve()
            try:
                requested.relative_to(workspace)
            except ValueError:
                return self._result(
                    request,
                    run_id,
                    status="blocked",
                    state="FAILED",
                    summary="Workspace is outside the authorized project workspace",
                    errors=["workspace_escape"],
                )
            workspace_for_run = requested
        else:
            workspace_for_run = workspace
        request.workspace_path = str(workspace_for_run)

        created = self._result(
            request,
            run_id,
            status="failed",
            state="CREATED",
            summary="Run created",
        )
        self._persist(request, created)

        if request.cancel or run_id in self._cancelled:
            return self._persist(
                request,
                self._result(
                    request,
                    run_id,
                    status="cancelled",
                    state="CANCELLED",
                    summary="Cancellation requested before provider execution",
                    errors=["cancelled"],
                ),
            )

        provider = self.providers.get(request.provider_id) or UnavailableProvider()
        if request.provider_id not in self.providers:
            provider = UnavailableProvider()
        enabled = bool(getattr(provider, "enabled", True))
        if (not enabled or not provider.available()) and request.provider_id != "unavailable":
            state = "UNAVAILABLE"
            errors = ["provider_unavailable"]
            blocker = getattr(provider, "blocker", None)
            if callable(blocker):
                errors.append(str(blocker()))
            if not enabled:
                errors.append("provider_disabled")
            return self._persist(
                request,
                self._result(
                    request,
                    run_id,
                    status="failed",
                    state=state,
                    summary="Provider unavailable",
                    errors=errors,
                ),
            )

        self._active[run_id] = provider
        secret = self.credential_store.get(request.credential_ref or "") if request.credential_ref else None
        running = self._result(request, run_id, status="failed", state="RUNNING", summary="Provider running")
        self._persist(request, running)
        timeout_s = float(request.timeout_s or 0) or 90.0
        started = time.monotonic()
        pool = concurrent.futures.ThreadPoolExecutor(max_workers=1)
        try:
            future = pool.submit(provider.run, request, secret=secret)
            try:
                provider_result = future.result(timeout=timeout_s)
            except concurrent.futures.TimeoutError:
                provider.cancel(run_id)
                pool.shutdown(wait=False, cancel_futures=True)
                return self._persist(
                    request,
                    self._result(
                        request,
                        run_id,
                        status="timed_out",
                        state="TIMED_OUT",
                        summary="Provider timed out",
                        errors=["timed_out"],
                    ),
                )
        except Exception as exc:  # noqa: BLE001
            log.info("coding agent provider failure run_id=%s", run_id)
            pool.shutdown(wait=False, cancel_futures=True)
            return self._persist(
                request,
                self._result(
                    request,
                    run_id,
                    status="failed",
                    state="FAILED",
                    summary="Provider execution failed",
                    errors=[_redact(str(exc), secrets)],
                ),
            )
        finally:
            pool.shutdown(wait=False, cancel_futures=True)
            self._active.pop(run_id, None)
        if time.monotonic() - started > timeout_s:
            return self._persist(
                request,
                self._result(
                    request,
                    run_id,
                    status="timed_out",
                    state="TIMED_OUT",
                    summary="Provider timed out",
                    errors=["timed_out"],
                ),
            )

        if request.cancel or run_id in self._cancelled or provider_result.status == "cancelled":
            return self._persist(
                request,
                self._result(
                    request,
                    run_id,
                    status="cancelled",
                    state="CANCELLED",
                    summary=_redact(provider_result.summary, secrets),
                    errors=[_redact(e, secrets) for e in (provider_result.errors or ["cancelled"])],
                ),
            )

        if provider_result.rate_limited:
            return self._persist(
                request,
                self._result(
                    request,
                    run_id,
                    status="failed",
                    state="RATE_LIMITED",
                    summary=_redact(provider_result.summary or "Provider rate limit reached", secrets),
                    errors=[_redact(e, secrets) for e in (provider_result.errors or ["rate_limited"])],
                ),
            )

        if provider_result.unavailable:
            return self._persist(
                request,
                self._result(
                    request,
                    run_id,
                    status="failed",
                    state="UNAVAILABLE",
                    summary=_redact(provider_result.summary or "Provider unavailable", secrets),
                    errors=[_redact(e, secrets) for e in (provider_result.errors or ["provider_unavailable"])],
                ),
            )

        if provider_result.status != "completed":
            status = "failed" if provider_result.status != "blocked" else "blocked"
            return self._persist(
                request,
                self._result(
                    request,
                    run_id,
                    status=status,
                    state="FAILED",
                    summary=_redact(provider_result.summary or "Provider did not complete", secrets),
                    errors=[_redact(e, secrets) for e in provider_result.errors],
                ),
            )

        try:
            reviewable = self._reviewable_changes(workspace, provider_result.proposed_changes, secrets)
        except ValueError as exc:
            return self._persist(
                request,
                self._result(
                    request,
                    run_id,
                    status="blocked",
                    state="FAILED",
                    summary="Proposed change escaped the authorized workspace",
                    errors=[str(exc)],
                ),
            )

        host_results = self._run_host_operations(request, provider_result.host_operations)
        denied = [h for h in host_results if h.get("ok") is False]
        status = "completed"
        state = "COMPLETED"
        errors: list[str] = []
        if denied:
            status = "blocked"
            state = "FAILED"
            errors.append("host_operation_denied")

        result = self._result(
            request,
            run_id,
            status=status,
            state=state,
            summary=_redact(provider_result.summary, secrets),
            reviewable_changes=reviewable,
            host_results=host_results,
            errors=errors,
        )
        return self._persist(request, result)

    def _resolve_project(self, request: CodingAgentRunRequest) -> dict[str, Any]:
        project = self.project_os.get(request.project_id)
        if not project:
            raise ValueError("unknown project")
        if not project.get("workspace_path"):
            raise ValueError("project workspace missing")
        return project

    def _secrets_for(self, request: CodingAgentRunRequest) -> list[str]:
        values = []
        if request.credential_ref and request.credential_ref in self.credential_store:
            values.append(self.credential_store[request.credential_ref])
        values.extend(v for v in self.credential_store.values() if v)
        return values

    def _reviewable_changes(
        self,
        workspace: Path,
        changes: list[ProposedChange],
        secrets: list[str],
    ) -> list[dict[str, Any]]:
        out = []
        for change in changes:
            rel = Path(change.path)
            if rel.is_absolute() or ".." in rel.parts:
                raise ValueError("path_escape")
            target = (workspace / rel).resolve()
            try:
                target.relative_to(workspace)
            except ValueError as exc:
                raise ValueError("path_escape") from exc
            out.append(
                {
                    "path": str(rel),
                    "action": change.action,
                    "content": _redact(change.content, secrets),
                    "review_required": True,
                    "applied_to_baseline": False,
                }
            )
        return out

    def _run_host_operations(
        self,
        request: CodingAgentRunRequest,
        operations: list[HostOperation],
    ) -> list[dict[str, Any]]:
        results = []
        for op in operations:
            if op.tool in _L3_TOOLS or str(op.max_level).upper() in {"L2", "L3"}:
                results.append(
                    {
                        "tool": op.tool,
                        "ok": False,
                        "status": "denied",
                        "error": "coding agents cannot self-grant L2/L3",
                    }
                )
                continue
            if self.broker_client is None:
                results.append(
                    {
                        "tool": op.tool,
                        "ok": False,
                        "status": "blocked",
                        "error": "Device Broker client required for host operations",
                    }
                )
                continue
            tool_result = self.broker_client.call(
                op.tool,
                op.arguments,
                project_id=request.project_id,
                max_level="L1",
            )
            results.append(
                {
                    "tool": op.tool,
                    "ok": bool(tool_result.ok),
                    "status": tool_result.status,
                    "error": tool_result.error,
                    "operation_id": tool_result.operation_id,
                }
            )
        return results

    def _result(
        self,
        request: CodingAgentRunRequest,
        run_id: str,
        *,
        status: str,
        summary: str,
        state: str = "CREATED",
        reviewable_changes: Optional[list[dict[str, Any]]] = None,
        host_results: Optional[list[dict[str, Any]]] = None,
        errors: Optional[list[str]] = None,
    ) -> CodingAgentRunResult:
        result = CodingAgentRunResult(
            run_id=run_id,
            provider_id=request.provider_id,
            agent_id=request.agent_id,
            project_id=request.project_id,
            task_id=request.task_id,
            status=status,
            summary=summary,
            reviewable_changes=list(reviewable_changes or []),
            review_required=True,
            integrated_to_baseline=False,
            build_success=None,
            hardware_verified=False,
            verification_implied=False,
            host_results=list(host_results or []),
            errors=list(errors or []),
            state=state,
            principal=request.principal,
            client=request.client,
            accepted=False,
        )
        self._runs[run_id] = result
        return result

    def _persist(self, request: CodingAgentRunRequest, result: CodingAgentRunResult) -> CodingAgentRunResult:
        path = save_engineering_artifact(
            self.project_os.work_root,
            request.project_id,
            "coding_agent_run",
            result.to_dict(),
            agent_id=request.agent_id,
            task_id=request.task_id,
        )
        result.artifact_path = path
        save_engineering_artifact(
            self.project_os.work_root,
            request.project_id,
            "coding_agent_run",
            result.to_dict(),
            agent_id=request.agent_id,
            task_id=request.task_id,
        )
        self._runs[result.run_id] = result
        return result
