"""POST /challenge: challenge a receipt."""

from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional

from apexlock.registry.storage import get_storage
from apexlock.registry.revalidate import revalidate_receipt

router = APIRouter()


class ChallengeRequest(BaseModel):
    receipt_id: str
    reason: str
    evidence: Optional[str] = None


@router.post("")
async def challenge(req: ChallengeRequest):
    """Log a challenge; optionally trigger revalidation."""
    storage = get_storage()
    meta = storage.get(req.receipt_id)
    if not meta:
        return {"status": "not_found", "message": "Receipt not found"}

    challenge_id = storage.log_challenge(req.receipt_id, req.reason, req.evidence)

    # Optionally trigger revalidation
    revalidate_result = await revalidate_receipt(req.receipt_id)
    status = "revalidation_triggered" if revalidate_result.status != "revalidation_unavailable" else "logged"

    return {
        "receipt_id": req.receipt_id,
        "challenge_id": challenge_id,
        "status": status,
        "message": "Challenge logged",
    }
