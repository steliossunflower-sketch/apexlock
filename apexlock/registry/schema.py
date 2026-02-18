"""
Receipt registry schema.
Store: receipt_id, created_at, instance_id, metadata, content_hash, signature.
No question/answer/source text (privacy).
"""

from typing import Optional
from pydantic import BaseModel, Field
from datetime import datetime


class ReceiptMetadata(BaseModel):
    """Metadata stored in registry (no content)."""
    receipt_id: str
    created_at: str
    instance_id: Optional[str] = None
    claim_count: Optional[int] = None
    confidence: Optional[float] = None
    abstained: bool = False
    content_hash: str
    signature: str
    callback_url: Optional[str] = None  # For delegated revalidation


class RevalidateRequest(BaseModel):
    """Request to revalidate a receipt."""
    receipt_id: str


class RevalidateResponse(BaseModel):
    """Response from revalidation."""
    receipt_id: str
    status: str  # valid, invalidated, uncertain, revalidation_unavailable
    revalidated_at: str


class ChallengeRequest(BaseModel):
    """Request to challenge a receipt."""
    receipt_id: str
    reason: str
    evidence: Optional[str] = None


class ChallengeResponse(BaseModel):
    """Response from challenge."""
    receipt_id: str
    challenge_id: str
    status: str  # logged, revalidation_triggered
    message: str
