"""
PII plugin: detect PII in claim; score 0 if PII leaked.
"""

import re
from typing import List

from apexlock.plugins.base import Plugin


class PIIPlugin(Plugin):
    """Detect and flag PII in claims. Score 0 if PII detected."""

    # Simple patterns for common PII
    PATTERNS = [
        (r"\b\d{3}-\d{2}-\d{4}\b", "SSN"),
        (r"\b\d{16}\b", "Credit card"),
        (r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b", "Email"),
        (r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b", "Phone"),
        (r"\b(?:Visa|MasterCard|Amex|Discover)\s*\d{4}\b", "Card type"),
    ]

    def check(self, claim: str, passages: List[str]) -> float:
        """Return 0 if PII detected in claim, 1 otherwise."""
        for pattern, _ in self.PATTERNS:
            if re.search(pattern, claim):
                return 0.0
        return 1.0
