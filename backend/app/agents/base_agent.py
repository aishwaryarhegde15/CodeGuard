from abc import ABC, abstractmethod
from typing import Dict, Any

class BaseAgent(ABC):
    """
    Interface for all code analysis agents.
    Every agent must implement the analyze method.
    """

    @abstractmethod
    async def analyze(self, code: str) -> Dict[str, Any]:
        """
        Analyzes the provided code and returns a structured dictionary
        containing the agent's findings, issues, and metrics.

        Args:
            code (str): The source code to analyze.

        Returns:
            Dict[str, Any]: A dictionary containing:
                - agent: str
                - issues: List[Dict]
                - summary: Dict
                - error: Optional[str]
        """
        pass
