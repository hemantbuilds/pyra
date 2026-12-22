"""Exclusive hardware device reservation and concurrency."""

from __future__ import annotations

import sqlite3
import threading
import time

from device_broker.reservation import DeviceReservationStore, composite_identity
from device_broker.broker import DeviceBroker
from device_broker.policy import BrokerPolicy
from project_os import ProjectOS


def test_composite_identity_includes_serial_and_topology():
    ident = composite_identity(vid="2341", pid="0043", serial="ABC", busnum="3", devpath="1")
    assert ident.startswith("2341:0043:ABC:3:1:")
    noserial = composite_identity(vid="2341", pid="0043", serial="", busnum="3", devpath="1")
    assert "NOSERIAL" in noserial


def test_two_clients_same_device(tmp_path):
    store = DeviceReservationStore(tmp_path / "res.db")
    ident = composite_identity(vid="2341", pid="0043", serial="S1", busnum="3", devpath="1")
    first = store.acquire(ident, owner="client-a", ttl_s=30)
    assert first["owner"] == "client-a"
    try:
        store.acquire(ident, owner="client-b", ttl_s=30)
        assert False, "second client acquired exclusive device"
    except PermissionError:
        pass
    assert store.release(ident, owner="client-a") is True
    second = store.acquire(ident, owner="client-b", ttl_s=30)
    assert second["owner"] == "client-b"
    store.close()


def test_stale_lock_recovered_after_expiry(tmp_path):
    store = DeviceReservationStore(tmp_path / "res.db")
    ident = "dev-1"
    store.acquire(ident, owner="crashed", ttl_s=0.05)
    time.sleep(0.08)
    recovered = store.recover_stale()
    assert recovered >= 1
    got = store.acquire(ident, owner="next", ttl_s=10)
    assert got["owner"] == "next"
    store.close()


def test_reservation_survives_store_reopen(tmp_path):
    path = tmp_path / "res.db"
    store = DeviceReservationStore(path)
    store.acquire("dev-restart", owner="holder", ttl_s=60)
    store.close()
    store2 = DeviceReservationStore(path)
    current = store2.current("dev-restart")
    assert current is not None and current["active"] is True
    try:
        store2.acquire("dev-restart", owner="other", ttl_s=10)
        assert False
    except PermissionError:
        pass
    store2.close()


def test_identical_vid_pid_different_serial_are_distinct():
    a = composite_identity(vid="2341", pid="0043", serial="AAA", busnum="3", devpath="1")
    b = composite_identity(vid="2341", pid="0043", serial="BBB", busnum="3", devpath="2")
    assert a != b


def test_path_change_does_not_transfer_lock(tmp_path):
    store = DeviceReservationStore(tmp_path / "res.db")
    ident = composite_identity(vid="2341", pid="0043", serial="SER", busnum="3", devpath="1")
    store.acquire(ident, owner="holder", ttl_s=30, device_path="/dev/ttyACM0")
    # Reconnect with a new path must keep the same identity lock.
    try:
        store.acquire(ident, owner="other", ttl_s=30, device_path="/dev/ttyACM1")
        assert False
    except PermissionError:
        pass
    store.close()


def test_reservation_store_failure_fails_closed(tmp_path):
    store = DeviceReservationStore(tmp_path / "res.db")
    store.close()
    try:
        store.acquire("dev-fail", owner="client-a", ttl_s=10)
        assert False, "reservation succeeded after store failure"
    except PermissionError as exc:
        assert "unavailable" in str(exc)


def test_serial_capture_requires_exclusive_reservation(tmp_path):
    work = tmp_path / "PyraWork"
    work.mkdir()
    (work / "global").mkdir()
    (work / "projects").mkdir()
    pos = ProjectOS(work)
    proj = pos.create("Res")
    broker = DeviceBroker(BrokerPolicy(work_root=work), project_resolver=pos.active_project)
    broker._serial_backend = lambda **kw: {"success": True, "data": b"x", "truncated": False}
    broker._device_identity_map["/dev/ttyACM0"] = "id-acm0"
    broker.reservations.acquire("id-acm0", owner="other-client", ttl_s=30)
    eng = broker.create_engineering_client()
    r = eng.call(
        "serial_capture_passive",
        {"device": "/dev/ttyACM0", "baudrate": 115200, "duration_s": 0.2},
        project_id=proj["id"],
    )
    assert r.ok is False
    broker.close()
    pos.close()
