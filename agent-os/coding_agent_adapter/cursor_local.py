"""Cursor Local SDK provider behind the provider-independent adapter.

Python does not import the TypeScript SDK. A separate Node process is the
integration boundary. The provider stays disabled when Node.js, the SDK, or
credentials are unavailable.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

from .contracts import CodingAgentRunRequest, ProposedChange, ProviderRunResult

_RUNNER = Path(__file__).resolve().parent / "node_runner" / "cursor_local_runner.mjs"


class CursorLocalSdkProvider:
    provider_id = "cursor_local_sdk"

    def __init__(self, *, credential_env: str = "CURSOR_API_KEY", timeout_s: float = 90.0):
        self.credential_env = credential_env
        self.timeout_s = timeout_s
        self._procs: dict[str, subprocess.Popen] = {}
        self._cancelled: set[str] = set()

    def available(self) -> bool:
        return bool(self._node() and self._sdk_present() and self._credential())

    def blocker(self) -> str:
        missing = []
        if not self._node():
            missing.append("node_runtime_absent")
        if not self._sdk_present():
            missing.append("cursor_sdk_absent")
        if not self._credential():
            missing.append("cursor_credentials_absent")
        return ",".join(missing) or "ready"

    def run(self, request: CodingAgentRunRequest, *, secret: str | None) -> ProviderRunResult:
        if request.run_id and request.run_id in self._cancelled:
            return ProviderRunResult(status="cancelled", summary="Run cancelled", errors=["cancelled"])
        if not self.available() and not (self._node() and self._sdk_present() and (secret or self._credential())):
            return ProviderRunResult(
                status="failed",
                summary="Cursor Local SDK provider is disabled",
                errors=["provider_unavailable", self.blocker()],
                unavailable=True,
            )
        node = self._node()
        if not node:
            return ProviderRunResult(
                status="failed",
                summary="Node.js runtime is not available",
                errors=["provider_unavailable", "node_runtime_absent"],
                unavailable=True,
            )
        cwd = request.workspace_path
        if not cwd:
            return ProviderRunResult(status="failed", summary="Workspace required", errors=["workspace_required"])
        env = os.environ.copy()
        token = secret or self._credential()
        if not token:
            return ProviderRunResult(
                status="failed",
                summary="Cursor credentials are not available",
                errors=["authentication_failed"],
            )
        env["CURSOR_API_KEY"] = token
        payload = {
            "prompt": request.prompt,
            "cwd": cwd,
            "run_id": request.run_id,
        }
        try:
            proc = subprocess.Popen(
                [node, str(_RUNNER)],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                cwd=cwd,
                env=env,
            )
            if request.run_id:
                self._procs[request.run_id] = proc
            stdout, stderr = proc.communicate(json.dumps(payload), timeout=request.timeout_s or self.timeout_s)
        except subprocess.TimeoutExpired:
            self.cancel(request.run_id or "")
            return ProviderRunResult(status="failed", summary="Cursor Local SDK timed out", errors=["timed_out"])
        except Exception as exc:  # noqa: BLE001
            return ProviderRunResult(status="failed", summary="Cursor Local SDK process failed", errors=[str(exc)])
        finally:
            if request.run_id:
                self._procs.pop(request.run_id, None)
        if request.run_id and request.run_id in self._cancelled:
            return ProviderRunResult(status="cancelled", summary="Run cancelled", errors=["cancelled"])
        if proc.returncode != 0:
            err = (stderr or stdout or "provider_failed").strip()
            unavailable = "Cannot find module" in err or "node_runtime" in err
            return ProviderRunResult(
                status="failed",
                summary="Cursor Local SDK provider failed",
                errors=[err[:500]],
                unavailable=unavailable,
            )
        try:
            data = json.loads(stdout or "{}")
        except json.JSONDecodeError:
            return ProviderRunResult(status="failed", summary="Invalid provider output", errors=["malformed_output"])
        changes = [
            ProposedChange(path=str(item.get("path") or ""), content=str(item.get("content") or ""))
            for item in data.get("proposed_changes") or []
            if item.get("path")
        ]
        status = str(data.get("status") or "failed")
        return ProviderRunResult(
            status="completed" if status in {"completed", "finished"} else status,
            summary=str(data.get("summary") or ""),
            proposed_changes=changes,
            errors=list(data.get("errors") or []),
            rate_limited=bool(data.get("rate_limited")),
            unavailable=bool(data.get("unavailable")),
        )

    def cancel(self, run_id: str) -> None:
        if run_id:
            self._cancelled.add(run_id)
        proc = self._procs.get(run_id)
        if proc and proc.poll() is None:
            proc.kill()

    def _node(self) -> str | None:
        return shutil.which("node")

    def _sdk_present(self) -> bool:
        candidates = [
            Path.cwd() / "node_modules" / "@cursor" / "sdk",
            Path(__file__).resolve().parents[2] / "node_modules" / "@cursor" / "sdk",
        ]
        return any(path.exists() for path in candidates)

    def _credential(self) -> str | None:
        value = os.environ.get(self.credential_env)
        return value or None


class CursorCloudAgentsProvider:
    """Specified cloud provider. Disabled. Never calls the Cloud Agents API."""

    provider_id = "cursor_cloud_agents"
    enabled = False

    def available(self) -> bool:
        return False

    def run(self, request: CodingAgentRunRequest, *, secret: str | None) -> ProviderRunResult:
        return ProviderRunResult(
            status="failed",
            summary="Cursor Cloud Agents provider is specified and disabled",
            errors=["provider_disabled", "cloud_execution_not_authorized"],
            unavailable=True,
        )

    def cancel(self, run_id: str) -> None:
        return None
