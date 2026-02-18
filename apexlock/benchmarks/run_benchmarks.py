"""
Run ApexLock benchmarks and ablation studies.
"""

import json
import argparse
from pathlib import Path
from typing import Dict, Any, List


def run_ablation(
    pipeline_fn,
    test_cases: List[Dict],
    variants: Dict[str, Dict],
) -> Dict[str, Dict[str, float]]:
    """
    Run ablation: with/without pruning, different NLI, etc.

    Args:
        pipeline_fn: (question, sources, **overrides) -> result
        test_cases: [{"question": ..., "sources": [...], "expected": ...}]
        variants: {"baseline": {}, "no_pruning": {"triangular": False}, ...}

    Returns:
        Dict variant_name -> metrics
    """
    results = {}
    for name, overrides in variants.items():
        correct = 0
        abstained = 0
        for tc in test_cases:
            r = pipeline_fn(
                tc["question"],
                tc["sources"],
                **overrides,
            )
            if r.get("abstained"):
                abstained += 1
            elif r.get("receipt", {}).get("claim") == tc.get("expected"):
                correct += 1
        total = len(test_cases)
        results[name] = {
            "accuracy": correct / total if total > 0 else 0,
            "abstention_rate": abstained / total if total > 0 else 0,
        }
    return results


def failure_taxonomy(result: Dict) -> str:
    """
    Categorize failure: retrieval_miss, nli_error, plugin_gap, calibration.
    """
    if result.get("abstained"):
        pr = result.get("prune_result", {})
        conf = pr.get("confidence", 0)
        if conf < 0.3:
            return "calibration"
        return "nli_error"  # Low support/contra led to abstention
    return "ok"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--fever", type=str, help="Path to FEVER dataset JSONL")
    parser.add_argument("--output", type=str, help="Output JSON for results")
    parser.add_argument("--quick", action="store_true", help="Quick run (few samples)")
    args = parser.parse_args()

    results = {}

    if args.fever and Path(args.fever).exists():
        from apexlock.benchmarks.fever import load_fever_dataset, evaluate_on_fever
        from apexlock.core.pipeline import run_pipeline
        from apexlock.adapters.llm import OpenAIAdapter

        claims = load_fever_dataset(args.fever)
        if args.quick:
            claims = claims[:20]

        def sources_provider(claim):
            return [claim]  # Minimal: use claim as sole source for quick test

        def pipeline_fn(q, sources):
            adapter = OpenAIAdapter()
            return run_pipeline(q, sources, adapter)

        results["fever"] = evaluate_on_fever(
            lambda q, s: pipeline_fn(q, s),
            claims,
            sources_provider,
        )

    if args.output:
        with open(args.output, "w") as f:
            json.dump(results, f, indent=2)
        print(f"Results written to {args.output}")

    return results


if __name__ == "__main__":
    main()
