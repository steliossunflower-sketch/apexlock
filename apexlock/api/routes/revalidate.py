"""POST /revalidate: revalidate a receipt."""

from fastapi import APIRouter
from pydantic import BaseModel

from apexlock.registry.revalidate import revalidate_receipt

router = APIRouter()


class RevalidateRequest(BaseModel):
    receipt_id: str


@router.post("")
async def revalidate(req: RevalidateRequest):
    """Revalidate a receipt. Delegates to originating instance if callback_url set."""
    result = await revalidate_receipt(req.receipt_id)
    return result.model_dump()
