"""Provider-independent coding-agent backends. ACP is not implemented."""

from __future__ import annotations

from typing import Protocol

from .contracts import CodingAgentRunRequest, ProposedChange, ProviderRunResult


class CodingAgentProvider(Protocol):
    provider_id: str

    def available(self) -> bool: ...

    def run(self, request: CodingAgentRunRequest, *, secret: str | None) -> ProviderRunResult: ...

    def cancel(self, run_id: str) -> None: ...


class UnavailableProvider:
    """Fail-closed provider used when no authorized coding backend is configured."""

    provider_id = "unavailable"

    def available(self) -> bool:
        return False

    def run(self, request: CodingAgentRunRequest, *, secret: str | None) -> ProviderRunResult:
        return ProviderRunResult(
            status="failed",
            summary="No authorized coding-agent provider is configured.",
            errors=["provider_unavailable"],
            unavailable=True,
        )

    def cancel(self, run_id: str) -> None:
        return None


class ReviewStubProvider:
    """Local test provider that proposes reviewable changes and never mutates the baseline."""

    provider_id = "review_stub"

    def __init__(self, *, proposed: list[ProposedChange] | None = None):
        self._proposed = list(proposed or [])
        self._cancelled: set[str] = set()

    def available(self) -> bool:
        return True

    def run(self, request: CodingAgentRunRequest, *, secret: str | None) -> ProviderRunResult:
        if request.run_id and request.run_id in self._cancelled:
            return ProviderRunResult(status="cancelled", summary="Run cancelled", errors=["cancelled"])
        changes = self._proposed or [
            ProposedChange(path="proposed/coding_agent_change.txt", content=request.prompt[:500])
        ]
        return ProviderRunResult(
            status="completed",
            summary="Proposed reviewable changes",
            proposed_changes=changes,
        )

    def cancel(self, run_id: str) -> None:
        self._cancelled.add(run_id)


class RateLimitedProvider:
    provider_id = "rate_limited"

    def available(self) -> bool:
        return True

    def run(self, request: CodingAgentRunRequest, *, secret: str | None) -> ProviderRunResult:
        return ProviderRunResult(
            status="failed",
            summary="Provider rate limit reached",
            errors=["rate_limited"],
            rate_limited=True,
        )

    def cancel(self, run_id: str) -> None:
        return None
