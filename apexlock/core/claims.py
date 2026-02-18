"""
Claim generation from question and sources.
"""

from typing import List

from apexlock.adapters.llm import LLMAdapter


def generate_claims(
    question: str,
    sources: List[str],
    adapter: LLMAdapter,
    num_claims: int = 5,
) -> List[str]:
    """
    Generate K atomic, checkable claims using the LLM adapter.

    Args:
        question: User question
        sources: List of source text passages
        adapter: LLM adapter (OpenAI, Anthropic, Ollama)
        num_claims: Number of claims to generate

    Returns:
        List of atomic claims
    """
    return adapter.generate_claims(question, sources, num_claims=num_claims)
