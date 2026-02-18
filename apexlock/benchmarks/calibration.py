"""
Confidence calibration: tune sigmoid(k, bias) on held-out set.
"""

from typing import List, Tuple
import math


def sigmoid(x: float, k: float = 10.0, bias: float = 0.0) -> float:
    """Calibrated sigmoid: 1 / (1 + exp(-(k*x + bias)))."""
    try:
        return 1.0 / (1.0 + math.exp(-(k * x + bias)))
    except (OverflowError, ValueError):
        return 1.0 if (k * x + bias) > 0 else 0.0


def platt_scaling(
    margins: List[float],
    labels: List[int],  # 1 = correct, 0 = incorrect
) -> Tuple[float, float]:
    """
    Fit k and bias for sigmoid(k*margin + bias) using Platt scaling.
    Minimizes log loss on (margin, label) pairs.

    Returns:
        (k, bias) tuple
    """
    from scipy.optimize import minimize

    def neg_log_loss(params):
        k, b = params[0], params[1]
        loss = 0.0
        for m, y in zip(margins, labels):
            p = sigmoid(m, k, b)
            p = max(1e-10, min(1 - 1e-10, p))
            loss -= y * math.log(p) + (1 - y) * math.log(1 - p)
        return loss

    result = minimize(neg_log_loss, [10.0, 0.0], method="L-BFGS-B")
    k, bias = result.x[0], result.x[1]
    return (k, bias)


def tune_abstention_threshold(
    confidences: List[float],
    labels: List[int],
    target_abstention: float = 0.1,
) -> float:
    """
    Find threshold tau such that abstention rate ~ target_abstention
    while maximizing accuracy on non-abstained.

    Returns:
        Optimal tau
    """
    pairs = sorted(zip(confidences, labels), key=lambda x: x[0], reverse=True)
    n = len(pairs)
    target_abs_count = int(n * target_abstention)
    best_tau = 0.5
    best_acc = 0.0

    for i in range(n - target_abs_count):
        tau = pairs[i][0] if i > 0 else 0.0
        # Abstain below tau
        correct = sum(1 for c, l in pairs[i:] if l == 1)
        total = n - i
        acc = correct / total if total > 0 else 0
        if acc > best_acc:
            best_acc = acc
            best_tau = tau

    return best_tau
