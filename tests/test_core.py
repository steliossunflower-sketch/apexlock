"""Unit tests for core pipeline components."""

import pytest
from apexlock.core.scoring import score_claims, ScoredClaim
from apexlock.core.verification import VerificationResult
from apexlock.core.retrieval import Passage
from apexlock.core.pruning import prune_claims, _sigmoid
from apexlock.core.receipt import create_receipt
from apexlock.core.pruning import PruneResult


def test_sigmoid():
    assert _sigmoid(0) == 0.5
    assert _sigmoid(1) > 0.5
    assert _sigmoid(-1) < 0.5


def test_scoring():
    vr = VerificationResult(
        claim="Test claim",
        passages=[Passage("p1", "s1", 0.9)],
        p_entail=[0.8],
        p_contra=[0.1],
        p_neutral=[0.1],
    )
    scored = score_claims([vr])
    assert len(scored) == 1
    assert scored[0].support == 0.8
    assert scored[0].contradiction == 0.1
    assert 0 <= scored[0].score <= 1


def test_prune_empty():
    result = prune_claims([])
    assert result.abstained
    assert result.claim is None


def test_prune_single():
    vr = VerificationResult(
        claim="Only claim",
        passages=[],
        p_entail=[0.9],
        p_contra=[0.05],
        p_neutral=[0.05],
    )
    sc = ScoredClaim(
        claim="Only claim",
        score=0.85,
        support=0.9,
        contradiction=0.05,
        consensus=0.9,
        plugin_score=0.0,
        verification=vr,
    )
    result = prune_claims([sc], threshold=0.5)
    assert not result.abstained
    assert result.claim == "Only claim"


def test_receipt():
    pr = PruneResult(
        claim="Verified claim",
        score=0.85,
        confidence=0.9,
        margin=0.2,
        abstained=False,
        iterations=2,
        citations=[{"passage": "Evidence text", "source": "doc1"}],
    )
    r = create_receipt("What is X?", pr)
    assert "receipt_id" in r
    assert r["claim"] == "Verified claim"
    assert r["confidence"] == 0.9
    assert r["content_hash"].startswith("sha256:")
    assert "signature" in r
