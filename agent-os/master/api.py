"""FastAPI application: health, Master /v1, Dot /dot/v1."""

from __future__ import annotations

import hmac
import logging
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import JSONResponse

# Allow `python -m master` from agent-os/
_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from master import __version__
from master.config import SETTINGS
from master.contracts import HealthResponse, InteractRequest, InteractResponse
from master.model_gateway import ModelGateway
from master.orchestrator import Orchestrator
from integrations.dot.gateway import DotGateway

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
log = logging.getLogger("pyra.api")

gateway = ModelGateway(SETTINGS)
orchestrator = Orchestrator(gateway)
dot = DotGateway(orchestrator)

app = FastAPI(title="PYRA Master + Dot", version=__version__)


PUBLIC_PATHS = frozenset({"/healthz", "/dot/v1/health"})
DEFAULT_DEV_TOKEN = "dev-local-token"
LOOPBACK_HOSTS = frozenset({"127.0.0.1", "localhost", "::1"})


def _tokens_equal(provided: str, expected: str) -> bool:
    left = provided.encode("utf-8")
    right = expected.encode("utf-8")
    if len(left) != len(right):
        hmac.compare_digest(left, left)
        return False
    return hmac.compare_digest(left, right)


def _auth_fail(reason: str) -> None:
    # Never log token values or Authorization header contents.
    log.warning("authentication rejected: %s", reason)
    raise HTTPException(status_code=401, detail="authentication required")


def _token_expired() -> bool:
    raw = (SETTINGS.token_expires_at or "").strip()
    if not raw:
        return False
    try:
        expires = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError:
        return True
    if expires.tzinfo is None:
        expires = expires.replace(tzinfo=timezone.utc)
    return datetime.now(timezone.utc) >= expires


def _check_token(authorization: str | None = Header(default=None)) -> dict:
    """Fail-closed authentication for protected Master routes.

    Public health routes are not decorated with this dependency.
    """
    expected = SETTINGS.token
    if not expected:
        if SETTINGS.allow_unauthenticated:
            return {
                "authenticated": False,
                "principal": "unauthenticated-dev",
                "client": "http",
                "max_level": "L1",
                "trusted_engineering_os": False,
            }
        _auth_fail("token not configured")

    host = (SETTINGS.host or "").strip().lower()
    if host not in LOOPBACK_HOSTS and expected == DEFAULT_DEV_TOKEN:
        _auth_fail("default development token is not permitted for non-loopback bind")

    if authorization is None or not str(authorization).strip():
        _auth_fail("missing authorization")

    header = str(authorization).strip()
    if not header.lower().startswith("bearer "):
        _auth_fail("malformed authorization")
    token = header[7:].strip()
    if not token:
        _auth_fail("empty token")
    if not _tokens_equal(token, expected):
        _auth_fail("invalid token")
    if _token_expired():
        _auth_fail("expired token")
    return {
        "authenticated": True,
        "principal": "http-authenticated",
        "client": "http",
        "max_level": "L1",
        "trusted_engineering_os": False,
    }


@app.get("/healthz", response_model=HealthResponse)
def healthz() -> HealthResponse:
    ollama = "up" if gateway.ollama_reachable() else "down"
    return HealthResponse(
        status="ok",
        service="pyra-master",
        version=__version__,
        ollama=ollama,
        model=SETTINGS.ollama_model,
    )


@app.post("/v1/interact", response_model=InteractResponse)
def master_interact(
    req: InteractRequest,
    _: dict = Depends(_check_token),
) -> InteractResponse:
    """Direct Master entry (CLI / tests). Prefer Dot for Mark."""
    return orchestrator.handle(req)


@app.get("/dot/v1/health")
def dot_health() -> dict:
    """Dot is in-process with Master. This confirms the integration route is up."""
    return {
        "status": "ok",
        "service": "dot",
        "embedded": True,
        "master": "ok",
        "interact": "/dot/v1/interact",
    }


@app.post("/dot/v1/interact", response_model=InteractResponse)
def dot_interact(
    req: InteractRequest,
    _: dict = Depends(_check_token),
) -> InteractResponse:
    """Mark → Dot → Master."""
    if not req.source or req.source == "dot":
        req = req.model_copy(update={"source": "mark" if req.metadata.get("from_mark") else "dot"})
    return dot.route(req)


@app.get("/v1/capabilities")
def capabilities_list(_: dict = Depends(_check_token)):
    from master import capabilities as caps

    return {"capabilities": caps.list_capabilities()}


@app.get("/v1/projects")
def projects_list(_: dict = Depends(_check_token)):
    from master.project_service import get_project_os

    pos = get_project_os()
    return {
        "active_project_id": pos.active_id(),
        "projects": pos.list_projects(),
    }


@app.get("/v1/projects/active/context")
def active_context(_: dict = Depends(_check_token)):
    from master.project_service import get_project_os

    pos = get_project_os()
    active = pos.active_project()
    if not active:
        return {"active_project_id": None, "context": None}
    return {
        "active_project_id": active["id"],
        "context": pos.context_pack(active["id"]),
    }


@app.get("/v1/agents")
def agents_list(_: dict = Depends(_check_token)):
    from agent_runtime.service import get_agent_runtime

    rt = get_agent_runtime()
    return {
        "agents": [m.model_dump() for m in rt.list_agents()],
        "capabilities": rt.list_capabilities(),
    }


