"""POST /verify: run full pipeline."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List

from apexlock.core.pipeline import run_pipeline, PipelineConfig
from apexlock.adapters.llm import OpenAIAdapter, AnthropicAdapter, OllamaAdapter
from apexlock.config import load_config, config_to_pipeline_config
from apexlock.api.config import APISettings

router = APIRouter()
settings = APISettings()


def _get_adapter():
    provider = settings.llm_provider.lower()
    model = settings.llm_model
    if provider == "openai":
        return OpenAIAdapter(model=model)
    if provider == "anthropic":
        return AnthropicAdapter(model=model)
    if provider == "ollama":
        return OllamaAdapter(model=model)
    return OpenAIAdapter(model=model)


class VerifyRequest(BaseModel):
    question: str
    sources: List[str]


class VerifyResponse(BaseModel):
    receipt: dict
    claims: List[str]
    scored_claims: List[dict]
    abstained: bool


@router.post("", response_model=VerifyResponse)
def verify(request: VerifyRequest):
    """Run ApexLock pipeline: generate claims, retrieve, verify, prune, receipt."""
    try:
        config = load_config()
        pipeline_config = config_to_pipeline_config(config)
        adapter = _get_adapter()
        result = run_pipeline(
            request.question,
            request.sources,
            adapter,
            config=pipeline_config,
        )
        return VerifyResponse(
            receipt=result["receipt"],
            claims=result.get("claims", []),
            scored_claims=result.get("scored_claims", []),
            abstained=result.get("abstained", True),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
