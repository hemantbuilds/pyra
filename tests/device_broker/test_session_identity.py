"""Broker sessions bind principal and client identity."""

from __future__ import annotations

from pathlib import Path

import pytest

from device_broker.broker import DeviceBroker
from device_broker.policy import BrokerPolicy
from device_broker.types import CallContext
from project_os import ProjectOS


@pytest.fixture
def env(tmp_path):
    work = tmp_path / "PyraWork"
    work.mkdir()
    (work / "global").mkdir()
    (work / "projects").mkdir()
    pos = ProjectOS(work)
    proj = pos.create("Bind", make_active=True)
    broker = DeviceBroker(BrokerPolicy(work_root=work), project_resolver=pos.active_project)
    executed = {"n": 0}

    def runner(*a, **k):
        executed["n"] += 1
        return {
            "exit_code": 0,
            "timed_out": False,
            "stdout": "ok",
            "stderr": "",
            "resolved_executable": "/usr/bin/west",
        }

    broker._build_runner = runner
    src = Path(proj["workspace_path"]) / "app"
    src.mkdir(parents=True)
    yield {
        "pos": pos,
        "proj": proj,
        "broker": broker,
        "eng": broker.create_engineering_client(),
        "src": src,
        "executed": executed,
    }
    broker.close()
    pos.close()


def _west_args(env):
    return {
        "board": "mimxrt1170_evk@B/mimxrt1176/cm7",
        "source_dir": str(env["src"]),
    }


def test_matching_session_identity_allows_l2(env):
    before = env["executed"]["n"]
    r = env["eng"].call("west_build", _west_args(env), project_id=env["proj"]["id"])
    assert r.ok
    assert env["executed"]["n"] == before + 1


def test_session_principal_mismatch_denied(env):
    before = env["executed"]["n"]
    r = env["broker"].invoke(
        "west_build",
        _west_args(env),
        ctx=CallContext(
            principal="agent:evil",
            client="engineering_os",
            max_level="L2",
            project_id=env["proj"]["id"],
            session_id=env["eng"].session_id,
        ),
    )
    assert r.status == "denied"
    assert "principal mismatch" in (r.error or "")
    assert env["executed"]["n"] == before


def test_session_client_mismatch_denied(env):
    before = env["executed"]["n"]
    r = env["eng"].call(
        "west_build",
        _west_args(env),
        project_id=env["proj"]["id"],
        client="http",
    )
    assert r.status == "denied"
    assert "client mismatch" in (r.error or "")
    assert env["executed"]["n"] == before


def test_session_cannot_escalate_via_caller_max_level(env):
    untrusted = env["broker"].create_client(principal="master", client="master", max_level="L1")
    before = env["executed"]["n"]
    r = env["broker"].invoke(
        "west_build",
        _west_args(env),
        ctx=CallContext(
            principal="master",
            client="master",
            max_level="L3",
            project_id=env["proj"]["id"],
            session_id=untrusted.session_id,
        ),
    )
    assert r.status == "denied"
    assert env["executed"]["n"] == before
