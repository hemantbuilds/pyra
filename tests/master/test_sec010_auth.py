"""SEC-010 — Master API authentication fails closed."""

from __future__ import annotations

from dataclasses import replace

import pytest
from fastapi.testclient import TestClient

from master import api as api_mod
from master.config import Settings

PROTECTED = [
    ("POST", "/v1/interact", {"text": "what can you do", "source": "cli"}),
    ("POST", "/dot/v1/interact", {"text": "what can you do", "source": "mark", "metadata": {"from_mark": True}}),
    ("GET", "/v1/capabilities", None),
    ("GET", "/v1/projects", None),
    ("GET", "/v1/projects/active/context", None),
    ("GET", "/v1/agents", None),
    ("POST", "/v1/agents/run", {"capability": "system.health", "description": "auth test"}),
    ("GET", "/broker/v1/tools", None),
    ("POST", "/broker/v1/call", {"tool": "get_system_info", "arguments": {}}),
]


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(api_mod.gateway, "ollama_reachable", lambda: False)
    return TestClient(api_mod.app)


def _call(client, method, path, body, headers=None):
    if method == "GET":
        return client.get(path, headers=headers or {})
    return client.post(path, json=body or {}, headers=headers or {})


@pytest.mark.parametrize("method,path,body", PROTECTED)
def test_missing_authorization_rejected(client, method, path, body):
    r = _call(client, method, path, body)
    assert r.status_code == 401
    assert "token" not in (r.text or "").lower() or "authentication required" in r.text


@pytest.mark.parametrize("method,path,body", PROTECTED)
def test_invalid_token_rejected(client, method, path, body):
    r = _call(client, method, path, body, {"Authorization": "Bearer wrong-token"})
    assert r.status_code == 401


@pytest.mark.parametrize("method,path,body", PROTECTED)
def test_malformed_header_rejected(client, method, path, body):
    r = _call(client, method, path, body, {"Authorization": "Token abc"})
    assert r.status_code == 401


@pytest.mark.parametrize("method,path,body", PROTECTED)
def test_empty_authorization_rejected(client, method, path, body):
    r = _call(client, method, path, body, {"Authorization": ""})
    assert r.status_code == 401
    r2 = _call(client, method, path, body, {"Authorization": "Bearer "})
    assert r2.status_code == 401


@pytest.mark.parametrize("method,path,body", PROTECTED)
def test_valid_token_accepted(client, method, path, body):
    headers = {"Authorization": f"Bearer {api_mod.SETTINGS.token}"}
    r = _call(client, method, path, body, headers)
    assert r.status_code != 401


def test_public_health_endpoints_remain_public(client):
    assert client.get("/healthz").status_code == 200
    assert client.get("/dot/v1/health").status_code == 200


def test_unconfigured_token_fails_closed(client, monkeypatch):
    monkeypatch.setattr(api_mod, "SETTINGS", replace(api_mod.SETTINGS, token="", allow_unauthenticated=False))
    r = client.get("/v1/capabilities")
    assert r.status_code == 401


def test_expired_token_rejected(client, monkeypatch):
    monkeypatch.setattr(
        api_mod,
        "SETTINGS",
        replace(api_mod.SETTINGS, token_expires_at="2000-01-01T00:00:00+00:00"),
    )
    r = client.get(
        "/v1/capabilities",
        headers={"Authorization": f"Bearer {api_mod.SETTINGS.token}"},
    )
    assert r.status_code == 401


def test_auth_failure_does_not_echo_secret(client):
    secret = api_mod.SETTINGS.token
    r = client.get("/v1/capabilities", headers={"Authorization": f"Bearer {secret}-nope"})
    assert r.status_code == 401
    assert secret not in r.text


def test_default_token_rejected_on_non_loopback(client, monkeypatch):
    monkeypatch.setattr(
        api_mod,
        "SETTINGS",
        replace(api_mod.SETTINGS, host="0.0.0.0", token="dev-local-token"),
    )
    r = client.get(
        "/v1/capabilities",
        headers={"Authorization": "Bearer dev-local-token"},
    )
    assert r.status_code == 401


def test_shorter_invalid_token_rejected(client):
    r = client.get("/v1/capabilities", headers={"Authorization": "Bearer x"})
    assert r.status_code == 401


def test_internal_error_does_not_leak_exception_text(monkeypatch):
    from master import capabilities as caps

    monkeypatch.setattr(api_mod.gateway, "ollama_reachable", lambda: False)

    def boom():
        raise RuntimeError("secret-path-/tmp/internal")

    monkeypatch.setattr(caps, "list_capabilities", boom)
    client = TestClient(api_mod.app, raise_server_exceptions=False)
    r = client.get(
        "/v1/capabilities",
        headers={"Authorization": f"Bearer {api_mod.SETTINGS.token}"},
    )
    assert r.status_code == 500
    assert "internal error" in r.text
    assert "secret-path" not in r.text
    assert "RuntimeError" not in r.text
