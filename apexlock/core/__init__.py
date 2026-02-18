"""
ApexLock core pipeline components.
"""

from apexlock.core.claims import generate_claims
from apexlock.core.retrieval import retrieve_evidence
from apexlock.core.verification import verify_claims
from apexlock.core.scoring import score_claims
from apexlock.core.pruning import prune_claims
from apexlock.core.receipt import create_receipt
from apexlock.core.pipeline import run_pipeline

__all__ = [
    "generate_claims",
    "retrieve_evidence",
    "verify_claims",
    "score_claims",
    "prune_claims",
    "create_receipt",
    "run_pipeline",
]
