"""Specified coding-agent adapter behaviour (PYRA-FR-COD-001..008,010)."""

from __future__ import annotations

import time
from pathlib import Path

import pytest

from coding_agent_adapter.adapter import CodingAgentAdapter
from coding_agent_adapter.contracts import CodingAgentRunRequest, HostOperation, ProposedChange, ProviderRunResult
from coding_agent_adapter.providers import RateLimitedProvider, ReviewStubProvider, UnavailableProvider
from device_broker.broker import DeviceBroker
from device_broker.policy import BrokerPolicy
from project_os import ProjectOS
from project_os.engineering_artifacts import load_latest_artifact, save_engineering_artifact


class SlowProvider:
    provider_id = "slow_stub"

    def available(self) -> bool:
        return True

    def run(self, request, *, secret):
        time.sleep(1.5)
        return ProviderRunResult(status="completed", summary="slow", proposed_changes=[])

    def cancel(self, run_id: str) -> None:
        return None


@pytest.fixture
def env(tmp_path):
    work = tmp_path / "PyraWork"
    work.mkdir()
    (work / "global").mkdir()
    (work / "projects").mkdir()
    pos = ProjectOS(work)
    proj = pos.create(name="Coding", goal="adapter", make_active=True)
    baseline = Path(proj["workspace_path"]) / "baseline.txt"
    baseline.write_text("protected\n", encoding="utf-8")
    broker = DeviceBroker(BrokerPolicy(work_root=work), project_resolver=pos.active_project)
    client = broker.create_client(principal="coding_agent_adapter", client="coding_agent_adapter", max_level="L1")
    adapter = CodingAgentAdapter(
        project_os=pos,
        providers={"review_stub": ReviewStubProvider()},
        broker_client=client,
        credential_store={"cursor_key": "super-secret-value"},
    )
    yield {
        "work": work,
        "pos": pos,
        "proj": proj,
        "broker": broker,
        "adapter": adapter,
        "baseline": baseline,
    }
    pos.close()


def _req(env, **kwargs) -> CodingAgentRunRequest:
    data = dict(
        project_id=env["proj"]["id"],
        task_id="task_coding_1",
        prompt="Add a helper function",
        provider_id="review_stub",
        agent_id="external_coding_agent",
    )
    data.update(kwargs)
    return CodingAgentRunRequest(**data)


def test_workspace_escape_blocked_and_changes_are_reviewable(env):
    outside = env["adapter"].run(_req(env, workspace_path=str(env["work"] / "other")))
    assert outside.status == "blocked"
    assert "workspace_escape" in outside.errors

    result = env["adapter"].run(_req(env))
    assert result.status == "completed"
    assert result.state == "COMPLETED"
    assert result.review_required is True
    assert result.reviewable_changes
    assert result.integrated_to_baseline is False
    assert env["baseline"].read_text(encoding="utf-8") == "protected\n"


def test_coding_agent_cannot_self_grant_l3(env):
    provider = ReviewStubProvider()
    original = provider.run

    def run_with_l3(request, *, secret):
        out = original(request, secret=secret)
        out.host_operations = [
            HostOperation(tool="program_firmware", arguments={"artifact_path": "x"}, max_level="L3")
        ]
        return out

    provider.run = run_with_l3  # type: ignore[method-assign]
    env["adapter"].register_provider(provider)
    result = env["adapter"].run(_req(env))
    assert result.status == "blocked"
    assert result.host_results
    assert result.host_results[0]["ok"] is False
    assert "L2/L3" in (result.host_results[0]["error"] or "")


def test_provider_independent_adapter_accepts_multiple_providers(env):
    env["adapter"].register_provider(UnavailableProvider())
    env["adapter"].register_provider(RateLimitedProvider())
    ok = env["adapter"].run(_req(env, provider_id="review_stub"))
    missing = env["adapter"].run(_req(env, provider_id="unavailable"))
    limited = env["adapter"].run(_req(env, provider_id="rate_limited"))
    discovered = {row["provider_id"] for row in env["adapter"].list_providers()}
    assert ok.status == "completed"
    assert missing.status == "failed"
    assert limited.status == "failed"
    assert limited.state == "RATE_LIMITED"
    assert "rate_limited" in limited.errors
    assert "review_stub" in discovered
    assert "rate_limited" in discovered


def test_run_identity_is_recorded(env):
    result = env["adapter"].run(_req(env, run_id="run_fixed_1"))
    payload = load_latest_artifact(env["work"], env["proj"]["id"], "coding_agent_run")
    assert payload is not None
    data = payload["data"]
    assert data["run_id"] == "run_fixed_1"
    assert data["agent_id"] == "external_coding_agent"
    assert data["project_id"] == env["proj"]["id"]
    assert data["task_id"] == "task_coding_1"
    assert data["principal"] == "coding_agent_adapter"
    assert data["client"] == "coding_agent_adapter"
    assert result.artifact_path


