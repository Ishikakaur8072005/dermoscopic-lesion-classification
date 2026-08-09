# src/evaluate.py
# Model evaluation — metrics, confusion matrix, per-class performance

import torch
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import CLASS_NAMES, DOCS_DIR


def evaluate_model(model, data_loader, device):
    """
    Runs model on a dataloader and collects
    all predictions and true labels.

    Returns:
        all_preds  (list): predicted class indices
        all_labels (list): true class indices
        all_probs  (list): confidence scores for predicted class
    """
    model.eval()
    all_preds  = []
    all_labels = []
    all_probs  = []

    with torch.no_grad():
        for images, labels in data_loader:
            images = images.to(device)
            outputs = model(images)
            probs = torch.softmax(outputs, dim=1)
            confidence, predicted = probs.max(1)

            all_preds.extend(predicted.cpu().numpy())
            all_labels.extend(labels.cpu().numpy())
            all_probs.extend(confidence.cpu().numpy())

    return all_preds, all_labels, all_probs


def print_metrics(all_preds, all_labels):
    """
    Prints overall accuracy and per-class
    precision, recall, F1.
    """
    acc = accuracy_score(all_labels, all_preds)
    print(f"\nOverall Accuracy: {acc * 100:.2f}%\n")
    print("Per-Class Performance:")
    print(classification_report(
        all_labels, all_preds,
        target_names=CLASS_NAMES
    ))
    return acc


def plot_confusion_matrix(all_preds, all_labels, save_filename: str = "confusion_matrix.png"):
    """
    Plots and saves confusion matrix to docs/ folder.
    """
    cm = confusion_matrix(all_labels, all_preds)

    plt.figure(figsize=(10, 8))
    sns.heatmap(
        cm,
        annot=True,
        fmt='d',
        cmap='Greens',
        xticklabels=CLASS_NAMES,
        yticklabels=CLASS_NAMES
    )
    plt.title('EfficientNet-B3 — Confusion Matrix', fontsize=14, fontweight='bold', pad=15)
    plt.ylabel('True Label')
    plt.xlabel('Predicted Label')
    plt.tight_layout()

    DOCS_DIR.mkdir(exist_ok=True)
    save_path = DOCS_DIR / save_filename
    plt.savefig(save_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Confusion matrix saved to {save_path}")
    return save_path


def plot_class_distribution(df, save_filename: str = "class_distribution.png"):
    """
    Plots and saves class distribution bar chart.
    """
    from config import CLASS_FULL_NAMES

    counts = df['dx'].value_counts()
    labels = [CLASS_FULL_NAMES[c] for c in counts.index]
    colors = ['#2ecc71' if c == 'nv' else '#e74c3c' for c in counts.index]

    fig, ax = plt.subplots(figsize=(10, 5))
    bars = ax.bar(labels, counts.values, color=colors, edgecolor='white')

    ax.set_title('Class Distribution — HAM10000 Dataset', fontsize=14, fontweight='bold', pad=15)
    ax.set_xlabel('Lesion Type')
    ax.set_ylabel('Number of Images')
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels, rotation=30, ha='right', fontsize=9)

    for bar, count in zip(bars, counts.values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 30,
            str(count),
            ha='center', va='bottom', fontsize=9, fontweight='bold'
        )

    plt.tight_layout()
    DOCS_DIR.mkdir(exist_ok=True)
    save_path = DOCS_DIR / save_filename
    plt.savefig(save_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Class distribution saved to {save_path}")
    return save_path


if __name__ == "__main__":
    print("Evaluate module loaded successfully")