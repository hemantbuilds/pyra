"""ACR-005 — Engineering OS owns deterministic Phase 7 stage execution."""

from __future__ import annotations

import inspect
from pathlib import Path

import pytest

from agent_runtime.service import reset_agent_runtime
from device_broker.types import CallContext
from engineering_os import phase7_workflow
from engineering_os.service import EngineeringOS
from master import capabilities
from master import engineering_workflow as master_workflow
from master.broker_service import reset_broker
from master.engineering_service import reset_engineering_os
from master.engineering_workflow import handle_approval_utterance, run_engineering_workflow
from master.project_service import reset_project_os
from project_os.engineering_artifacts import load_latest_artifact

RT1170_USB = {
    "vid": "1fc9",
    "pid": "0143",
    "manufacturer": "NXP",
    "product": "MCU-Link CMSIS-DAP",
    "sysfs_path": "/sys/bus/usb/devices/1-1",
}


@pytest.fixture
def env(tmp_path):
    work = tmp_path / "PyraWork"
    work.mkdir()
    (work / "global").mkdir()
    (work / "projects").mkdir()

    capabilities.reset_registry()
    pos = reset_project_os(work)
    broker = reset_broker(work)
    reset_engineering_os()

    def ok_runner(argv, cwd, timeout, env_map):
        bdir = Path(cwd) / "build" / "zephyr"
        bdir.mkdir(parents=True, exist_ok=True)
        (bdir / "zephyr.bin").write_bytes(b"ELFBIN")
        (bdir / "zephyr.elf").write_bytes(b"ELF")
        return {
            "exit_code": 0,
            "timed_out": False,
            "stdout": "ninja: build success",
            "stderr": "",
            "resolved_executable": "/usr/bin/west",
        }

    executed = {"n": 0}

    def program_runner(**kwargs):
        executed["n"] += 1
        return {"success": True, "backend": "test", "stdout": "programmed", "stderr": ""}

    broker._build_runner = ok_runner
    broker._program_runner = program_runner
    reset_agent_runtime(broker_client=None, bootstrap=True)

    def which(name):
        return {
            "west": "/usr/bin/west",
            "cmake": "/usr/bin/cmake",
            "ninja": "/usr/bin/ninja",
            "arm-none-eabi-gcc": "/usr/bin/arm-none-eabi-gcc",
            "git": "/usr/bin/git",
            "python3": "/usr/bin/python3",
        }.get(name)

    yield {
        "work": work,
        "pos": pos,
        "broker": broker,
        "executed": executed,
        "which": which,
    }
    reset_agent_runtime()
    reset_engineering_os()
    reset_broker(work)
    reset_project_os(work)
    capabilities.reset_registry()


REQUEST = (
    "Start an embedded project. Plan the project, analyze system requirements, "
    "prepare firmware, build it, request approval before programming, "
    "and prepare a complete engineering report."
)


def _patch_bringup(env):
    orig = EngineeringOS.bringup_build

    def bringup_with_tools(self, **kwargs):
        kwargs.setdefault("which", env["which"])
        kwargs.setdefault("skip_live_discovery", True)
        kwargs.setdefault("inject_usb", [RT1170_USB])
        kwargs.setdefault("inject_serial", [])
        return orig(self, **kwargs)

    EngineeringOS.bringup_build = bringup_with_tools  # type: ignore[method-assign]
    return orig


def test_master_does_not_own_stage_order():
    master_src = inspect.getsource(master_workflow)
    eng_src = inspect.getsource(phase7_workflow)
    assert "STAGE_ORDER" not in master_src
    assert "STAGE_ORDER" in eng_src
    assert "def run_engineering_workflow" in inspect.getsource(EngineeringOS)
    assert "get_engineering_os().run_engineering_workflow" in inspect.getsource(run_engineering_workflow)


def test_engineering_os_is_stage_owner_and_persists_state(env):
    orig = _patch_bringup(env)
    try:
        result = run_engineering_workflow(
            request_text=REQUEST,
            skip_live_discovery=True,
            inject_usb=[RT1170_USB],
            inject_serial=[],
        )
    finally:
        EngineeringOS.bringup_build = orig  # type: ignore[method-assign]

    assert result.needs_confirm is not None
    assert result.needs_confirm.level.value == "L3"
    state_payload = load_latest_artifact(env["work"], result.project_id, "workflow_state")
    assert state_payload is not None
    assert state_payload["agent_id"] == "engineering_os"
    state = state_payload["data"]
    assert state["responsible_subsystem"] == "Engineering OS"
    assert state["stage"] == "awaiting_programming_approval"
    assert "planning" in state["stages"]
    assert "implementation_build" in state["stages"]


