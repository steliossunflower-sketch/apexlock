"""
Receipt storage: in-memory for MVP. Replace with DB for production.
"""

from typing import Optional
from datetime import datetime, timezone

from apexlock.registry.schema import ReceiptMetadata


class ReceiptStorage:
    """In-memory receipt storage."""

    def __init__(self):
        self._store: dict[str, ReceiptMetadata] = {}
        self._challenges: list = []

    def store(self, metadata: ReceiptMetadata) -> None:
        """Store receipt metadata."""
        self._store[metadata.receipt_id] = metadata

    def get(self, receipt_id: str) -> Optional[ReceiptMetadata]:
        """Retrieve receipt metadata."""
        return self._store.get(receipt_id)

    def log_challenge(self, receipt_id: str, reason: str, evidence: Optional[str]) -> str:
        """Log a challenge and return challenge_id."""
        challenge_id = f"ch_{len(self._challenges)}_{receipt_id[:8]}"
        self._challenges.append({
            "challenge_id": challenge_id,
            "receipt_id": receipt_id,
            "reason": reason,
            "evidence": evidence,
            "created_at": datetime.now(timezone.utc).isoformat(),
        })
        return challenge_id


# Global instance for API use
_storage = ReceiptStorage()


def get_storage() -> ReceiptStorage:
    return _storage
