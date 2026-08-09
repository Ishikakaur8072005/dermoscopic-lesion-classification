# config.py
# Central configuration file — all settings in one place
# Change values here instead of hunting through multiple files

import os
from pathlib import Path

# ── Project Paths ──────────────────────────────────────────
BASE_DIR    = Path(__file__).resolve().parent
DATA_DIR    = BASE_DIR / "data"
MODELS_DIR  = BASE_DIR / "models"
ARTIFACTS_DIR = BASE_DIR / "artifacts"
NOTEBOOKS_DIR = BASE_DIR / "notebooks"
DOCS_DIR    = BASE_DIR / "docs"

# ── Model Settings ─────────────────────────────────────────
MODEL_NAME       = "efficientnet_b3"   # timm model name
NUM_CLASSES      = 7
IMAGE_SIZE       = 224                 # input image size (224x224)
BATCH_SIZE       = 32
NUM_EPOCHS       = 15
LEARNING_RATE_BACKBONE   = 1e-4       # lower LR for pretrained layers
LEARNING_RATE_CLASSIFIER = 1e-3       # higher LR for new classifier head
DROPOUT          = 0.3

# ── Dataset Settings ───────────────────────────────────────
CLASS_NAMES = ['akiec', 'bcc', 'bkl', 'df', 'mel', 'nv', 'vasc']

CLASS_FULL_NAMES = {
    'akiec': 'Actinic Keratosis',
    'bcc'  : 'Basal Cell Carcinoma',
    'bkl'  : 'Benign Keratosis',
    'df'   : 'Dermatofibroma',
    'mel'  : 'Melanoma',
    'nv'   : 'Melanocytic Nevi',
    'vasc' : 'Vascular Lesions'
}

TRAIN_SPLIT = 0.70
VAL_SPLIT   = 0.15
TEST_SPLIT  = 0.15
RANDOM_SEED = 42

# ── Severity Grading Settings ──────────────────────────────
HIGH_RISK_CLASSES     = ['mel']
MODERATE_RISK_CLASSES = ['bcc', 'akiec']
LOW_RISK_CLASSES      = ['nv', 'bkl', 'df', 'vasc']
CONFIDENCE_THRESHOLD  = 0.5   # below this → auto High Risk

# ── Normalization (ImageNet stats) ─────────────────────────
NORMALIZE_MEAN = [0.485, 0.456, 0.406]
NORMALIZE_STD  = [0.229, 0.224, 0.225]

# ── Saved Model ────────────────────────────────────────────
MODEL_PATH = MODELS_DIR / "best_model.pth"

# ── API Settings ───────────────────────────────────────────
API_HOST = "0.0.0.0"
API_PORT = 8000

print(f"Config loaded. Base dir: {BASE_DIR}")