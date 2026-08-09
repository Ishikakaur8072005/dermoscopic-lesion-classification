# src/gradcam.py
# Grad-CAM implementation — generates heatmaps explaining model predictions

import torch
import torch.nn as nn
import numpy as np
import cv2
from PIL import Image
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import IMAGE_SIZE, NORMALIZE_MEAN, NORMALIZE_STD, ARTIFACTS_DIR


class GradCAM:
    """
    Gradient-weighted Class Activation Mapping.
    Hooks into the last conv layer of EfficientNet-B3
    and uses gradients to highlight important image regions.
    """

    def __init__(self, model, target_layer):
        self.model = model
        self.target_layer = target_layer
        self.gradients = None
        self.activations = None

        # Register hooks — these run automatically during forward/backward pass
        target_layer.register_forward_hook(self._save_activation)
        target_layer.register_full_backward_hook(self._save_gradient)

    def _save_activation(self, module, input, output):
        """Saves feature map during forward pass."""
        self.activations = output.detach()

    def _save_gradient(self, module, grad_input, grad_output):
        """Saves gradients during backward pass."""
        self.gradients = grad_output[0].detach()

    def generate(self, input_tensor, class_idx: int):
        """
        Generate Grad-CAM heatmap for a given image and class.
        Returns: cam (numpy array 0-1), raw model output
        """
        self.model.eval()
        output = self.model(input_tensor)

        # Backpropagate for the target class
        self.model.zero_grad()
        class_score = output[0, class_idx]
        class_score.backward()

        # Weight activations by gradients
        gradients  = self.gradients[0]
        activations = self.activations[0]
        weights = gradients.mean(dim=(1, 2))

        # Build the CAM
        cam = (weights.view(-1, 1, 1) * activations).sum(dim=0)

        # ReLU — only keep positive influences
        cam = torch.relu(cam)
        cam = cam.cpu().numpy()

        # Resize to match input image size
        cam = cv2.resize(cam, (IMAGE_SIZE, IMAGE_SIZE))

        # Normalize to 0-1
        cam = (cam - cam.min()) / (cam.max() - cam.min() + 1e-8)

        return cam, output


def get_gradcam_overlay(img_tensor, cam: np.ndarray):
    """
    Overlays Grad-CAM heatmap on the original image.
    Returns: original image, heatmap, blended overlay — all as numpy arrays
    """
    # Denormalize the image tensor back to visible range
    img = img_tensor.detach().cpu().numpy().transpose(1, 2, 0)
    mean = np.array(NORMALIZE_MEAN)
    std  = np.array(NORMALIZE_STD)
    img  = std * img + mean
    img  = np.clip(img, 0, 1)

    # Apply JET colormap (blue=low attention, red=high attention)
    heatmap = cv2.applyColorMap(np.uint8(255 * cam), cv2.COLORMAP_JET)
    heatmap = cv2.cvtColor(heatmap, cv2.COLOR_BGR2RGB) / 255.0

    # Blend original image with heatmap (50/50)
    overlay = 0.5 * img + 0.5 * heatmap
    overlay = np.clip(overlay, 0, 1)

    return img, heatmap, overlay


def save_gradcam(overlay: np.ndarray, filename: str):
    """
    Saves the Grad-CAM overlay to the artifacts folder.
    """
    ARTIFACTS_DIR.mkdir(exist_ok=True)
    save_path = ARTIFACTS_DIR / filename
    img_to_save = (overlay * 255).astype(np.uint8)
    Image.fromarray(img_to_save).save(save_path)
    print(f"Grad-CAM saved to {save_path}")
    return save_path


def get_target_layer(model):
    """
    Returns the correct target layer for Grad-CAM
    in timm's EfficientNet-B3.
    """
    return model.conv_head


if __name__ == "__main__":
    print("GradCAM module loaded successfully")