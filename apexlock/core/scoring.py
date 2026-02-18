"""
Claim scoring: s = w1·support - w2·contradiction + w3·consensus + w4·plugin
"""

from typing import List
from dataclasses import dataclass

from apexlock.core.verification import VerificationResult


@dataclass
class ScoredClaim:
    """A claim with computed score and components."""
    claim: str
    score: float
    support: float
    contradiction: float
    consensus: float
    plugin_score: float
    verification: VerificationResult


def score_claims(
    verification_results: List[VerificationResult],
    weights: List[float] | None = None,
    plugin_scores: List[float] | None = None,
) -> List[ScoredClaim]:
    """
    Score each claim: s = w1·support - w2·contradiction + w3·consensus + w4·plugin.

    Args:
        verification_results: NLI results per claim
        weights: [w1, w2, w3, w4] default [0.4, 0.3, 0.2, 0.1]
        plugin_scores: Optional plugin scores per claim (0-1), default 0

    Returns:
        List of ScoredClaim
    """
    w = weights or [0.4, 0.3, 0.2, 0.1]
    plugin_scores = plugin_scores or [0.0] * len(verification_results)

    scored: List[ScoredClaim] = []

    for i, vr in enumerate(verification_results):
        # Support = max p_entail across passages
        support = max(vr.p_entail) if vr.p_entail else 0.0
        # Contradiction = max p_contra
        contradiction = max(vr.p_contra) if vr.p_contra else 0.0
        # Consensus = agreement: high if entailment is consistent across passages
        if len(vr.p_entail) > 1:
            consensus = sum(vr.p_entail) / len(vr.p_entail)
        else:
            consensus = support

        plugin = plugin_scores[i] if i < len(plugin_scores) else 0.0

        score = (
            w[0] * support
            - w[1] * contradiction
            + w[2] * consensus
            + w[3] * plugin
        )
        score = max(0.0, min(1.0, score))

        scored.append(ScoredClaim(
            claim=vr.claim,
            score=score,
            support=support,
            contradiction=contradiction,
            consensus=consensus,
            plugin_score=plugin,
            verification=vr,
        ))

    return scored
