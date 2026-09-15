# src/explain.py
# Generates a plain-language written explanation of a prediction, combining
# the model's confidence pattern with general clinical background —
# meant to be read by a doctor in a few seconds between patients.
#
# Important: this describes WHAT THE MODEL COMPUTED (confidence numbers,
# how close competing guesses were) plus general factual background about
# the predicted condition. It does NOT claim the model detected specific
# visual features (borders, asymmetry, etc) — Grad-CAM shows WHERE the
# model looked, not WHAT clinical feature it recognized there. Overstating
# that would be misleading, so the wording stays honest about what's known.

from config import CLASS_FULL_NAMES

# General factual background per class — NOT claimed as "why the model
# predicted this," just useful context for the reader.
CLASS_CLINICAL_NOTES = {
    'mel': (
        "Melanoma is the most dangerous common skin cancer and can spread "
        "if not caught early. Clinically, it is often assessed using the "
        "ABCDE rule: Asymmetry, Border irregularity, Color variation, "
        "Diameter over 6mm, and Evolving appearance over time."
    ),
    'bcc': (
        "Basal Cell Carcinoma is the most common form of skin cancer. It "
        "grows slowly and rarely spreads to other parts of the body, but "
        "still requires treatment to prevent local tissue damage."
    ),
    'akiec': (
        "Actinic Keratosis is a precancerous lesion caused by long-term "
        "sun exposure. It can potentially progress into squamous cell "
        "carcinoma if left untreated, which is why moderate-risk "
        "monitoring is recommended."
    ),
    'nv': (
        "Melanocytic Nevi are common moles. The large majority are benign, "
        "but any mole that is changing in size, shape, or color should "
        "still be monitored."
    ),
    'bkl': (
        "Benign Keratosis lesions are non-cancerous skin growths, often "
        "related to aging or sun exposure. They are generally harmless "
        "but can sometimes resemble more serious lesions visually."
    ),
    'df': (
        "Dermatofibroma is a common, harmless, firm nodule in the skin, "
        "often triggered by minor skin injury such as an insect bite."
    ),
    'vasc': (
        "Vascular lesions involve blood vessels close to the skin surface "
        "and are typically benign, such as angiomas or blood blisters."
    ),
}


def generate_clinical_explanation(pred_class: str, confidence: float, class_probs: dict, severity_tier: str) -> str:
    """
    Builds a short, plain-language paragraph explaining a prediction —
    intended to be read quickly by a clinician alongside the heatmap and
    confidence chart, not as a replacement for either.

    Args:
        pred_class: top-1 predicted class code (e.g. "mel")
        confidence: top-1 confidence (0-1)
        class_probs: dict {class_code: probability} for all 7 classes
        severity_tier: "HIGH RISK" / "MODERATE RISK" / "LOW RISK"

    Returns:
        A short explanation paragraph (str).
    """
    full_name = CLASS_FULL_NAMES.get(pred_class, pred_class.upper())
    confidence_pct = confidence * 100

    # Find the runner-up (second highest probability, excluding the top pick)
    sorted_probs = sorted(class_probs.items(), key=lambda x: x[1], reverse=True)
    runner_up_code, runner_up_prob = sorted_probs[1] if len(sorted_probs) > 1 else (None, 0.0)
    runner_up_name = CLASS_FULL_NAMES.get(runner_up_code, runner_up_code)
    margin = confidence - runner_up_prob  # how much more likely top pick was vs runner-up

    # ── Confidence framing ─────────────────────────────────
    if confidence_pct >= 70:
        confidence_desc = f"The model is fairly confident in this prediction ({confidence_pct:.1f}%)."
    elif confidence_pct >= 45:
        confidence_desc = (
            f"The model's confidence is moderate ({confidence_pct:.1f}%), "
            f"meaning the image shares visual patterns with {full_name} but "
            f"is not a clear-cut case."
        )
    else:
        confidence_desc = (
            f"The model's confidence is low ({confidence_pct:.1f}%), meaning "
            f"it did not find strong, unambiguous evidence for any single "
            f"category in this image."
        )

    # ── Margin framing — how close was the runner-up? ──────
    if margin < 0.15 and runner_up_code is not None:
        margin_desc = (
            f"Notably, {runner_up_name} was a close second at "
            f"{runner_up_prob*100:.1f}%, so this case may sit at the "
            f"boundary between the two conditions."
        )
    else:
        margin_desc = (
            f"The next closest guess, {runner_up_name}, was well behind at "
            f"{runner_up_prob*100:.1f}%, indicating a relatively distinct pattern."
        )

    # ── Severity framing ────────────────────────────────────
    severity_desc = {
        "HIGH RISK": (
            "Given the confidence level and/or melanoma probability observed, "
            "this case has been flagged for specialist review rather than "
            "relying on the automated prediction alone."
        ),
        "MODERATE RISK": (
            "This category typically warrants a routine dermatologist "
            "consultation rather than urgent referral."
        ),
        "LOW RISK": (
            "This category is typically low-risk and, combined with the "
            "confidence level observed, suggests routine monitoring is "
            "likely sufficient."
        ),
    }.get(severity_tier, "")

    clinical_note = CLASS_CLINICAL_NOTES.get(pred_class, "")

    paragraph = (
        f"{confidence_desc} {margin_desc} {severity_desc}\n\n"
        f"About {full_name}: {clinical_note}\n\n"
        f"Refer to the heatmap above to see which region of the image the "
        f"model focused on when making this prediction."
    )

    return paragraph