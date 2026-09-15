# app/main.py
# FastAPI backend — serves the model as a REST API
# Run with: uvicorn app.main:app --reload --port 8000

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import torch
import numpy as np
from PIL import Image
import io
import base64
import cv2
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import CLASS_NAMES, CLASS_FULL_NAMES, MODEL_PATH, API_HOST, API_PORT
from src.model   import load_trained_model, get_device
from src.gradcam import GradCAM, get_gradcam_overlay, get_target_layer
from src.severity import get_severity_grade
from src.explain   import generate_clinical_explanation
from src.dataset import get_transforms

# ── App Setup ──────────────────────────────────────────────
app = FastAPI(
    title       = "DermoLens AI",
    description = "Explainable skin lesion classification with EfficientNet-B3, Grad-CAM and severity grading",
    version     = "1.0.0"
)

# Allow Streamlit frontend to talk to this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Load Model at Startup ──────────────────────────────────
print("Loading model...")
device = get_device()
model, device = load_trained_model(MODEL_PATH, device)
gradcam = GradCAM(model, get_target_layer(model))
transform = get_transforms(is_training=False)
print("Model ready.")


# ── Helper ─────────────────────────────────────────────────
def numpy_to_base64(img_array: np.ndarray) -> str:
    """Converts numpy image array to base64 string for JSON response."""
    img_uint8 = (img_array * 255).astype(np.uint8)
    _, buffer = cv2.imencode('.png', cv2.cvtColor(img_uint8, cv2.COLOR_RGB2BGR))
    return base64.b64encode(buffer).decode('utf-8')


# ── Routes ─────────────────────────────────────────────────
@app.get("/")
def root():
    return {
        "message": "DermoLens AI is running",
        "docs"   : "/docs",
        "predict": "/predict"
    }


@app.get("/health")
def health():
    """Health check endpoint — confirms API and model are running."""
    return {
        "status"    : "healthy",
        "model"     : "EfficientNet-B3",
        "device"    : str(device),
        "classes"   : CLASS_NAMES
    }


@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    """
    Main prediction endpoint.

    Accepts: image file (jpg, png)
    Returns:
        - predicted class and full name
        - confidence score
        - severity tier + message + color
        - Grad-CAM overlay as base64 image
    """

    # Validate file type
    if file.content_type not in ["image/jpeg", "image/png", "image/jpg"]:
        raise HTTPException(
            status_code=400,
            detail="Only JPG and PNG images are supported."
        )

    try:
        # Read and preprocess image
        contents = await file.read()
        img = Image.open(io.BytesIO(contents)).convert('RGB')
        img_tensor = transform(img).unsqueeze(0).to(device)

        # Get prediction
        model.eval()
        with torch.no_grad():
            output = model(img_tensor)
            probs = torch.softmax(output, dim=1)
            confidence, pred_idx = probs.max(1)
            confidence = confidence.item()
            pred_idx   = pred_idx.item()

        pred_class    = CLASS_NAMES[pred_idx]
        pred_fullname = CLASS_FULL_NAMES[pred_class]

        # Full probability vector, needed for the melanoma safety net
        class_probs = {
            CLASS_NAMES[i]: probs[0, i].item() for i in range(len(CLASS_NAMES))
        }

        # Get severity grade (class_probs enables the secondary melanoma check)
        tier, message, color = get_severity_grade(pred_class, confidence, class_probs)

        # Generate Grad-CAM heatmap
        img_tensor_grad = img_tensor.clone().detach().requires_grad_()
        cam, _ = gradcam.generate(img_tensor_grad, pred_idx)
        orig, heatmap, overlay = get_gradcam_overlay(
            img_tensor_grad.squeeze(0), cam
        )

        # Convert overlay to base64 for JSON response
        overlay_b64 = numpy_to_base64(overlay)

        # Full breakdown across all 7 classes, as percentages, readable names as keys.
        # This lets a doctor see "how close was the runner-up guess" instead of
        # just the single winning prediction.
        all_probabilities = {
            CLASS_FULL_NAMES[code]: round(prob * 100, 2)
            for code, prob in class_probs.items()
        }

        # Plain-language written explanation for a doctor to read quickly
        clinical_explanation = generate_clinical_explanation(
            pred_class, confidence, class_probs, tier
        )

        return JSONResponse(content={
            "predicted_class"       : pred_class,
            "predicted_fullname"    : pred_fullname,
            "confidence"            : round(confidence * 100, 2),
            "severity_tier"         : tier,
            "severity_message"      : message,
            "severity_color"        : color,
            "gradcam_overlay"       : overlay_b64,
            "all_probabilities"     : all_probabilities,
            "clinical_explanation"  : clinical_explanation,
        })

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/classes")
def get_classes():
    """Returns all supported disease classes."""
    return {
        "classes": [
            {"code": code, "name": CLASS_FULL_NAMES[code]}
            for code in CLASS_NAMES
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host=API_HOST, port=API_PORT, reload=True)