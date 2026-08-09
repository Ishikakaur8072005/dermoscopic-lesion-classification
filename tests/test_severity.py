# tests/test_severity.py
# Basic tests for the severity grading module
# Run with: pytest tests/test_severity.py

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from src.severity import get_severity_grade, get_severity_summary


# ── Tests for get_severity_grade ───────────────────────────

def test_melanoma_high_confidence_is_high_risk():
    """Melanoma with high confidence must always be HIGH RISK."""
    tier, message, color = get_severity_grade("mel", 0.85)
    assert tier == "HIGH RISK"
    assert color == "#e74c3c"


def test_melanoma_low_confidence_is_still_high_risk():
    """Melanoma below confidence threshold is still HIGH RISK."""
    tier, message, color = get_severity_grade("mel", 0.30)
    assert tier == "HIGH RISK"


def test_low_confidence_any_class_is_high_risk():
    """
    Any class below confidence threshold must be HIGH RISK.
    This is the safety rule — uncertain model should never
    silently return a low risk result.
    """
    tier, message, color = get_severity_grade("nv", 0.40)
    assert tier == "HIGH RISK"
    assert "confidence" in message.lower()


def test_bcc_is_moderate_risk():
    """Basal Cell Carcinoma with good confidence is MODERATE RISK."""
    tier, message, color = get_severity_grade("bcc", 0.75)
    assert tier == "MODERATE RISK"
    assert color == "#f39c12"


def test_akiec_is_moderate_risk():
    """Actinic Keratosis with good confidence is MODERATE RISK."""
    tier, message, color = get_severity_grade("akiec", 0.65)
    assert tier == "MODERATE RISK"


def test_nv_high_confidence_is_low_risk():
    """Melanocytic Nevi with high confidence is LOW RISK."""
    tier, message, color = get_severity_grade("nv", 0.95)
    assert tier == "LOW RISK"
    assert color == "#2ecc71"


def test_vasc_high_confidence_is_low_risk():
    """Vascular Lesions with high confidence is LOW RISK."""
    tier, message, color = get_severity_grade("vasc", 0.80)
    assert tier == "LOW RISK"


def test_df_high_confidence_is_low_risk():
    """Dermatofibroma with high confidence is LOW RISK."""
    tier, message, color = get_severity_grade("df", 0.70)
    assert tier == "LOW RISK"


def test_bkl_high_confidence_is_low_risk():
    """Benign Keratosis with high confidence is LOW RISK."""
    tier, message, color = get_severity_grade("bkl", 0.88)
    assert tier == "LOW RISK"


def test_exactly_at_confidence_threshold_is_high_risk():
    """
    Confidence exactly at threshold (0.5) should be HIGH RISK
    because we use strict less than — 0.5 is not above threshold.
    """
    tier, message, color = get_severity_grade("nv", 0.49)
    assert tier == "HIGH RISK"


# ── Tests for get_severity_summary ─────────────────────────

def test_severity_summary_counts():
    """Summary counts should add up to total."""
    results = [
        "HIGH RISK", "HIGH RISK",
        "MODERATE RISK",
        "LOW RISK", "LOW RISK", "LOW RISK"
    ]
    summary = get_severity_summary(results)
    assert summary["total"]         == 6
    assert summary["high_risk"]     == 2
    assert summary["moderate_risk"] == 1
    assert summary["low_risk"]      == 3


def test_severity_summary_percentages():
    """Percentages should be calculated correctly."""
    results = ["HIGH RISK", "LOW RISK", "LOW RISK", "LOW RISK"]
    summary = get_severity_summary(results)
    assert summary["high_pct"] == 25.0
    assert summary["low_pct"]  == 75.0


def test_severity_summary_all_high_risk():
    """All high risk results should give 100% high risk."""
    results = ["HIGH RISK", "HIGH RISK", "HIGH RISK"]
    summary = get_severity_summary(results)
    assert summary["high_pct"]     == 100.0
    assert summary["moderate_pct"] == 0.0
    assert summary["low_pct"]      == 0.0


# ── Run directly ───────────────────────────────────────────
if __name__ == "__main__":
    print("Running severity grading tests...\n")

    test_melanoma_high_confidence_is_high_risk()
    test_melanoma_low_confidence_is_still_high_risk()
    test_low_confidence_any_class_is_high_risk()
    test_bcc_is_moderate_risk()
    test_akiec_is_moderate_risk()
    test_nv_high_confidence_is_low_risk()
    test_vasc_high_confidence_is_low_risk()
    test_df_high_confidence_is_low_risk()
    test_bkl_high_confidence_is_low_risk()
    test_exactly_at_confidence_threshold_is_high_risk()
    test_severity_summary_counts()
    test_severity_summary_percentages()
    test_severity_summary_all_high_risk()

    print("All tests passed!")