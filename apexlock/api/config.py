"""API configuration."""

import os
from pydantic_settings import BaseSettings


class APISettings(BaseSettings):
    """API settings from env."""
    llm_provider: str = os.getenv("APEXLOCK_LLM_PROVIDER", "openai")
    llm_model: str = os.getenv("APEXLOCK_LLM_MODEL", "gpt-4o-mini")
    registry_push_enabled: bool = os.getenv("APEXLOCK_REGISTRY_PUSH", "false").lower() == "true"
    instance_id: str = os.getenv("APEXLOCK_INSTANCE_ID", "default")
    callback_url: str = os.getenv("APEXLOCK_CALLBACK_URL", "")
