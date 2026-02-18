"""
NLI verification: entailment and contradiction scores per passage.
"""

from typing import List
from dataclasses import dataclass

from apexlock.core.retrieval import Passage


@dataclass
class VerificationResult:
    """NLI verification result for a claim."""
    claim: str
    passages: List[Passage]
    p_entail: List[float]
    p_contra: List[float]
    p_neutral: List[float]


def verify_claims(
    evidence: dict[str, List[Passage]],
    nli_model: str = "microsoft/deberta-v3-base-mnli",
) -> List[VerificationResult]:
    """
    Run NLI on each claim-passage pair. Returns entailment, contradiction, neutral probs.
    Premise = passage (evidence), Hypothesis = claim.

    Args:
        evidence: Dict mapping claim -> passages
        nli_model: HuggingFace NLI model

    Returns:
        List of VerificationResult per claim
    """
    from transformers import AutoTokenizer, AutoModelForSequenceClassification
    import torch

    tokenizer = AutoTokenizer.from_pretrained(nli_model)
    model = AutoModelForSequenceClassification.from_pretrained(nli_model)
    model.eval()

    # MNLI label order: entailment, neutral, contradiction (model-dependent)
    label_map = {"entailment": 0, "neutral": 1, "contradiction": 2}
    if hasattr(model.config, "id2label"):
        id2label = model.config.id2label
    else:
        id2label = {0: "entailment", 1: "neutral", 2: "contradiction"}

    results: List[VerificationResult] = []

    for claim, passages in evidence.items():
        p_entail: List[float] = []
        p_contra: List[float] = []
        p_neutral: List[float] = []

        for passage in passages:
            # NLI: premise=passage (evidence), hypothesis=claim
            inputs = tokenizer(
                passage.text,
                claim,
                return_tensors="pt",
                truncation=True,
                max_length=512,
            )
            with torch.no_grad():
                logits = model(**inputs).logits
                probs = torch.softmax(logits, dim=-1)[0].tolist()

            e, c, n = 0.0, 0.0, 0.0
            for idx, prob in enumerate(probs):
                label = id2label.get(idx, "").lower()
                if "entail" in label:
                    e = prob
                elif "contradict" in label or "contra" in label:
                    c = prob
                else:
                    n = prob

            p_entail.append(e)
            p_contra.append(c)
            p_neutral.append(n)

        results.append(VerificationResult(
            claim=claim,
            passages=passages,
            p_entail=p_entail,
            p_contra=p_contra,
            p_neutral=p_neutral,
        ))

    return results
