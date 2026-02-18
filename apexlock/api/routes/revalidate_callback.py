"""
POST /revalidate-callback: Called by registry for delegated revalidation.
Instance re-runs verification and returns status.
"""

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()


class RevalidateCallbackRequest(BaseModel):
    receipt_id: str


@router.post("")
async def revalidate_callback(req: RevalidateCallbackRequest):
    """
    Called by ApexLock registry when revalidating a receipt.
    Instance would look up receipt, re-run verification, return status.
    MVP: returns valid (stub).
    """
    # TODO: Look up receipt in local store, re-run verification
    return {"status": "valid", "receipt_id": req.receipt_id}
