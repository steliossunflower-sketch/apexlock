"""
Model-agnostic adapters for LLM, embeddings, and NLI.
"""

from apexlock.adapters.llm import LLMAdapter, OpenAIAdapter, AnthropicAdapter, OllamaAdapter

__all__ = [
    "LLMAdapter",
    "OpenAIAdapter",
    "AnthropicAdapter",
    "OllamaAdapter",
]
