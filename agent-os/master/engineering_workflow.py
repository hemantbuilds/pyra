"""
Master coordination for Phase 7 engineering workflows (ACR-005).

Master interprets intent, ensures project context, handles confirmation UX,
delegates deterministic stage execution to Engineering OS, and presents results.
"""

from __future__ import annotations

from typing import Any, Optional

from engineering_os.phase7_workflow import load_workflow_state

from .capabilities import CapabilityResult
from .contracts import NeedsConfirm, RiskLevel
from .engineering_service import get_engineering_os
from .project_service import get_project_os


def _ensure_project(req_text: str, project_id: Optional[str]) -> dict[str, Any]:
    pos = get_project_os()
    if project_id:
        try:
            proj = pos.get(project_id) if hasattr(pos, "get") else None
            if proj:
                return proj
        except Exception:
            pass
    active = pos.active_project()
    if active:
        return active
    name = "Embedded Bring-up"
    if "led" in req_text.lower():
        name = "LED Blink Bring-up"
    return pos.create(
        name=name,
        goal=req_text[:500],
        description=req_text[:2000],
        make_active=True,
    )


def _to_capability_result(payload: dict[str, Any]) -> CapabilityResult:
    needs = None
    raw = payload.get("needs_confirm")
    if raw:
        level = raw.get("level") or "L3"
        needs = NeedsConfirm(
            id=str(raw["id"]),
            level=RiskLevel(level) if not isinstance(level, RiskLevel) else level,
            action=str(raw.get("action") or "program_firmware"),
            preview=str(raw.get("preview") or ""),
            expires_at=raw.get("expires_at"),
        )
    return CapabilityResult(
        speech=str(payload.get("speech") or ""),
        capability=str(payload.get("capability") or "engineering_workflow"),
        project_id=payload.get("project_id"),
        status=str(payload.get("status") or "ok"),
        evidence=dict(payload.get("evidence") or {}),
        hud=payload.get("hud"),
        needs_confirm=needs,
    )


def run_engineering_workflow(
    *,
    request_text: str,
    project_id: Optional[str] = None,
    session_id: Optional[str] = None,
    confirm_id: Optional[str] = None,
    confirm_approved: bool = False,
    skip_live_discovery: bool = False,
    inject_usb: list[dict[str, Any]] | None = None,
    inject_serial: list[dict[str, Any]] | None = None,
) -> CapabilityResult:
    """Coordinate a Phase 7 workflow; Engineering OS executes the stages."""
    proj = _ensure_project(request_text, project_id)
    result = get_engineering_os().run_engineering_workflow(
        project=proj,
        request_text=request_text,
        project_id=proj["id"],
        session_id=session_id,
        confirm_id=confirm_id,
        confirm_approved=confirm_approved,
        skip_live_discovery=skip_live_discovery,
        inject_usb=inject_usb,
        inject_serial=inject_serial,
    )
    return _to_capability_result(result)


def handle_approval_utterance(text: str, project_id: Optional[str] = None) -> Optional[CapabilityResult]:
    """Detect approval / rejection of a pending L3 programming confirm."""
    t = (text or "").strip().lower()
    confirm_id = None
    approved = False
    if "approve programming" in t or t.startswith("approve "):
        approved = True
        parts = text.strip().split()
        for p in parts:
            if p.startswith("confirm_"):
                confirm_id = p.strip(".,")
                break
    elif any(x in t for x in ("reject programming", "deny programming", "do not program", "don't program")):
        approved = False
        parts = text.strip().split()
        for p in parts:
            if p.startswith("confirm_"):
                confirm_id = p.strip(".,")
                break
    else:
        return None

    pos = get_project_os()
    proj = None
    if project_id:
        try:
            proj = pos.get(project_id)
        except Exception:
            proj = None
    if proj is None:
        proj = pos.active_project()
    if proj is None:
        return CapabilityResult(
            speech="No active project to apply the programming decision.",
            capability="engineering_workflow",
            status="error",
            evidence={"blocked": "no_project"},
        )
    state = load_workflow_state(proj["id"])
    if not state or not state.get("approval"):
        return CapabilityResult(
            speech="There is no pending programming approval for the active project.",
            capability="engineering_workflow",
            status="error",
            evidence={"blocked": "no_pending_approval"},
        )
    if confirm_id and state["approval"].get("confirm_id") != confirm_id:
        return CapabilityResult(
            speech="That confirmation id does not match the pending programming approval.",
            capability="engineering_workflow",
            status="error",
            evidence={"blocked": "confirm_id_mismatch"},
        )
    confirm_id = state["approval"]["confirm_id"]
    return run_engineering_workflow(
        request_text=state.get("request_text") or "resume",
        project_id=proj["id"],
        confirm_id=confirm_id,
        confirm_approved=approved,
    )
