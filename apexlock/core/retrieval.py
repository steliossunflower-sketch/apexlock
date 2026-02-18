"""
Hybrid retrieval: BM25 + embeddings + cross-encoder reranking.
"""

from typing import List, Tuple
from dataclasses import dataclass
import hashlib
import json


def _cache_key(claims: List[str], sources: List[str], top_k: int) -> str:
    return hashlib.sha256(json.dumps([claims, sources, top_k], sort_keys=True).encode()).hexdigest()


@dataclass
class Passage:
    """A retrieved passage with metadata."""
    text: str
    source: str
    score: float


_retrieval_cache: dict = {}


def retrieve_evidence(
    claims: List[str],
    sources: List[str],
    top_k: int = 5,
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2",
    cross_encoder_model: str = "cross-encoder/ms-marco-MiniLM-L-6-v2",
    bm25_weight: float = 0.5,
    embedding_weight: float = 0.5,
    use_cache: bool = True,
) -> dict[str, List[Passage]]:
    """
    Retrieve top-k passages per claim using hybrid BM25 + dense + cross-encoder.

    Args:
        claims: List of claims to find evidence for
        sources: List of source text passages
        top_k: Number of passages per claim
        embedding_model: Sentence transformer model
        cross_encoder_model: Cross-encoder for reranking
        bm25_weight: Weight for BM25 score
        embedding_weight: Weight for embedding similarity

    Returns:
        Dict mapping claim -> list of Passage
    """
    if use_cache:
        key = _cache_key(claims, sources, top_k)
        if key in _retrieval_cache:
            return _retrieval_cache[key]

    from rank_bm25 import BM25Okapi
    from sentence_transformers import SentenceTransformer, CrossEncoder
    import numpy as np

    if not sources:
        return {c: [] for c in claims}

    # Tokenize for BM25
    tokenized_sources = [s.lower().split() for s in sources]
    bm25 = BM25Okapi(tokenized_sources)

    # Embeddings
    embedder = SentenceTransformer(embedding_model)
    source_embeddings = embedder.encode(sources)
    cross_encoder = CrossEncoder(cross_encoder_model)

    result: dict[str, List[Passage]] = {}

    for claim in claims:
        # BM25 scores
        claim_tokens = claim.lower().split()
        bm25_scores = bm25.get_scores(claim_tokens)
        bm25_norm = (bm25_scores - bm25_scores.min()) / (bm25_scores.max() - bm25_scores.min() + 1e-9)

        # Dense similarity
        claim_emb = embedder.encode([claim])[0]
        sims = np.dot(source_embeddings, claim_emb) / (
            np.linalg.norm(source_embeddings, axis=1) * np.linalg.norm(claim_emb) + 1e-9
        )
        sim_norm = (sims - sims.min()) / (sims.max() - sims.min() + 1e-9)

        # Hybrid score
        hybrid = bm25_weight * bm25_norm + embedding_weight * sim_norm

        # Get top 2*k for reranking
        candidates = min(2 * top_k, len(sources))
        top_indices = np.argsort(hybrid)[-candidates:][::-1]

        # Cross-encoder rerank
        pairs = [(claim, sources[i]) for i in top_indices]
        ce_scores = cross_encoder.predict(pairs)

        # Final ranking
        ranked = sorted(
            zip(top_indices, ce_scores),
            key=lambda x: x[1],
            reverse=True,
        )[:top_k]

        result[claim] = [
            Passage(
                text=sources[idx],
                source=f"source_{idx}",
                score=float(score),
            )
            for idx, score in ranked
        ]

    if use_cache:
        _retrieval_cache[key] = result
        if len(_retrieval_cache) > 1000:
            _retrieval_cache.clear()

    return result