@app.post("/v1/agents/run")
def agents_run(body: dict, auth: dict = Depends(_check_token)):
    """
    Master-facing Agent Runtime invocation (not a user-facing alternate API).
    Prefer Dot → interact for Mark; this endpoint is for CLI/tests/Master tools.
    """
    from agent_runtime.contracts import AgentTask
    from agent_runtime.service import get_agent_runtime
    from master.project_service import get_project_os

    pos = get_project_os()
    active = pos.active_project()
    project_id = body.get("project_id") or (active["id"] if active else None)
    if not project_id:
        raise HTTPException(status_code=400, detail="project_id required (or set active project)")

    agent_id = body.get("agent_id")
    capability = body.get("capability")
    if not agent_id and not capability:
        raise HTTPException(status_code=400, detail="agent_id or capability required")

    claimed_level = body.get("max_level")
    claimed_component = str(body.get("requesting_component") or "master_api").strip()
    if claimed_level is not None and str(claimed_level).strip():
        requested = str(claimed_level).strip().upper()
        if requested in {"L2", "L3"} or requested != str(auth["max_level"]).upper():
            raise HTTPException(status_code=403, detail="caller cannot assign authority level")
    if claimed_component.lower() in {"engineering_os", "engineering-os"}:
        raise HTTPException(status_code=403, detail="caller cannot claim Engineering OS identity")
    if body.get("principal") or body.get("session_id") or body.get("trusted") or body.get("trusted_client"):
        raise HTTPException(status_code=403, detail="caller cannot assign agent authority")
    requested_project = body.get("project_id")
    if requested_project and active and str(requested_project) != active["id"]:
        raise HTTPException(status_code=403, detail="project scope rejected")

    try:
        proj = pos.get(project_id)
    except Exception:
        proj = active if active and active.get("id") == project_id else None
    context = {
        "project_id": project_id,
        "name": (proj or {}).get("name"),
        "workspace_path": (proj or {}).get("workspace_path"),
    }

    task = AgentTask(
        task_id=str(body.get("task_id") or f"api_{os.urandom(6).hex()}"),
        project_id=project_id,
        requesting_component="master_api",
        agent_id=agent_id,
        capability=capability,
        description=str(body.get("description") or "api agent run"),
        inputs=body.get("inputs") if isinstance(body.get("inputs"), dict) else {},
        project_context=context,
        allowed_capabilities=body.get("allowed_capabilities") or [],
        timeout_s=body.get("timeout_s"),
        correlation_id=body.get("correlation_id"),
        max_level=auth["max_level"],
    )
    result = get_agent_runtime().run(task)
    return result.model_dump(mode="json")


@app.get("/broker/v1/tools")
def broker_tools(_: dict = Depends(_check_token)):
    from master.broker_service import get_broker

    return {"tools": get_broker().list_tools()}


@app.post("/broker/v1/call")
def broker_call(body: dict, auth: dict = Depends(_check_token)):
    """Direct Device Broker invocation. Identity and level come from auth context."""
    from master.broker_service import get_broker_client
    from master.project_service import get_project_os

    tool = str(body.get("tool") or "").strip()
    if not tool:
        raise HTTPException(status_code=400, detail="tool is required")
    arguments = body.get("arguments") or {}
    if not isinstance(arguments, dict):
        raise HTTPException(status_code=400, detail="arguments must be an object")

    claimed_principal = body.get("principal")
    claimed_level = body.get("max_level")
    claimed_client = body.get("client")
    if claimed_principal is not None and str(claimed_principal).strip() not in {"", auth["principal"]}:
        raise HTTPException(status_code=403, detail="caller cannot assign principal identity")
    if claimed_level is not None and str(claimed_level).strip():
        requested = str(claimed_level).strip().upper()
        if requested != str(auth["max_level"]).upper():
            raise HTTPException(status_code=403, detail="caller cannot assign authority level")
    if claimed_client is not None and str(claimed_client).strip() and str(claimed_client).strip() != auth["client"]:
        raise HTTPException(status_code=403, detail="caller cannot assign client identity")
    if body.get("session_id") or body.get("trusted") or body.get("trusted_client"):
        raise HTTPException(status_code=403, detail="caller cannot assign session authority")

    project_id = body.get("project_id")
    if project_id:
        pos = get_project_os()
        active = pos.active_project()
        if active and str(project_id) != active["id"]:
            raise HTTPException(status_code=403, detail="project scope rejected")

    client = get_broker_client()
    result = client.call(
        tool,
        arguments,
        principal=auth["principal"],
        max_level=auth["max_level"],
        project_id=project_id,
        client=auth["client"],
    )
    return result.to_dict()


@app.exception_handler(Exception)
async def _unhandled(request, exc):  # noqa: ANN001
    log.exception("unhandled request failed")
    return JSONResponse(status_code=500, content={"status": "error", "detail": "internal error"})


def main() -> None:
    import uvicorn

    host = SETTINGS.host
    port = SETTINGS.port
    log.info("Starting PYRA on http://%s:%s (pid=%s)", host, port, os.getpid())
    uvicorn.run(
        "master.api:app",
        host=host,
        port=port,
        reload=False,
        log_level="info",
    )


if __name__ == "__main__":
    main()
