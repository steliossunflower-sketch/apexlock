"""Receipt registry: push and lookup."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List

from apexlock.registry.schema import ReceiptMetadata
from apexlock.registry.storage import get_storage
from apexlock.api.config import APISettings

router = APIRouter()
settings = APISettings()


class PushReceiptRequest(BaseModel):
    receipt_id: str
    created_at: str
    claim_count: Optional[int] = None
    confidence: Optional[float] = None
    abstained: bool = False
    content_hash: str
    signature: str
    instance_id: Optional[str] = None
    callback_url: Optional[str] = None


@router.post("")
def push_receipt(req: PushReceiptRequest):
    """Push receipt metadata to registry (opt-in). No content stored."""
    if not settings.registry_push_enabled:
        raise HTTPException(400, "Registry push disabled. Set APEXLOCK_REGISTRY_PUSH=true")
    meta = ReceiptMetadata(
        receipt_id=req.receipt_id,
        created_at=req.created_at,
        instance_id=req.instance_id or settings.instance_id,
        claim_count=req.claim_count,
        confidence=req.confidence,
        abstained=req.abstained,
        content_hash=req.content_hash,
        signature=req.signature,
        callback_url=req.callback_url or (settings.callback_url or None),
    )
    get_storage().store(meta)
    return {"status": "stored", "receipt_id": req.receipt_id}


@router.get("/{receipt_id}")
def get_receipt(receipt_id: str):
    """Lookup receipt metadata by ID."""
    meta = get_storage().get(receipt_id)
    if not meta:
        raise HTTPException(404, "Receipt not found")
    return {
        "receipt_id": meta.receipt_id,
        "created_at": meta.created_at,
        "instance_id": meta.instance_id,
        "claim_count": meta.claim_count,
        "confidence": meta.confidence,
        "abstained": meta.abstained,
        "content_hash": meta.content_hash,
    }
