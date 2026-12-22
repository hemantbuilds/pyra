"""Crash recovery must mark unfinished Broker operations as uncertain."""

from __future__ import annotations

from device_broker.audit import AuditLog, new_operation_id
from device_broker.broker import DeviceBroker
from device_broker.policy import BrokerPolicy
from device_broker.types import AuditStatus
from project_os import ProjectOS


def test_executing_operation_becomes_uncertain_after_restart(tmp_path):
    work = tmp_path / "PyraWork"
    work.mkdir()
    (work / "global").mkdir()
    (work / "projects").mkdir()
    pos = ProjectOS(work)
    pos.create("Uncertain")
    audit = AuditLog(work / "broker_audit.db")
    op_id = new_operation_id()
    audit.record(
        operation_id=op_id,
        status=AuditStatus.EXECUTING,
        principal="engineering_os",
        client="engineering_os",
        tool="program_firmware",
        level="L3",
        args={"board_id": "x"},
        project_id="p1",
    )
    audit.close()

    broker = DeviceBroker(BrokerPolicy(work_root=work), project_resolver=pos.active_project)
    events = broker.audit.recent(limit=20)
    recovered = [e for e in events if e["operation_id"] == op_id]
    assert recovered
    assert recovered[0]["status"] == AuditStatus.UNCERTAIN.value
    assert "not treated as success" in (recovered[0]["error"] or "")
    completed = [e for e in recovered if e["status"] == AuditStatus.COMPLETED.value]
    assert completed == []
    broker.close()
    pos.close()


def test_completed_operation_is_not_marked_uncertain(tmp_path):
    work = tmp_path / "PyraWork"
    work.mkdir()
    (work / "global").mkdir()
    (work / "projects").mkdir()
    pos = ProjectOS(work)
    pos.create("Done")
    broker = DeviceBroker(BrokerPolicy(work_root=work), project_resolver=pos.active_project)
    r = broker.invoke("get_system_info", {})
    assert r.ok
    broker.close()

    broker2 = DeviceBroker(BrokerPolicy(work_root=work), project_resolver=pos.active_project)
    events = [e for e in broker2.audit.recent(limit=50) if e["operation_id"] == r.operation_id]
    statuses = {e["status"] for e in events}
    assert AuditStatus.COMPLETED.value in statuses
    assert AuditStatus.UNCERTAIN.value not in statuses
    broker2.close()
    pos.close()
