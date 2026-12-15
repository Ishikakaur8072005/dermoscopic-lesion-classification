# src/explain.py
# Plain-language explanation for one prediction.
#
# Rules this file follows:
# 1. Every number in the text comes from the same values the app shows
#    (same rounding as the Confidence tile: 2 decimals).
# 2. The "why is this risk level" sentence names the exact rule that fired,
#    using the same thresholds as src/severity.py (read from config.py).
# 3. It describes what the MODEL computed. It does not claim the model
#    recognised specific features (borders, asymmetry...). Grad-CAM shows
#    WHERE the model looked, not WHAT it recognised there.

from config import CLASS_FULL_NAMES, CONFIDENCE_THRESHOLD, MELANOMA_WATCH_THRESHOLD

# General background per class. Context for the reader, not the model's reasoning.
CLASS_CLINICAL_NOTES = {
    'mel': (
        "Melanoma is the most dangerous common skin cancer and can spread "
        "if not caught early. Clinicians often assess lesions with the ABCDE "
        "rule: Asymmetry, Border irregularity, Color variation, Diameter over "
        "6mm, and Evolving appearance over time."
    ),
    'bcc': (
        "Basal Cell Carcinoma is the most common form of skin cancer. It grows "
        "slowly and rarely spreads, but still needs treatment to prevent local "
        "tissue damage."
    ),
    'akiec': (
        "Actinic Keratosis is a precancerous lesion caused by long-term sun "
        "exposure. It can progress to squamous cell carcinoma if left "
        "untreated, which is why a dermatologist visit is advised."
    ),
    'nv': (
        "Melanocytic nevi are common moles. Most are benign, but a mole that "
        "changes in size, shape or color should still be checked."
    ),
    'bkl': (
        "Benign keratosis lesions are non-cancerous growths, often related to "
        "aging or sun exposure. They are generally harmless but can sometimes "
        "look like more serious lesions."
    ),
    'df': (
        "Dermatofibroma is a common, harmless, firm bump in the skin, often "
        "triggered by a minor injury such as an insect bite."
    ),
    'vasc': (
        "Vascular lesions involve blood vessels near the skin surface and are "
        "typically benign, such as angiomas."
    ),
}


def _pct(p: float) -> str:
    """Format a 0-1 probability exactly like the UI's Confidence tile."""
    return f"{p * 100:.2f}%"


def generate_clinical_explanation(pred_class: str, confidence: float,
                                  class_probs: dict, severity_tier: str) -> str:
    """
    Args:
        pred_class: top-1 class code, e.g. "mel"
        confidence: top-1 probability (0-1)
        class_probs: {class_code: probability} for all 7 classes
        severity_tier: "HIGH RISK" / "MODERATE RISK" / "LOW RISK"

    Returns:
        Markdown text: summary, how to read the confidence, why this risk
        level, and short background on the predicted condition.
    """
    name = CLASS_FULL_NAMES.get(pred_class, pred_class.upper())

    # Rank the OTHER classes by probability
    others = sorted(
        ((c, p) for c, p in class_probs.items() if c != pred_class),
        key=lambda kv: kv[1], reverse=True,
    )
    runner_code, runner_p = others[0]
    third_code, third_p = others[1]
    runner = CLASS_FULL_NAMES.get(runner_code, runner_code)
    third = CLASS_FULL_NAMES.get(third_code, third_code)
    margin = confidence - runner_p
    margin_pts = f"{margin * 100:.1f}"

    # 1. Summary: same numbers as the tiles and the bar chart
    summary = (
        f"**{name}** is the model's top prediction at **{_pct(confidence)}**. "
        f"The next most likely categories were {runner} ({_pct(runner_p)}) "
        f"and {third} ({_pct(third_p)})."
    )

    # 2. How to read the confidence (level and margin are judged together,
    #    so the two sentences can never disagree)
    if margin < 0.15:
        reading = (
            f"This is a close call. {name} and {runner} are only {margin_pts} "
            f"percentage points apart, so the model could not clearly separate them."
        )
    elif confidence < 0.45:
        reading = (
            f"{name} leads {runner} by {margin_pts} percentage points, but overall "
            f"confidence is low because the remaining probability is spread "
            f"across several categories."
        )
    elif confidence < 0.70:
        reading = (
            f"{name} leads {runner} by {margin_pts} percentage points. Confidence "
            f"is moderate, so this is a likely but not certain match."
        )
    else:
        reading = (
            f"{name} leads {runner} by {margin_pts} percentage points. The model "
            f"is fairly confident in this prediction."
        )

    # 3. Why this risk level: name the exact rule that fired, in the same
    #    order as src/severity.py
    mel_p = class_probs.get('mel', 0.0)
    watch_pct = f"{MELANOMA_WATCH_THRESHOLD * 100:.0f}%"
    conf_pct = f"{CONFIDENCE_THRESHOLD * 100:.0f}%"

    if severity_tier == "HIGH RISK":
        if pred_class != 'mel' and mel_p >= MELANOMA_WATCH_THRESHOLD:
            risk = (
                f"**Why HIGH RISK:** {name} is the top prediction, but the model "
                f"also gave melanoma {_pct(mel_p)}, above the {watch_pct} watch "
                f"level. A specialist should rule melanoma out."
            )
        elif confidence < CONFIDENCE_THRESHOLD:
            if pred_class == 'mel':
                risk = (
                    f"**Why HIGH RISK:** melanoma predictions are always referred "
                    f"to a specialist, and the confidence ({_pct(confidence)}) is "
                    f"also below the {conf_pct} safety level."
                )
            else:
                risk = (
                    f"**Why HIGH RISK:** overall confidence ({_pct(confidence)}) is "
                    f"below the {conf_pct} safety level. This flag reflects the "
                    f"model's uncertainty, not a finding that the lesion is "
                    f"dangerous. A specialist should review it."
                )
        elif pred_class == 'mel':
            risk = (
                "**Why HIGH RISK:** melanoma predictions are always referred to "
                "a specialist for review."
            )
        else:
            risk = "**Why HIGH RISK:** this case was flagged for specialist review."
    elif severity_tier == "MODERATE RISK":
        risk = (
            f"**Why MODERATE RISK:** {name} usually calls for a routine "
            f"dermatologist consultation rather than urgent referral."
        )
    else:
        risk = (
            f"**Why LOW RISK:** {name} is typically low risk, and the confidence "
            f"is above the {conf_pct} safety level, so routine monitoring is "
            f"usually enough."
        )

    # 4. Background and heatmap pointer
    background = (
        f"**About {name}:** {CLASS_CLINICAL_NOTES.get(pred_class, '')} "
        f"This is general background, not part of the model's reasoning."
    )
    heatmap = "The heatmap shows which region of the image the model focused on."

    return "\n\n".join([summary, reading, risk, background, heatmap])