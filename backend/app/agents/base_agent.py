from abc import ABC, abstractmethod
from typing import Any


class BaseAgent(ABC):
    """A pipeline node: takes the shared workflow state and returns the
    partial state update to merge in, per LangGraph node conventions."""

    @abstractmethod
    def run(self, state: dict[str, Any]) -> dict[str, Any]: ...
