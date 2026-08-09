# src/model.py
# EfficientNet-B3 model definition and loading

import torch
import torch.nn as nn
import timm
from pathlib import Path
import sys

# Add project root to path so we can import config
sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import MODEL_NAME, NUM_CLASSES, DROPOUT, MODEL_PATH


def build_model(num_classes: int = NUM_CLASSES, pretrained: bool = True) -> nn.Module:
    """
    Build EfficientNet-B3 model with custom classifier head.
    pretrained=True loads ImageNet weights (for training).
    pretrained=False loads empty weights (for inference, we load our own).
    """
    model = timm.create_model(MODEL_NAME, pretrained=pretrained, num_classes=num_classes, drop_rate=DROPOUT)
    return model


def load_trained_model(model_path: Path = MODEL_PATH, device: torch.device = None) -> tuple:
    """
    Load our trained EfficientNet-B3 from saved .pth file.
    This is what the app uses for inference — not training.
    """
    if device is None:
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    # Build empty model architecture first
    model = build_model(pretrained=False)

    # Load our trained weights into it
    model.load_state_dict(
        torch.load(model_path, map_location=device)
    )

    model = model.to(device)
    model.eval()  # Set to evaluation mode — disables dropout

    print(f"Model loaded from {model_path}")
    print(f"Running on: {device}")

    return model, device


def get_device() -> torch.device:
    """Returns GPU if available, otherwise CPU."""
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Device: {device}")
    return device


if __name__ == "__main__":
    # Quick test — run this file directly to confirm model loads correctly
    print("Testing model loading...")
    model, device = load_trained_model()
    print(f"Model ready. Parameters: {sum(p.numel() for p in model.parameters()):,}")
    