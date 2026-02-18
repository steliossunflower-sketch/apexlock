"""
LLM adapters for claim generation.
Model-agnostic interface.
"""

from abc import ABC, abstractmethod
from typing import List
import os


class LLMAdapter(ABC):
    """Abstract interface for LLM providers."""

    @abstractmethod
    def generate_claims(self, question: str, sources: List[str], num_claims: int = 5) -> List[str]:
        """Generate K atomic, checkable claims from question and sources."""
        pass


class OpenAIAdapter(LLMAdapter):
    """OpenAI API adapter."""

    def __init__(self, model: str = "gpt-4o-mini", api_key: str | None = None):
        self.model = model
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY required for OpenAIAdapter")

    def generate_claims(self, question: str, sources: List[str], num_claims: int = 5) -> List[str]:
        from openai import OpenAI
        client = OpenAI(api_key=self.api_key)
        sources_text = "\n\n".join(sources[:10])  # Limit context
        prompt = f"""Given the question and sources below, extract exactly {num_claims} short, checkable atomic claims.
Each claim should be one sentence, verifiable against the sources.
Output one claim per line, numbered 1-{num_claims}. No other text.

Question: {question}

Sources:
{sources_text}

Claims:"""
        response = client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
        )
        text = response.choices[0].message.content.strip()
        claims = []
        for line in text.split("\n"):
            line = line.strip()
            if not line:
                continue
            # Remove numbering (1. 2. etc)
            for i in range(1, num_claims + 1):
                if line.startswith(f"{i}.") or line.startswith(f"{i})"):
                    line = line.split(".", 1)[-1].strip() if "." in line else line.split(")", 1)[-1].strip()
                    break
            if line:
                claims.append(line)
        return claims[:num_claims]


class AnthropicAdapter(LLMAdapter):
    """Anthropic API adapter."""

    def __init__(self, model: str = "claude-3-haiku-20240307", api_key: str | None = None):
        self.model = model
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY required for AnthropicAdapter")

    def generate_claims(self, question: str, sources: List[str], num_claims: int = 5) -> List[str]:
        from anthropic import Anthropic
        client = Anthropic(api_key=self.api_key)
        sources_text = "\n\n".join(sources[:10])
        prompt = f"""Given the question and sources below, extract exactly {num_claims} short, checkable atomic claims.
Each claim should be one sentence, verifiable against the sources.
Output one claim per line, numbered 1-{num_claims}. No other text.

Question: {question}

Sources:
{sources_text}

Claims:"""
        response = client.messages.create(
            model=self.model,
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}],
        )
        text = response.content[0].text.strip()
        claims = []
        for line in text.split("\n"):
            line = line.strip()
            if not line:
                continue
            for i in range(1, num_claims + 1):
                if line.startswith(f"{i}.") or line.startswith(f"{i})"):
                    line = line.split(".", 1)[-1].strip() if "." in line else line.split(")", 1)[-1].strip()
                    break
            if line:
                claims.append(line)
        return claims[:num_claims]


class OllamaAdapter(LLMAdapter):
    """Ollama local adapter."""

    def __init__(self, model: str = "llama3.2", base_url: str = "http://localhost:11434"):
        self.model = model
        self.base_url = base_url

    def generate_claims(self, question: str, sources: List[str], num_claims: int = 5) -> List[str]:
        from openai import OpenAI
        client = OpenAI(base_url=f"{self.base_url}/v1", api_key="ollama")
        sources_text = "\n\n".join(sources[:10])
        prompt = f"""Given the question and sources below, extract exactly {num_claims} short, checkable atomic claims.
Each claim should be one sentence, verifiable against the sources.
Output one claim per line, numbered 1-{num_claims}. No other text.

Question: {question}

Sources:
{sources_text}

Claims:"""
        response = client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
        )
        text = response.choices[0].message.content.strip()
        claims = []
        for line in text.split("\n"):
            line = line.strip()
            if not line:
                continue
            for i in range(1, num_claims + 1):
                if line.startswith(f"{i}.") or line.startswith(f"{i})"):
                    line = line.split(".", 1)[-1].strip() if "." in line else line.split(")", 1)[-1].strip()
                    break
            if line:
                claims.append(line)
        return claims[:num_claims]
