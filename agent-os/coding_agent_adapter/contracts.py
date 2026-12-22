"""Coding-agent adapter contracts derived from PYRA-FR-COD and ICD IF-16 TARGET."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass
class ProposedChange:
    path: str
    content: str
    action: str = "write"


@dataclass
class HostOperation:
    tool: str
    arguments: dict[str, Any] = field(default_factory=dict)
    max_level: str = "L1"


@dataclass
class CodingAgentRunRequest:
    project_id: str
    task_id: str
    prompt: str
    provider_id: str
    agent_id: str = "external_coding_agent"
    run_id: Optional[str] = None
    workspace_path: Optional[str] = None
    cancel: bool = False
    credential_ref: Optional[str] = None
    principal: str = "coding_agent_adapter"
    client: str = "coding_agent_adapter"
    timeout_s: float = 90.0


@dataclass
class ProviderRunResult:
    status: str
    summary: str = ""
    proposed_changes: list[ProposedChange] = field(default_factory=list)
    host_operations: list[HostOperation] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    rate_limited: bool = False
    unavailable: bool = False


@dataclass
class CodingAgentRunResult:
    run_id: str
    provider_id: str
    agent_id: str
    project_id: str
    task_id: str
    status: str
    summary: str = ""
    reviewable_changes: list[dict[str, Any]] = field(default_factory=list)
    review_required: bool = True
    integrated_to_baseline: bool = False
    build_success: Optional[bool] = None
    hardware_verified: bool = False
    verification_implied: bool = False
    host_results: list[dict[str, Any]] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    artifact_path: Optional[str] = None
    state: str = "CREATED"
    principal: str = "coding_agent_adapter"
    client: str = "coding_agent_adapter"
    accepted: bool = False

    def to_dict(self) -> dict[str, Any]:
        return {
            "run_id": self.run_id,
            "provider_id": self.provider_id,
            "agent_id": self.agent_id,
            "project_id": self.project_id,
            "task_id": self.task_id,
            "status": self.status,
            "state": self.state,
            "principal": self.principal,
            "client": self.client,
            "accepted": self.accepted,
            "summary": self.summary,
            "reviewable_changes": list(self.reviewable_changes),
            "review_required": self.review_required,
            "integrated_to_baseline": self.integrated_to_baseline,
            "build_success": self.build_success,
            "hardware_verified": self.hardware_verified,
            "verification_implied": self.verification_implied,
            "host_results": list(self.host_results),
            "errors": list(self.errors),
            "artifact_path": self.artifact_path,
        }
