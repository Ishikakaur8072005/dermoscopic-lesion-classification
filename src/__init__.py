# src/__init__.py
# Makes src/ a proper Python package
# Exposes the most important functions for easy importing

from src.model    import build_model, load_trained_model, get_device
from src.severity import get_severity_grade, get_severity_summary
from src.gradcam  import GradCAM, get_gradcam_overlay, save_gradcam, get_target_layer
from src.evaluate import evaluate_model, print_metrics, plot_confusion_matrix, plot_class_distribution

__all__ = [
    "build_model",
    "load_trained_model",
    "get_device",
    "get_severity_grade",
    "get_severity_summary",
    "GradCAM",
    "get_gradcam_overlay",
    "save_gradcam",
    "get_target_layer",
    "evaluate_model",
    "print_metrics",
    "plot_confusion_matrix",
    "plot_class_distribution",
]