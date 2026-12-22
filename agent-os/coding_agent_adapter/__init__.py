"""Provider-independent coding-agent adapter (PYRA-FR-COD-*, IF-16 / IF-16.1)."""

from .adapter import CodingAgentAdapter
from .contracts import CodingAgentRunRequest, CodingAgentRunResult
from .cursor_local import CursorCloudAgentsProvider, CursorLocalSdkProvider

__all__ = [
    "CodingAgentAdapter",
    "CodingAgentRunRequest",
    "CodingAgentRunResult",
    "CursorLocalSdkProvider",
    "CursorCloudAgentsProvider",
]
