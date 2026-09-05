# src/train.py
# Training pipeline for EfficientNet-B3

import torch
import torch.nn as nn
import torch.optim as optim
from pathlib import Path
import sys
import time

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import (
    NUM_EPOCHS,
    LEARNING_RATE_BACKBONE,
    LEARNING_RATE_CLASSIFIER,
    WEIGHT_DECAY,
    LABEL_SMOOTHING,
    GRAD_CLIP_NORM,
    EARLY_STOP_PATIENCE,
    MODEL_PATH
)
from src.model import build_model


def train_model(
    model,
    train_loader,
    val_loader,
    class_weights,
    device,
    epochs: int = NUM_EPOCHS
):
    """
    Full training loop for EfficientNet-B3.

    - Class weighted cross entropy loss for imbalance
    - Adam optimizer with differential learning rates
    - ReduceLROnPlateau scheduler
    - Saves best model checkpoint automatically

    Returns:
        train_losses, val_losses, train_accs, val_accs (lists)
    """

    # Loss function with class weights + label smoothing
    # (smoothing softens hard 0/1 targets so the model is penalized less
    # harshly for being "confidently right", which reduces overfitting)
    criterion = nn.CrossEntropyLoss(
        weight=torch.tensor(class_weights, dtype=torch.float32).to(device),
        label_smoothing=LABEL_SMOOTHING
    )

    # Differential learning rates
    # Backbone (pretrained) gets lower LR — already well trained
    # Classifier head gets higher LR — brand new, needs to learn fast
    # weight_decay (L2) added on both groups — this was previously 0,
    # a major contributor to the train/val accuracy gap.
    classifier_params = list(model.get_classifier().parameters()) if hasattr(model, 'get_classifier') else []
    backbone_params   = [p for p in model.parameters() if not any(p is cp for cp in classifier_params)]

    optimizer = optim.Adam([
        {'params': backbone_params,   'lr': LEARNING_RATE_BACKBONE},
        {'params': classifier_params, 'lr': LEARNING_RATE_CLASSIFIER},
    ], weight_decay=WEIGHT_DECAY)

    # Reduce LR when validation loss stops improving
    scheduler = optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, mode='min', patience=3, factor=0.5
    )

    train_losses, val_losses = [], []
    train_accs,   val_accs   = [], []
    best_val_acc  = 0.0
    best_val_loss = float('inf')
    epochs_no_improve = 0

    for epoch in range(epochs):
        start = time.time()

        # ── Training phase ──────────────────────────────────
        model.train()
        train_loss = 0
        train_correct = 0
        train_total = 0

        for images, labels in train_loader:
            images, labels = images.to(device), labels.to(device)

            optimizer.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, labels)
            loss.backward()
            # Gradient clipping — prevents the large val-loss spikes seen
            # in early epochs of the original run (e.g. epoch 3: 4.62)
            torch.nn.utils.clip_grad_norm_(model.parameters(), GRAD_CLIP_NORM)
            optimizer.step()

            train_loss += loss.item()
            _, predicted = outputs.max(1)
            train_correct += predicted.eq(labels).sum().item()
            train_total += labels.size(0)

        # ── Validation phase ────────────────────────────────
        model.eval()
        val_loss = 0
        val_correct = 0
        val_total = 0

        with torch.no_grad():
            for images, labels in val_loader:
                images, labels = images.to(device), labels.to(device)
                outputs = model(images)
                loss = criterion(outputs, labels)

                val_loss += loss.item()
                _, predicted = outputs.max(1)
                val_correct += predicted.eq(labels).sum().item()
                val_total += labels.size(0)

        # ── Metrics ─────────────────────────────────────────
        avg_train_loss = train_loss / len(train_loader)
        avg_val_loss   = val_loss   / len(val_loader)
        avg_train_acc  = train_correct / train_total * 100
        avg_val_acc    = val_correct   / val_total   * 100
        elapsed        = time.time() - start

        train_losses.append(avg_train_loss)
        val_losses.append(avg_val_loss)
        train_accs.append(avg_train_acc)
        val_accs.append(avg_val_acc)

        # Save best model
        saved = ""
        if avg_val_acc > best_val_acc:
            best_val_acc = avg_val_acc
            torch.save(model.state_dict(), MODEL_PATH)
            saved = "[SAVED]"

        scheduler.step(avg_val_loss)

        # Early stopping — tracked on val LOSS (not accuracy), since loss
        # is a smoother, earlier signal of overfitting starting to creep in
        if avg_val_loss < best_val_loss - 1e-4:
            best_val_loss = avg_val_loss
            epochs_no_improve = 0
        else:
            epochs_no_improve += 1

        print(
            f"Epoch [{epoch+1:2d}/{epochs}] "
            f"Train Loss: {avg_train_loss:.4f} Acc: {avg_train_acc:.2f}% | "
            f"Val Loss: {avg_val_loss:.4f} Acc: {avg_val_acc:.2f}% "
            f"[{elapsed:.0f}s] {saved}"
        )

        if epochs_no_improve >= EARLY_STOP_PATIENCE:
            print(f"\nEarly stopping — val loss hasn't improved for {EARLY_STOP_PATIENCE} epochs.")
            break

    print(f"\nBest validation accuracy: {best_val_acc:.2f}%")
    print(f"Model saved to: {MODEL_PATH}")
    return train_losses, val_losses, train_accs, val_accs


def plot_training_curves(train_losses, val_losses, train_accs, val_accs):
    """
    Plots and saves training curves to docs/ folder.
    """
    import matplotlib.pyplot as plt
    from config import DOCS_DIR

    epochs_range = range(1, len(train_losses) + 1)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

    ax1.plot(epochs_range, train_losses, 'b-o', label='Train Loss',     markersize=4)
    ax1.plot(epochs_range, val_losses,   'r-o', label='Val Loss',       markersize=4)
    ax1.set_title('Training vs Validation Loss', fontsize=13, fontweight='bold')
    ax1.set_xlabel('Epoch')
    ax1.set_ylabel('Loss')
    ax1.legend()
    ax1.grid(True, alpha=0.3)

    ax2.plot(epochs_range, train_accs, 'b-o', label='Train Accuracy', markersize=4)
    ax2.plot(epochs_range, val_accs,   'r-o', label='Val Accuracy',   markersize=4)
    ax2.set_title('Training vs Validation Accuracy', fontsize=13, fontweight='bold')
    ax2.set_xlabel('Epoch')
    ax2.set_ylabel('Accuracy (%)')
    ax2.legend()
    ax2.grid(True, alpha=0.3)

    plt.suptitle('EfficientNet-B3 Training Curves', fontsize=14, fontweight='bold')
    plt.tight_layout()

    DOCS_DIR.mkdir(exist_ok=True)
    save_path = DOCS_DIR / "training_curves.png"
    plt.savefig(save_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Training curves saved to {save_path}")
    return save_path


if __name__ == "__main__":
    print("Train module loaded successfully")