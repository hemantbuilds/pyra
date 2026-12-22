"""Durable Broker sessions and L3 approvals."""

from __future__ import annotations

import hashlib
import threading
from pathlib import Path

from device_broker.broker import DeviceBroker
from device_broker.policy import BrokerPolicy
from project_os import ProjectOS


def _env(tmp_path):
    work = tmp_path / "PyraWork"
    work.mkdir()
    (work / "global").mkdir()
    (work / "projects").mkdir()
    pos = ProjectOS(work)
    proj = pos.create(name="Dur", goal="persist")
    broker = DeviceBroker(BrokerPolicy(work_root=work), project_resolver=pos.active_project)
    return work, pos, proj, broker


def test_session_survives_restart(tmp_path):
    work, pos, proj, broker = _env(tmp_path)
    eng = broker.create_engineering_client()
    sid = eng.session_id
    broker.close()

    broker2 = DeviceBroker(BrokerPolicy(work_root=work), project_resolver=pos.active_project)
    loaded = broker2._load_session(sid)
    assert loaded is not None
    assert loaded.principal == "engineering_os"
    broker2.close()
    pos.close()


def test_expired_session_rejected_after_restart(tmp_path):
    work, pos, proj, broker = _env(tmp_path)
    broker.session_ttl_s = -1
    eng = broker.create_engineering_client()
    sid = eng.session_id
    broker.close()
    broker2 = DeviceBroker(BrokerPolicy(work_root=work), project_resolver=pos.active_project)
    assert broker2._load_session(sid) is None
    broker2.close()
    pos.close()


def test_revoked_session_remains_revoked(tmp_path):
    work, pos, proj, broker = _env(tmp_path)
    eng = broker.create_engineering_client()
    sid = eng.session_id
    assert broker.revoke_session(sid) is True
    broker.close()
    broker2 = DeviceBroker(BrokerPolicy(work_root=work), project_resolver=pos.active_project)
    assert broker2._load_session(sid) is None
    broker2.close()
    pos.close()


def _mint(broker, proj, artifact):
    sha = hashlib.sha256(artifact.read_bytes()).hexdigest()
    return broker.mint_programming_approval(
        project_id=proj["id"],
        board_id="board",
        device_identity="usb:test",
        artifact_sha256=sha,
        programmer="pyocd",
        memory_address="0x0",
    )


def test_approval_survives_restart(tmp_path):
    work, pos, proj, broker = _env(tmp_path)
    artifact = Path(proj["workspace_path"]) / "fw.bin"
    artifact.write_bytes(b"FW")
    tok = _mint(broker, proj, artifact)
    broker.close()
    broker2 = DeviceBroker(BrokerPolicy(work_root=work), project_resolver=pos.active_project)
    peeked = broker2.approvals.peek(tok.token_id)
    assert peeked is not None
    assert peeked.used is False
    broker2.close()
    pos.close()


def test_consumed_approval_cannot_be_reused(tmp_path):
    work, pos, proj, broker = _env(tmp_path)
    artifact = Path(proj["workspace_path"]) / "fw.bin"
    artifact.write_bytes(b"FW")
    sha = hashlib.sha256(artifact.read_bytes()).hexdigest()
    tok = _mint(broker, proj, artifact)
    broker.approvals.validate_and_consume(
        token_id=tok.token_id,
        operation="program_firmware",
        project_id=proj["id"],
        board_id="board",
        device_identity="usb:test",
        artifact_sha256=sha,
        programmer="pyocd",
        memory_address="0x0",
    )
    broker.close()
    broker2 = DeviceBroker(BrokerPolicy(work_root=work), project_resolver=pos.active_project)
    try:
        broker2.approvals.validate_and_consume(
            token_id=tok.token_id,
            operation="program_firmware",
            project_id=proj["id"],
            board_id="board",
            device_identity="usb:test",
            artifact_sha256=sha,
            programmer="pyocd",
            memory_address="0x0",
        )
        assert False, "consumed approval reused"
    except PermissionError:
        pass
    broker2.close()
    pos.close()


def test_concurrent_approval_consumption_allows_one(tmp_path):
    work, pos, proj, broker = _env(tmp_path)
    artifact = Path(proj["workspace_path"]) / "fw.bin"
    artifact.write_bytes(b"FW")
    sha = hashlib.sha256(artifact.read_bytes()).hexdigest()
    tok = _mint(broker, proj, artifact)
    results = []

    def consume():
        try:
            broker.approvals.validate_and_consume(
                token_id=tok.token_id,
                operation="program_firmware",
                project_id=proj["id"],
                board_id="board",
                device_identity="usb:test",
                artifact_sha256=sha,
                programmer="pyocd",
                memory_address="0x0",
            )
            results.append("ok")
        except PermissionError:
            results.append("denied")

    threads = [threading.Thread(target=consume) for _ in range(8)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert results.count("ok") == 1
    broker.close()
    pos.close()


def test_store_failure_fails_closed(tmp_path, monkeypatch):
    work, pos, proj, broker = _env(tmp_path)
    eng = broker.create_engineering_client()

    def boom(_sid):
        raise PermissionError("broker state store unavailable: OperationalError")

    monkeypatch.setattr(broker.state, "get_session", boom)
    r = eng.call("west_build", {"board": "x", "source_dir": str(proj["workspace_path"])}, project_id=proj["id"])
    assert r.ok is False
    assert r.status == "denied"
    broker.close()
    pos.close()