def test_recovery_represents_pending_approval_without_restart(env):
    orig = _patch_bringup(env)
    try:
        first = run_engineering_workflow(
            request_text=REQUEST,
            skip_live_discovery=True,
            inject_usb=[RT1170_USB],
            inject_serial=[],
        )
        recovered = run_engineering_workflow(
            request_text=REQUEST,
            project_id=first.project_id,
            skip_live_discovery=True,
            inject_usb=[RT1170_USB],
            inject_serial=[],
        )
    finally:
        EngineeringOS.bringup_build = orig  # type: ignore[method-assign]

    assert recovered.needs_confirm is not None
    assert recovered.needs_confirm.id == first.needs_confirm.id
    assert recovered.evidence.get("recovered") is True
    assert env["executed"]["n"] == 0


def test_user_confirmation_and_duplicate_confirm_rejected(env):
    orig = _patch_bringup(env)
    try:
        pending = run_engineering_workflow(
            request_text=REQUEST,
            skip_live_discovery=True,
            inject_usb=[RT1170_USB],
            inject_serial=[],
        )
        done = handle_approval_utterance(
            f"approve programming {pending.needs_confirm.id}",
            project_id=pending.project_id,
        )
        duplicate = handle_approval_utterance(
            f"approve programming {pending.needs_confirm.id}",
            project_id=pending.project_id,
        )
    finally:
        EngineeringOS.bringup_build = orig  # type: ignore[method-assign]

    assert done is not None
    assert done.evidence.get("stage") == "complete"
    assert (done.evidence.get("programming_result") or {}).get("success") is True
    assert env["executed"]["n"] == 1
    assert duplicate is not None
    assert duplicate.status == "error"
    assert duplicate.evidence.get("blocked") == "duplicate_confirm"
    assert env["executed"]["n"] == 1


def test_specialist_failure_stops_workflow(env, monkeypatch):
    def fail_specialist(**kwargs):
        return {
            "agent_id": kwargs["agent_id"],
            "task_id": "task_fail",
            "status": "failed",
            "summary": "injected failure",
            "output": None,
            "errors": ["injected"],
            "evidence": [],
            "lifecycle": [],
        }

    monkeypatch.setattr(phase7_workflow, "_run_specialist", fail_specialist)
    result = run_engineering_workflow(
        request_text=REQUEST,
        skip_live_discovery=True,
        inject_usb=[RT1170_USB],
        inject_serial=[],
    )
    assert result.status == "error"
    assert result.evidence.get("overall_status") == "failed"
    assert result.needs_confirm is None
    assert env["executed"]["n"] == 0


def test_blocked_verification_remains_blocked_without_flash(env):
    orig = _patch_bringup(env)
    try:
        pending = run_engineering_workflow(
            request_text=REQUEST,
            skip_live_discovery=True,
            inject_usb=[RT1170_USB],
            inject_serial=[],
        )
        rejected = handle_approval_utterance(
            f"reject programming {pending.needs_confirm.id}",
            project_id=pending.project_id,
        )
    finally:
        EngineeringOS.bringup_build = orig  # type: ignore[method-assign]

    assert rejected is not None
    prog = rejected.evidence.get("programming_result") or {}
    vrep = rejected.evidence.get("verification_report") or {}
    cases = vrep.get("test_cases") or []
    prog_cases = [
        c for c in cases
        if "PROG" in str(c.get("test_id") or "").upper() or c.get("requirement_id") == "REQ-005"
    ]
    assert prog.get("blocked") is True
    assert prog.get("success") is not True
    assert prog_cases
    assert all(c.get("status") == "blocked" for c in prog_cases)
    assert (vrep.get("overall_status") or "").lower() != "pass"
    assert not rejected.evidence.get("flash_attempted")
    assert env["executed"]["n"] == 0
    assert rejected.evidence.get("hardware_verified") is False


def test_broker_l3_still_required_for_programming(env):
    orig = _patch_bringup(env)
    try:
        pending = run_engineering_workflow(
            request_text=REQUEST,
            skip_live_discovery=True,
            inject_usb=[RT1170_USB],
            inject_serial=[],
        )
        approval = pending.evidence["approval"]
        denied = env["broker"].invoke(
            "program_firmware",
            {
                "artifact_path": approval["artifact_path"],
                "artifact_sha256": approval["artifact_sha256"],
                "board_id": approval["board_id"],
                "device_identity": approval["device_identity"],
                "programmer": approval["programmer"],
                "memory_address": approval["memory_address"],
                "erase_required": False,
            },
            ctx=CallContext(
                max_level="L2",
                principal="engineering_os",
                client="engineering_os",
                project_id=pending.project_id,
            ),
        )
    finally:
        EngineeringOS.bringup_build = orig  # type: ignore[method-assign]

    assert denied.ok is False
    assert env["executed"]["n"] == 0
