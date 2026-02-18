"""
Full ApexLock pipeline: Generate -> Retrieve -> Verify -> Score -> Prune -> Receipt
"""

from typing import List, Optional
from dataclasses import dataclass

from apexlock.adapters.llm import LLMAdapter
from apexlock.core.claims import generate_claims
from apexlock.core.retrieval import retrieve_evidence
from apexlock.core.verification import verify_claims
from apexlock.core.scoring import score_claims
from apexlock.core.pruning import prune_claims
from apexlock.core.receipt import create_receipt
from apexlock.plugins.base import Plugin


@dataclass
class PipelineConfig:
    """Pipeline configuration."""
    num_claims: int = 5
    top_k_passages: int = 5
    abstention_threshold: float = 0.6
    confidence_k: float = 10.0
    scoring_weights: List[float] = None
    triangular: bool = True
    max_iterations: int = 10
    nli_model: str = "microsoft/deberta-v3-base-mnli"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    cross_encoder_model: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"
    plugins: List[Plugin] = None

    def __post_init__(self):
        if self.scoring_weights is None:
            self.scoring_weights = [0.4, 0.3, 0.2, 0.1]
        if self.plugins is None:
            self.plugins = []


def run_pipeline(
    question: str,
    sources: List[str],
    adapter: LLMAdapter,
    config: Optional[PipelineConfig] = None,
    plugin_scores: Optional[List[float]] = None,
) -> dict:
    """
    Run full ApexLock pipeline.

    Args:
        question: User question
        sources: Source text passages
        adapter: LLM adapter for claim generation
        config: Pipeline config (optional)
        plugin_scores: Optional plugin scores per claim

    Returns:
        Dict with receipt, prune_result, and intermediate data
    """
    cfg = config or PipelineConfig()

    # 1. Generate claims
    claims = generate_claims(
        question,
        sources,
        adapter,
        num_claims=cfg.num_claims,
    )

    if not claims:
        return {
            "receipt": create_receipt(
                question,
                prune_claims([], threshold=cfg.abstention_threshold),
            ),
            "claims": [],
            "abstained": True,
        }

    # 2. Retrieve evidence
    evidence = retrieve_evidence(
        claims,
        sources,
        top_k=cfg.top_k_passages,
        embedding_model=cfg.embedding_model,
        cross_encoder_model=cfg.cross_encoder_model,
    )

    # 3. Verify (NLI)
    verification_results = verify_claims(evidence, nli_model=cfg.nli_model)

    # 3b. Run plugins
    if plugin_scores is None and cfg.plugins:
        plugin_scores = []
        for vr in verification_results:
            passage_texts = [p.text for p in vr.passages]
            scores = [p.check(vr.claim, passage_texts) for p in cfg.plugins]
            plugin_scores.append(sum(scores) / len(scores) if scores else 0.0)
    elif plugin_scores is None:
        plugin_scores = [0.0] * len(verification_results)

    # 4. Score
    scored = score_claims(
        verification_results,
        weights=cfg.scoring_weights,
        plugin_scores=plugin_scores,
    )

    # 5. Prune
    prune_result = prune_claims(
        scored,
        threshold=cfg.abstention_threshold,
        max_iterations=cfg.max_iterations,
        triangular=cfg.triangular,
        confidence_k=cfg.confidence_k,
        weights=cfg.scoring_weights,
    )

    # 6. Receipt
    receipt = create_receipt(question, prune_result)

    return {
        "receipt": receipt,
        "claims": claims,
        "scored_claims": [
            {
                "claim": s.claim,
                "score": s.score,
                "support": s.support,
                "contradiction": s.contradiction,
            }
            for s in scored
        ],
        "prune_result": {
            "claim": prune_result.claim,
            "confidence": prune_result.confidence,
            "abstained": prune_result.abstained,
        },
        "abstained": prune_result.abstained,
    }
