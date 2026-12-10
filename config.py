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
IMAGE_SIZE       = 300                 # input image size (300x300, matches EfficientNet-B3 training)
BATCH_SIZE       = 32
NUM_EPOCHS       = 15
LEARNING_RATE_BACKBONE   = 1e-4       # lower LR for pretrained layers
LEARNING_RATE_CLASSIFIER = 1e-3       # higher LR for new classifier head
DROPOUT          = 0.4                 # was 0.3 — bumped as part of anti-overfitting pass
WEIGHT_DECAY     = 1e-4               # L2 regularization — was missing before, main overfitting fix
LABEL_SMOOTHING  = 0.1                # softens hard targets, reduces overconfidence
GRAD_CLIP_NORM   = 1.0                # stabilizes the val-loss spikes seen during training
EARLY_STOP_PATIENCE = 5               # stop if val loss doesn't improve for N epochs
OVERSAMPLE_MINORITY = True            # use WeightedRandomSampler for mel/df/vasc/akiec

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
CONFIDENCE_THRESHOLD = 0.35   # was 0.5 — lowered because label smoothing shifted normal confidence down

# Secondary safety net: even when melanoma is NOT the top prediction,
# if its probability is still meaningful, flag HIGH RISK anyway.
# This catches "confidently wrong" cases the top-1 check alone misses
# (e.g. model says "nv" at 90% but P(mel) was 0.35).
MELANOMA_WATCH_THRESHOLD = 0.30

# ── Normalization (ImageNet stats) ─────────────────────────
NORMALIZE_MEAN = [0.485, 0.456, 0.406]
NORMALIZE_STD  = [0.229, 0.224, 0.225]

# ── Saved Model ────────────────────────────────────────────
MODEL_PATH = MODELS_DIR / "best_model.pth"

# ── API Settings ───────────────────────────────────────────
API_HOST = "0.0.0.0"
API_PORT = 8000

print(f"Config loaded. Base dir: {BASE_DIR}")