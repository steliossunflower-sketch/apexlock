"""
φ-triangular pruning: H_n = H_0 × φ^(-n(n+1)/2)
Implements PhiRAG-style pruning with triangular schedule.
"""

from typing import List, Optional
from dataclasses import dataclass
import math

from apexlock.core.scoring import ScoredClaim


@dataclass
class PruneResult:
    """Result of pruning: winner or abstention."""
    claim: Optional[str]
    score: float
    confidence: float
    margin: float
    abstained: bool
    iterations: int
    citations: List[dict]


def _sigmoid(x: float, k: float = 10.0) -> float:
    """Confidence = sigmoid(k * (support - contradiction))."""
    try:
        return 1.0 / (1.0 + math.exp(-k * x))
    except (OverflowError, ValueError):
        return 1.0 if x > 0 else 0.0


def prune_claims(
    scored_claims: List[ScoredClaim],
    threshold: float = 0.6,
    max_iterations: int = 10,
    triangular: bool = True,
    phi: float = 1.61803398875,
    confidence_k: float = 10.0,
    weights: List[float] | None = None,
) -> PruneResult:
    """
    Prune using φ-triangular schedule until one claim remains.
    Abstain if confidence < threshold or support weak.

    Args:
        scored_claims: Scored claims from scoring stage
        threshold: Confidence threshold for abstention
        max_iterations: Max pruning rounds
        triangular: Use H_n = H_0 × φ^(-n(n+1)/2)
        phi: Golden ratio
        confidence_k: Sigmoid sensitivity
        weights: For scoring [support, -contra, consensus, plugin]

    Returns:
        PruneResult with winner or abstention
    """
    if not scored_claims:
        return PruneResult(
            claim=None,
            score=0.0,
            confidence=0.0,
            margin=0.0,
            abstained=True,
            iterations=0,
            citations=[],
        )

    PhiRAG = _make_phirag()

    w = weights or [0.4, 0.3, 0.2, 0.1]

    def extract_features(claim_data: ScoredClaim) -> dict:
        return {
            "f1": claim_data.support,
            "f2": 1.0 - claim_data.contradiction,  # -contra as positive
            "f3": claim_data.consensus,
            "f4": claim_data.plugin_score,
        }

    # Pre-set features for each candidate
    rag = PhiRAG(
        feature_extractor=None,
        weights=w,
        triangular=triangular,
        verbose=False,
    )
    for i, sc in enumerate(scored_claims):
        rag.set_features(i, extract_features(sc))

    # Create candidate indices
    candidates = list(range(len(scored_claims)))

    def extract(cand_id: int) -> dict:
        return rag._features_cache.get(cand_id, extract_features(scored_claims[cand_id]))

    rag.feature_extractor = lambda c: extract(c)
    rag._features_cache = {i: extract_features(scored_claims[i]) for i in candidates}

    result = rag.select(
        candidates=candidates,
        threshold=threshold,
        max_iterations=max_iterations,
    )

    if result is None:
        return PruneResult(
            claim=None,
            score=0.0,
            confidence=0.0,
            margin=0.0,
            abstained=True,
            iterations=0,
            citations=[],
        )

    idx = result["candidate"]
    sc = scored_claims[idx]
    margin = sc.support - sc.contradiction
    confidence = _sigmoid(margin, confidence_k)

    # Build citations from winning claim's passages
    citations = [
        {"passage": p.text, "source": p.source}
        for p in sc.verification.passages
    ]

    return PruneResult(
        claim=sc.claim,
        score=sc.score,
        confidence=confidence,
        margin=margin,
        abstained=False,
        iterations=result.get("iterations", 0),
        citations=citations,
    )


def _make_phirag():
    """Inline minimal PhiRAG for pruning when steliossun-frag not available."""
    import math

    class PhiRAG:
        PHI = 1.61803398875
        KEEP_RATIO = 1.0 / PHI

        def __init__(self, feature_extractor, weights, triangular=True, verbose=False):
            self.feature_extractor = feature_extractor
            self.weights = weights or [0.4, 0.3, 0.2, 0.1]
            self.use_triangular = triangular
            self.verbose = verbose
            self._features_cache = {}
            self.alpha, self.beta = 15.0, -3.0

        def set_features(self, cid, features):
            self._features_cache[cid] = features

        def compute_score(self, candidate, features=None):
            f = features or self._features_cache.get(candidate, self.feature_extractor(candidate))
            vals = [f.get(f"f{i+1}", 0.5) for i in range(4)]
            return max(0, min(1, sum(w * v for w, v in zip(self.weights, vals))))

        def calibrate_confidence(self, score, best, second_best):
            margin = best - second_best if second_best is not None else score
            if margin < 0.001:
                margin = best * 0.5
            return 1 / (1 + math.exp(-(self.alpha * margin + self.beta)))

        def select(self, candidates, threshold=0.6, max_iterations=10, return_top_k=None):
            if not candidates:
                return None
            scored = []
            for c in candidates:
                feats = self._features_cache.get(c, self.feature_extractor(c))
                s = self.compute_score(c, feats)
                scored.append({"candidate": c, "score": s, "features": feats})
            n, initial = 0, len(scored)
            while len(scored) > 1 and n < max_iterations:
                scored.sort(key=lambda x: x["score"], reverse=True)
                if self.use_triangular:
                    decay = (n * (n + 1)) / 2
                    k = max(1, int(initial * (self.KEEP_RATIO ** decay)))
                else:
                    k = max(1, int(len(scored) * self.KEEP_RATIO))
                scored = scored[:k]
                n += 1
            scored.sort(key=lambda x: x["score"], reverse=True)
            if not scored:
                return None
            winner = scored[0]
            second = scored[1]["score"] if len(scored) > 1 else 0.5
            conf = self.calibrate_confidence(winner["score"], winner["score"], second)
            if conf < threshold:
                return None
            return {"candidate": winner["candidate"], "score": winner["score"], "confidence": conf, "iterations": n, "features": winner["features"]}

    return PhiRAG
