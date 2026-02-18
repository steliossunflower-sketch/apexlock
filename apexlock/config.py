"""
Config loader: YAML + env overrides.
"""

import os
from pathlib import Path
from typing import Any

import yaml


def load_config(config_path: str | None = None) -> dict[str, Any]:
    """
    Load config from YAML. Override with APEXLOCK_* env vars.

    Args:
        config_path: Path to YAML file. Default: config/default.yaml

    Returns:
        Config dict
    """
    if config_path is None:
        base = Path(__file__).parent.parent
        # config/default.yaml relative to apexlock package root
        config_path = base / "config" / "default.yaml"
        if not config_path.exists():
            config_path = Path(__file__).parent.parent.parent / "config" / "default.yaml"

    config: dict = {}
    if Path(config_path).exists():
        with open(config_path) as f:
            config = yaml.safe_load(f) or {}

    # Env overrides: APEXLOCK_PIPELINE_NUM_CLAIMS -> pipeline.num_claims
    for key, val in os.environ.items():
        if key.startswith("APEXLOCK_"):
            parts = key[9:].lower().split("_")
            d = config
            for p in parts[:-1]:
                d = d.setdefault(p, {})
            # Type coercion
            if isinstance(val, str):
                if val.lower() in ("true", "yes", "1"):
                    val = True
                elif val.lower() in ("false", "no", "0"):
                    val = False
                elif val.isdigit():
                    val = int(val)
                elif val.replace(".", "").isdigit():
                    val = float(val)
            d[parts[-1]] = val

    return config


def config_to_pipeline_config(config: dict):
    """Convert config dict to PipelineConfig."""
    from apexlock.core.pipeline import PipelineConfig

    p = config.get("pipeline", {})
    s = config.get("scoring", {})
    r = config.get("pruning", {})
    ret = config.get("retrieval", {})
    ver = config.get("verification", {})

    plugins = []
    plugin_names = config.get("plugins", {}).get("enabled", [])
    if plugin_names:
        try:
            from apexlock.plugins import PIIPlugin, DateRegexPlugin
            pmap = {"pii": PIIPlugin(), "date_regex": DateRegexPlugin()}
            for name in plugin_names:
                if name in pmap:
                    plugins.append(pmap[name])
        except ImportError:
            pass

    return PipelineConfig(
        num_claims=p.get("num_claims", 5),
        top_k_passages=p.get("top_k_passages", 5),
        abstention_threshold=p.get("abstention_threshold", 0.6),
        confidence_k=p.get("confidence_k", 10.0),
        scoring_weights=s.get("weights", [0.4, 0.3, 0.2, 0.1]),
        triangular=r.get("triangular", True),
        max_iterations=r.get("max_iterations", 10),
        nli_model=ver.get("nli_model", "microsoft/deberta-v3-base-mnli"),
        embedding_model=ret.get("embedding_model", "sentence-transformers/all-MiniLM-L6-v2"),
        cross_encoder_model=ret.get("cross_encoder_model", "cross-encoder/ms-marco-MiniLM-L-6-v2"),
        plugins=plugins if plugins else None,
    )