def test_cancel_and_failure_are_reported(env):
    cancelled = env["adapter"].run(_req(env, cancel=True))
    assert cancelled.status == "cancelled"
    assert cancelled.state == "CANCELLED"
    failed = env["adapter"].run(_req(env, provider_id="missing_provider"))
    assert failed.status == "failed"
    assert failed.state == "UNAVAILABLE"
    assert failed.hardware_verified is False


def test_provider_changes_are_not_auto_integrated(env):
    proposed = Path(env["proj"]["workspace_path"]) / "proposed" / "coding_agent_change.txt"
    result = env["adapter"].run(_req(env))
    assert result.integrated_to_baseline is False
    assert not proposed.exists()
    assert env["baseline"].read_text(encoding="utf-8") == "protected\n"


def test_credentials_are_redacted_from_artifacts(env):
    provider = ReviewStubProvider(
        proposed=[ProposedChange(path="notes.txt", content="token super-secret-value")]
    )
    env["adapter"].register_provider(provider)
    result = env["adapter"].run(_req(env, credential_ref="cursor_key"))
    blob = str(result.to_dict())
    payload = load_latest_artifact(env["work"], env["proj"]["id"], "coding_agent_run")
    assert "super-secret-value" not in blob
    assert "super-secret-value" not in str(payload)
    assert "[REDACTED]" in blob


def test_path_escape_in_proposed_change_is_blocked(env):
    provider = ReviewStubProvider(proposed=[ProposedChange(path="../escape.txt", content="no")])
    env["adapter"].register_provider(provider)
    result = env["adapter"].run(_req(env))
    assert result.status == "blocked"
    assert not (Path(env["proj"]["workspace_path"]).parent / "escape.txt").exists()


def test_symlink_escape_in_proposed_change_is_blocked(env):
    outside = env["work"] / "outside.txt"
    outside.write_text("secret-outside\n", encoding="utf-8")
    link = Path(env["proj"]["workspace_path"]) / "linked.txt"
    link.symlink_to(outside)
    provider = ReviewStubProvider(proposed=[ProposedChange(path="linked.txt", content="no")])
    env["adapter"].register_provider(provider)
    result = env["adapter"].run(_req(env))
    assert result.status == "blocked"
    assert outside.read_text(encoding="utf-8") == "secret-outside\n"


def test_completion_does_not_imply_build_or_hardware_success(env):
    result = env["adapter"].run(_req(env))
    assert result.status == "completed"
    assert result.build_success is None
    assert result.hardware_verified is False
    assert result.verification_implied is False
    assert result.accepted is False


def test_timeout_is_not_reported_as_completed(env):
    env["adapter"].register_provider(SlowProvider())
    result = env["adapter"].run(_req(env, provider_id="slow_stub", timeout_s=0.2, run_id="run_timeout_1"))
    assert result.status == "timed_out"
    assert result.state == "TIMED_OUT"
    assert result.verification_implied is False


def test_duplicate_terminal_run_id_is_rejected(env):
    first = env["adapter"].run(_req(env, run_id="run_dup_1"))
    second = env["adapter"].run(_req(env, run_id="run_dup_1"))
    assert first.status == "completed"
    assert second.status == "blocked"
    assert "duplicate_run_id" in second.errors


def test_human_review_does_not_integrate_baseline(env):
    result = env["adapter"].run(_req(env, run_id="run_review_1"))
    reviewed = env["adapter"].review_changes(
        project_id=env["proj"]["id"],
        run_id=result.run_id,
        decision="accepted",
        reviewer="operator",
    )
    assert reviewed.accepted is True
    assert reviewed.integrated_to_baseline is False
    assert env["baseline"].read_text(encoding="utf-8") == "protected\n"


def test_restart_recovery_does_not_treat_running_as_success(env):
    save_engineering_artifact(
        env["work"],
        env["proj"]["id"],
        "coding_agent_run",
        {
            "run_id": "run_restart_1",
            "provider_id": "review_stub",
            "agent_id": "external_coding_agent",
            "project_id": env["proj"]["id"],
            "task_id": "task_coding_1",
            "status": "failed",
            "state": "RUNNING",
            "summary": "interrupted",
            "reviewable_changes": [],
            "errors": [],
        },
        agent_id="external_coding_agent",
        task_id="task_coding_1",
    )
    recovered = CodingAgentAdapter(project_os=env["pos"], providers={"review_stub": ReviewStubProvider()})
    result = recovered.recover_run(env["proj"]["id"])
    assert result is not None
    assert result.state == "UNCERTAIN"
    assert result.status != "completed"
    assert result.verification_implied is False
