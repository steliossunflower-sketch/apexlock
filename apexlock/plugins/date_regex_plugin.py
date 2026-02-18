"""
Date/Regex plugin: validate date formats and regex patterns in claims.
"""

import re
from typing import List

from apexlock.plugins.base import Plugin


class DateRegexPlugin(Plugin):
    """Validate date formats and regex patterns. Score 1 if valid or N/A."""

    DATE_PATTERNS = [
        r"\d{4}-\d{2}-\d{2}",  # ISO
        r"\d{1,2}/\d{1,2}/\d{2,4}",
        r"\d{1,2}-\d{1,2}-\d{2,4}",
        r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{1,2},?\s+\d{4}",
        r"\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{4}",
    ]

    def check(self, claim: str, passages: List[str]) -> float:
        """
        Check if claim contains dates - if so, validate format.
        Check if claim contains regex - if so, validate it's not malformed.
        """
        # Extract potential dates
        for pat in self.DATE_PATTERNS:
            if re.search(pat, claim):
                # Basic validation: ISO should be parseable
                for m in re.finditer(r"\d{4}-\d{2}-\d{2}", claim):
                    s = m.group()
                    try:
                        y, mo, d = int(s[:4]), int(s[5:7]), int(s[8:10])
                        if 1 <= mo <= 12 and 1 <= d <= 31:
                            continue
                        return 0.0
                    except (ValueError, IndexError):
                        return 0.0

        # Check for regex-like patterns that might be malformed
        if "regex" in claim.lower() or "pattern" in claim.lower():
            # Look for /.../ style regex
            regex_candidates = re.findall(r"/([^/]+)/", claim)
            for r in regex_candidates:
                try:
                    re.compile(r)
                except re.error:
                    return 0.0

        return 1.0
