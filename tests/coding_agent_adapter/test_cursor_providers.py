"""Cursor Local SDK and Cloud provider tests.

These tests inspect host/runtime blockers and mocked provider behaviour.
They are not live Cursor SDK integration tests.
"""

from __future__ import annotations

from coding_agent_adapter.adapter import CodingAgentAdapter
from coding_agent_adapter.contracts import CodingAgentRunRequest
from coding_agent_adapter.cursor_local import CursorCloudAgentsProvider, CursorLocalSdkProvider
from project_os import ProjectOS


def _env(tmp_path):
    work = tmp_path / "PyraWork"
    work.mkdir()
    (work / "global").mkdir()
    (work / "projects").mkdir()
    pos = ProjectOS(work)
    proj = pos.create(name="Cursor", goal="provider", make_active=True)
    adapter = CodingAgentAdapter(
        project_os=pos,
        providers={
            "cursor_local_sdk": CursorLocalSdkProvider(),
            "cursor_cloud_agents": CursorCloudAgentsProvider(),
        },
        credential_store={"cursor_key": "cursor-secret-value"},
    )
    return pos, proj, adapter


def test_local_sdk_provider_disabled_when_runtime_missing(tmp_path):
    pos, proj, adapter = _env(tmp_path)
    provider = CursorLocalSdkProvider()
    discovered = {row["provider_id"]: row for row in adapter.list_providers()}
    result = adapter.run(
        CodingAgentRunRequest(
            project_id=proj["id"],
            task_id="task_cursor_1",
            prompt="do not include cursor-secret-value",
            provider_id="cursor_local_sdk",
            credential_ref="cursor_key",
        )
    )
    assert provider.available() is False
    assert "node_runtime_absent" in provider.blocker() or "cursor_sdk_absent" in provider.blocker()
    assert discovered["cursor_local_sdk"]["available"] is False
    assert result.status == "failed"
    assert result.state == "UNAVAILABLE"
    assert "cursor-secret-value" not in str(result.to_dict())
    pos.close()


def test_mocked_local_auth_failure_is_not_live(tmp_path, monkeypatch):
    pos, proj, adapter = _env(tmp_path)
    provider = CursorLocalSdkProvider()

    def fake_run(request, *, secret):
        from coding_agent_adapter.contracts import ProviderRunResult

        return ProviderRunResult(
            status="failed",
            summary="authentication failed for cursor-secret-value",
            errors=["authentication_failed"],
        )

    monkeypatch.setattr(provider, "available", lambda: True)
    monkeypatch.setattr(provider, "run", fake_run)
    adapter.register_provider(provider)
    result = adapter.run(
        CodingAgentRunRequest(
            project_id=proj["id"],
            task_id="task_cursor_2",
            prompt="auth",
            provider_id="cursor_local_sdk",
            credential_ref="cursor_key",
        )
    )
    assert result.status == "failed"
    assert result.state == "FAILED"
    assert "cursor-secret-value" not in str(result.to_dict())
    pos.close()


def test_mocked_rate_limit_and_cancel(tmp_path, monkeypatch):
    pos, proj, adapter = _env(tmp_path)
    provider = CursorLocalSdkProvider()

    def fake_run(request, *, secret):
        from coding_agent_adapter.contracts import ProviderRunResult

        if request.cancel:
            return ProviderRunResult(status="cancelled", summary="cancelled", errors=["cancelled"])
        return ProviderRunResult(
            status="failed",
            summary="rate limited",
            errors=["rate_limited"],
            rate_limited=True,
        )

    monkeypatch.setattr(provider, "available", lambda: True)
    monkeypatch.setattr(provider, "run", fake_run)
    adapter.register_provider(provider)
    limited = adapter.run(
        CodingAgentRunRequest(
            project_id=proj["id"],
            task_id="task_cursor_3",
            prompt="limit",
            provider_id="cursor_local_sdk",
        )
    )
    cancelled = adapter.run(
        CodingAgentRunRequest(
            project_id=proj["id"],
            task_id="task_cursor_4",
            prompt="cancel",
            provider_id="cursor_local_sdk",
            cancel=True,
        )
    )
    assert limited.state == "RATE_LIMITED"
    assert cancelled.state == "CANCELLED"
    pos.close()


def test_cloud_provider_is_disabled_and_makes_no_api_call(tmp_path):
    pos, proj, adapter = _env(tmp_path)
    provider = CursorCloudAgentsProvider()
    result = adapter.run(
        CodingAgentRunRequest(
            project_id=proj["id"],
            task_id="task_cloud_1",
            prompt="cloud",
            provider_id="cursor_cloud_agents",
        )
    )
    assert provider.enabled is False
    assert provider.available() is False
    assert result.state == "UNAVAILABLE"
    assert "provider_disabled" in result.errors or "provider_unavailable" in result.errors
    pos.close()
