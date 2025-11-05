from abc import ABC, abstractmethod
from typing import Any, Dict


class AgentRunner(ABC):
    def __init__(self, config: Dict[str, Any]):
        self.config = config

    @abstractmethod
    async def run(self, payload: Dict[str, Any] | None = None) -> Dict[str, Any]:
        """Execute the agent with the provided payload and return structured results."""


class AgentExecutionError(Exception):
    """Raised when an agent execution fails."""


class UnsupportedFrameworkError(Exception):
    """Raised when an unsupported framework is requested."""
