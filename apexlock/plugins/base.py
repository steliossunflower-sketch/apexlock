"""
Plugin interface for domain-specific verification.
"""

from abc import ABC, abstractmethod
from typing import List


class Plugin(ABC):
    """Base class for ApexLock domain plugins."""

    @abstractmethod
    def check(self, claim: str, passages: List[str]) -> float:
        """
        Check claim against passages. Return score in [0, 1].
        0 = fail, 1 = pass.
        """
        pass

    @property
    def name(self) -> str:
        return self.__class__.__name__
