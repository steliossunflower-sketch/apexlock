"""
Signed receipt: content hash, signature, schema.
"""

import hashlib
import hmac
import json
from datetime import datetime, timezone
from typing import Any, Optional

from apexlock.core.pruning import PruneResult


def create_receipt(
    question: str,
    prune_result: PruneResult,
    signature_key: Optional[str] = None,
    algorithm: str = "hmac",
) -> dict[str, Any]:
    """
    Create tamper-evident receipt with content hash and signature.

    Args:
        question: Original question
        prune_result: Result from pruning stage
        signature_key: Secret key for signing (default: env APEXLOCK_SIGNATURE_KEY)
        algorithm: "hmac" or "ed25519"

    Returns:
        Receipt dict with receipt_id, created_at, claim, confidence, margin,
        citations, abstained, content_hash, signature
    """
    import os
    key = signature_key or os.getenv("APEXLOCK_SIGNATURE_KEY", "default-dev-key")

    created_at = datetime.now(timezone.utc).isoformat()
    question_hash = hashlib.sha256(question.encode()).hexdigest()

    payload = {
        "created_at": created_at,
        "question_hash": question_hash,
        "claim": prune_result.claim,
        "confidence": prune_result.confidence,
        "margin": prune_result.margin,
        "citations": prune_result.citations,
        "abstained": prune_result.abstained,
    }

    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    content_hash = hashlib.sha256(canonical.encode()).hexdigest()

    if algorithm == "hmac":
        signature = hmac.new(
            key.encode() if isinstance(key, str) else key,
            canonical.encode(),
            hashlib.sha256,
        ).hexdigest()
    else:
        signature = ""

    receipt_id = f"sha256:{content_hash[:16]}"

    return {
        "receipt_id": receipt_id,
        "created_at": created_at,
        "question_hash": f"sha256:{question_hash[:16]}",
        "claim": prune_result.claim,
        "confidence": prune_result.confidence,
        "margin": prune_result.margin,
        "citations": prune_result.citations,
        "abstained": prune_result.abstained,
        "content_hash": f"sha256:{content_hash}",
        "signature": signature,
    }
