"""
Delegated revalidation logic.
Registry forwards to originating instance; fallback if unreachable.
"""

from typing import Optional
from datetime import datetime, timezone

from apexlock.registry.schema import ReceiptMetadata, RevalidateResponse
from apexlock.registry.storage import get_storage
import httpx


async def revalidate_receipt(receipt_id: str) -> RevalidateResponse:
    """
    Revalidate a receipt. If callback_url is stored, delegate to instance.
    Otherwise return revalidation_unavailable.
    """
    storage = get_storage()
    meta = storage.get(receipt_id)
    if not meta:
        return RevalidateResponse(
            receipt_id=receipt_id,
            status="not_found",
            revalidated_at=datetime.now(timezone.utc).isoformat(),
        )

    if meta.callback_url:
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                r = await client.post(
                    f"{meta.callback_url.rstrip('/')}/revalidate-callback",
                    json={"receipt_id": receipt_id},
                )
                if r.status_code == 200:
                    data = r.json()
                    return RevalidateResponse(
                        receipt_id=receipt_id,
                        status=data.get("status", "valid"),
                        revalidated_at=datetime.now(timezone.utc).isoformat(),
                    )
        except Exception:
            pass

    return RevalidateResponse(
        receipt_id=receipt_id,
        status="revalidation_unavailable",
        revalidated_at=datetime.now(timezone.utc).isoformat(),
    )
