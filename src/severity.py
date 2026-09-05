# src/severity.py
# Severity grading module — maps predictions to risk tiers

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import (
    HIGH_RISK_CLASSES,
    MODERATE_RISK_CLASSES,
    LOW_RISK_CLASSES,
    CONFIDENCE_THRESHOLD,
    MELANOMA_WATCH_THRESHOLD,
    CLASS_FULL_NAMES
)


def get_severity_grade(pred_class: str, confidence: float, class_probs: dict = None):
    """
    Maps a predicted class and confidence score to a severity tier.

    Rules:
    - Confidence below threshold → HIGH RISK regardless of class
      (uncertain model should always defer to specialist)
    - Melanoma → HIGH RISK
    - BCC, Actinic Keratosis → MODERATE RISK
    - Everything else with high confidence → LOW RISK
    - SAFETY NET: even when melanoma isn't the top-1 prediction, if the
      model's melanoma probability is still meaningfully high, flag
      HIGH RISK anyway. This catches "confidently wrong" cases where the
      model is confident about the WRONG class but still saw meaningful
      melanoma signal — something a top-1-only check would silently miss.

    Args:
        pred_class: the top-1 predicted class code (e.g. "nv")
        confidence: top-1 confidence (0-1)
        class_probs: optional dict {class_code: probability} for ALL classes,
            required to enable the melanoma safety net. If omitted, behaves
            exactly like the old top-1-only logic.

    Returns:
        tier (str): "HIGH RISK", "MODERATE RISK", or "LOW RISK"
        message (str): human readable recommendation
        color (str): color code for UI display
    """

    full_name = CLASS_FULL_NAMES.get(pred_class, pred_class.upper())
    confidence_pct = f"{confidence * 100:.1f}%"

    # Safety net — melanoma probability watch, independent of top-1 pick
    if class_probs is not None and pred_class != 'mel':
        mel_prob = class_probs.get('mel', 0.0)
        if mel_prob >= MELANOMA_WATCH_THRESHOLD:
            return (
                "HIGH RISK",
                f"Predicted {full_name} ({confidence_pct}), but melanoma probability "
                f"was also notable ({mel_prob*100:.1f}%) — specialist review recommended "
                f"to rule out melanoma.",
                "#e74c3c"  # red
            )

    # Safety rule — low confidence overrides everything
    if confidence < CONFIDENCE_THRESHOLD:
        return (
            "HIGH RISK",
            f"Model confidence is low ({confidence_pct}) — specialist review required regardless of predicted class.",
            "#e74c3c"  # red
        )

    # High risk diseases
    if pred_class in HIGH_RISK_CLASSES:
        if confidence >= 0.7:
            return (
                "HIGH RISK",
                f"{full_name} detected with {confidence_pct} confidence — urgent dermatologist referral recommended.",
                "#e74c3c"  # red
            )
        else:
            return (
                "HIGH RISK",
                f"Possible {full_name} ({confidence_pct} confidence) — specialist review needed immediately.",
                "#e74c3c"  # red
            )

    # Moderate risk diseases
    if pred_class in MODERATE_RISK_CLASSES:
        return (
            "MODERATE RISK",
            f"{full_name} detected with {confidence_pct} confidence — dermatologist consultation advised.",
            "#f39c12"  # orange
        )

    # Low risk diseases
    if pred_class in LOW_RISK_CLASSES:
        return (
            "LOW RISK",
            f"{full_name} detected with {confidence_pct} confidence — routine monitoring is sufficient.",
            "#2ecc71"  # green
        )

    # Fallback
    return (
        "UNKNOWN",
        "Unable to determine risk level — please consult a specialist.",
        "#95a5a6"  # grey
    )


def get_severity_summary(results: list) -> dict:
    """
    Given a list of severity results, returns a summary count.
    Useful for batch analysis or reporting.

    Args:
        results: list of tier strings e.g. ["HIGH RISK", "LOW RISK", ...]

    Returns:
        dict with counts per tier
    """
    from collections import Counter
    total = len(results)
    if total == 0:
        return {
            "total"        : 0,
            "high_risk"    : 0,
            "moderate_risk": 0,
            "low_risk"     : 0,
            "high_pct"     : 0.0,
            "moderate_pct" : 0.0,
            "low_pct"      : 0.0,
        }
    counts = Counter(results)

    return {
        "total"        : total,
        "high_risk"    : counts.get("HIGH RISK", 0),
        "moderate_risk": counts.get("MODERATE RISK", 0),
        "low_risk"     : counts.get("LOW RISK", 0),
        "high_pct"     : counts.get("HIGH RISK", 0) / total * 100,
        "moderate_pct" : counts.get("MODERATE RISK", 0) / total * 100,
        "low_pct"      : counts.get("LOW RISK", 0) / total * 100,
    }


if __name__ == "__main__":
    # Quick test
    print("Testing severity grading...\n")

    test_cases = [
        ("mel",   0.85),
        ("mel",   0.40),
        ("bcc",   0.75),
        ("akiec", 0.60),
        ("nv",    0.95),
        ("vasc",  0.80),
        ("df",    0.45),
    ]

    for cls, conf in test_cases:
        tier, message, color = get_severity_grade(cls, conf)
        print(f"{cls:6s} ({conf:.0%}) -> {tier}")
        print(f"         {message}\n")