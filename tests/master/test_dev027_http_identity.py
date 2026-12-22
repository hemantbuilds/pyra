"""DEV-027 — HTTP callers cannot assign Broker identity or authority."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from master import api as api_mod
from master.broker_service import reset_broker
from master.project_service import reset_project_os
from project_os import ProjectOS


@pytest.fixture
def env(tmp_path, monkeypatch):
    work = tmp_path / "PyraWork"
    work.mkdir()
    (work / "global").mkdir()
    (work / "projects").mkdir()
    pos = reset_project_os(work)
    proj = pos.create("Authz", make_active=True)
    reset_broker(work, project_resolver=pos.active_project)
    monkeypatch.setattr(api_mod.gateway, "ollama_reachable", lambda: False)
    client = TestClient(api_mod.app)
    auth = {"Authorization": f"Bearer {api_mod.SETTINGS.token}"}
    return {"client": client, "auth": auth, "proj": proj, "pos": pos}


def test_fabricated_principal_rejected(env):
    r = env["client"].post(
        "/broker/v1/call",
        json={"tool": "get_system_info", "arguments": {}, "principal": "engineering_os"},
        headers=env["auth"],
    )
    assert r.status_code == 403


def test_elevated_max_level_rejected(env):
    r = env["client"].post(
        "/broker/v1/call",
        json={"tool": "get_system_info", "arguments": {}, "max_level": "L3"},
        headers=env["auth"],
    )
    assert r.status_code == 403


def test_omitted_identity_uses_server_policy(env):
    r = env["client"].post(
        "/broker/v1/call",
        json={"tool": "get_system_info", "arguments": {}},
        headers=env["auth"],
    )
    assert r.status_code == 200
    assert r.json()["ok"] is True


def test_engineering_os_client_claim_rejected(env):
    r = env["client"].post(
        "/broker/v1/call",
        json={"tool": "west_build", "arguments": {}, "client": "engineering_os", "max_level": "L1"},
        headers=env["auth"],
    )
    assert r.status_code == 403


def test_session_authority_claim_rejected(env):
    r = env["client"].post(
        "/broker/v1/call",
        json={"tool": "get_system_info", "arguments": {}, "session_id": "forged"},
        headers=env["auth"],
    )
    assert r.status_code == 403


def test_l2_without_engineering_session_denied(env):
    r = env["client"].post(
        "/broker/v1/call",
        json={"tool": "west_build", "arguments": {"board": "x", "source_dir": "."}, "max_level": "L1"},
        headers=env["auth"],
    )
    assert r.status_code == 200
    body = r.json()
    assert body["ok"] is False
    assert body["status"] == "denied"


def test_l3_without_approval_denied(env):
    r = env["client"].post(
        "/broker/v1/call",
        json={"tool": "program_firmware", "arguments": {}, "max_level": "L1"},
        headers=env["auth"],
    )
    assert r.status_code == 200
    assert r.json()["ok"] is False
    assert r.json()["status"] == "denied"


def test_project_scope_modification_rejected(env):
    other = env["pos"].create("Other", make_active=False)
    r = env["client"].post(
        "/broker/v1/call",
        json={"tool": "get_system_info", "arguments": {}, "project_id": other["id"]},
        headers=env["auth"],
    )
    assert r.status_code == 403


def test_agents_run_cannot_claim_l2(env):
    r = env["client"].post(
        "/v1/agents/run",
        json={"capability": "system.health", "max_level": "L2", "project_id": env["proj"]["id"]},
        headers=env["auth"],
    )
    assert r.status_code == 403


def test_caller_cannot_deescalate_or_reassign_level(env):
    r = env["client"].post(
        "/broker/v1/call",
        json={"tool": "get_system_info", "arguments": {}, "max_level": "L0"},
        headers=env["auth"],
    )
    assert r.status_code == 403


def test_agents_run_cannot_claim_principal(env):
    r = env["client"].post(
        "/v1/agents/run",
        json={
            "capability": "system.health",
            "project_id": env["proj"]["id"],
            "principal": "engineering_os",
        },
        headers=env["auth"],
    )
    assert r.status_code == 403
