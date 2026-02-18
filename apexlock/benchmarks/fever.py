"""
FEVER benchmark integration.
Evaluates claim verification accuracy.
"""

from typing import List, Dict, Any
from dataclasses import dataclass


@dataclass
class FEVERClaim:
    """FEVER-style claim with label."""
    id: str
    claim: str
    label: str  # SUPPORTS, REFUTES, NOT ENOUGH INFO
    evidence: List[List[str]]  # List of (page, line) or passage refs


def load_fever_dataset(path: str) -> List[FEVERClaim]:
    """
    Load FEVER dataset from JSONL.
    Format: {"id": ..., "claim": ..., "label": ..., "evidence": [...]}
    """
    import json
    claims = []
    with open(path) as f:
        for line in f:
            if not line.strip():
                continue
            d = json.loads(line)
            claims.append(FEVERClaim(
                id=str(d.get("id", len(claims))),
                claim=d["claim"],
                label=d.get("label", "NOT ENOUGH INFO"),
                evidence=d.get("evidence", []),
            ))
    return claims


def evaluate_on_fever(
    pipeline_fn,
    claims: List[FEVERClaim],
    sources_provider,  # callable: claim -> List[str]
) -> Dict[str, float]:
    """
    Run pipeline on FEVER claims and compute accuracy.

    Args:
        pipeline_fn: (question, sources) -> result dict with abstained, claim
        claims: FEVER claims
        sources_provider: (claim) -> list of source passages

    Returns:
        Dict with accuracy, precision, recall, abstention_rate
    """
    correct = 0
    total = len(claims)
    abstained = 0
    tp, fp, fn = 0, 0, 0

    for fc in claims:
        sources = sources_provider(fc.claim)
        result = pipeline_fn(fc.claim, sources)
        pred_abstained = result.get("abstained", True)
        pred_claim = result.get("receipt", {}).get("claim")

        if pred_abstained:
            abstained += 1
            pred_label = "NOT ENOUGH INFO"
        else:
            # Map claim to label: we'd need NLI to map supported/refuted
            # For simplicity: if we have a claim, treat as SUPPORTS
            pred_label = "SUPPORTS"

        if pred_label == fc.label:
            correct += 1

        if fc.label == "SUPPORTS":
            if pred_label == "SUPPORTS":
                tp += 1
            else:
                fn += 1
        elif pred_label == "SUPPORTS":
            fp += 1

    precision = tp / (tp + fp) if (tp + fp) > 0 else 0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0

    return {
        "accuracy": correct / total if total > 0 else 0,
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "abstention_rate": abstained / total if total > 0 else 0,
        "total": total,
    }
