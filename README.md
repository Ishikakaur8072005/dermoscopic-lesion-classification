# DermoLens AI — Skin Lesion Classification

DermoLens AI is an explainable AI system designed to classify dermoscopic skin lesions into 7 disease categories using the **HAM10000 dataset**. It uses an **EfficientNet-B3** model (trained at **300x300** input resolution), **Grad-CAM visual heatmaps**, a plain-language clinical explanation generator, and an **automated severity grading safety net** to support screening workflows.

---

## Key Features

- **7 Disease Classes**: Classifies common pigmented skin lesions including Melanoma, Basal Cell Carcinoma, Actinic Keratosis, Melanocytic Nevi, Benign Keratosis, Dermatofibroma, and Vascular Lesions.
- **Explainable AI (Grad-CAM)**: Generates a visual attention heatmap overlaid on the 300x300 input image alongside a plain-language clinical explanation and full 7-class probability breakdown.
- **Automatic Severity Risk Tiers**:
  - **HIGH RISK** (Melanoma, low model confidence below `0.35`, or background melanoma probability `>= 0.30` even when not top-1) -> Immediate specialist referral recommended.
  - **MODERATE RISK** (Basal Cell Carcinoma, Actinic Keratosis) -> Dermatologist consultation advised.
  - **LOW RISK** (Melanocytic Nevi, Benign Keratosis, Dermatofibroma, Vascular Lesions with sufficient confidence) -> Routine monitoring.
- **FastAPI REST Backend**: Serves predictions, Grad-CAM overlays, severity tiers, and explanations over HTTP.
- **Multi-Page Streamlit Web UI**: Light-themed SaaS interface with a Home overview and lesion marquee, interactive Try It page (samples or upload), How It Works, Performance, and About pages.

---

## Skin Diseases Covered

| Code | Disease Name | Risk Level |
|---|---|---|
| `mel` | Melanoma | High Risk |
| `bcc` | Basal Cell Carcinoma | Moderate Risk |
| `akiec` | Actinic Keratosis | Moderate Risk |
| `nv` | Melanocytic Nevi | Low Risk |
| `bkl` | Benign Keratosis | Low Risk |
| `df` | Dermatofibroma | Low Risk |
| `vasc` | Vascular Lesions | Low Risk |

---

## Model Performance (HAM10000 Test Set, n=1,503)

Evaluated on a stratified 70/15/15 split (`7,010` train / `1,502` val / `1,503` test) using **300x300** RGB inputs:

- **Test Accuracy**: **84.63%** (up from 73.14% SVM baseline and 80.17% initial 224x224 EfficientNet-B3 run)
- **Macro F1**: **0.71**
- **Macro Recall**: **0.84** (84%)
- **Melanoma Recall (Raw Top-1)**: **79%** (132 of 167 true melanomas; melanoma F1: 0.69)
- **Melanoma Safety-Net Catch Rate**: **94.6%** (158 of 167 true melanomas flagged **HIGH RISK**, using `CONFIDENCE_THRESHOLD = 0.35` and `MELANOMA_WATCH_THRESHOLD = 0.30`)
- **Severity Tier Distribution (Test Set, n=1,503)**: **HIGH RISK** 804 (53.5%), **MODERATE RISK** 129 (8.6%), **LOW RISK** 570 (37.9%)

---

## Project Structure

```text
dermoscopic-lesion-classification/
├── .streamlit/
│   └── config.toml            # Streamlit light theme configuration
├── app/
│   ├── app.py                 # Multi-page Streamlit entrypoint
│   ├── main.py                # FastAPI web server (/predict, /health, /classes)
│   ├── styles.py              # Custom light-theme CSS and badge helpers
│   ├── assets/
│   │   ├── marquee/           # Dermoscopic thumbnails for the Home page marquee
│   │   └── sample_images/     # Bundled sample dermoscopic images
│   └── pages/
│       ├── home.py            # Overview and disease table
│       ├── try_it.py          # Interactive upload/sample inference UI
│       ├── how_it_works.py    # Model, Grad-CAM, and safety-net explanation
│       ├── performance.py     # Metrics and limitations
│       └── about.py           # Tech stack, dataset, and repo link
├── docs/                      # Training curves, confusion matrix, Grad-CAM, comparison JSON
├── models/                    # Saved model weights (best_model.pth)
├── notebooks/                 # Kaggle EDA, SVM baseline, and EfficientNet-B3 training notebooks
├── src/
│   ├── __init__.py            # Package initialization and exports
│   ├── dataset.py             # PyTorch dataset, 300x300 transforms, and dataloaders
│   ├── evaluate.py            # Evaluation metrics and charts
│   ├── explain.py             # Plain-language clinical explanation generator
│   ├── gradcam.py             # Grad-CAM heatmap generator
│   ├── model.py               # EfficientNet-B3 model definition and loader
│   ├── severity.py            # Severity risk grading rules and melanoma safety net
│   └── train.py               # Model training loop with regularization & early stopping
├── tests/
│   └── test_severity.py       # Severity grading unit tests
├── config.py                  # Central configuration file
├── requirements.txt           # Python packages list
├── start_app.bat              # Windows one-click launcher for API + Streamlit UI
└── README.md                  # Project guide
```

---

## Getting Started

### 1. Clone the Repository
```bash
git clone https://github.com/Ishikakaur8072005/dermoscopic-lesion-classification.git
cd dermoscopic-lesion-classification
```

### 2. Create and Activate Virtual Environment
```bash
python -m venv venv
# On Windows PowerShell:
.\venv\Scripts\Activate.ps1
# On Linux / Mac:
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

---

## Running Tests & Verification

To run unit tests and confirm severity grading rules work properly:
```bash
python -m pytest tests/test_severity.py -v
```

---

## How to Run the Application

### Option 1: One-Click Launch (Windows)
Double-click `start_app.bat` in the repository root (or run `start_app.bat` from Command Prompt). It opens two Command Prompt windows, activates `venv`, and starts both the FastAPI model server and the Streamlit web UI.

### Option 2: Manual Start (Two Terminals)
Activate your virtual environment in two separate terminals from the repository root:

1. **Terminal 1 — FastAPI Model Server**:
```bash
uvicorn app.main:app --reload
```
- API Documentation (Swagger UI): Open `http://localhost:8000/docs` in your browser.

2. **Terminal 2 — Streamlit Web UI**:
```bash
streamlit run app/app.py
```
- Open `http://localhost:8501` in your browser.
- Choose a bundled sample or upload a skin image (JPG/PNG) to view the prediction, confidence, 7-class probability chart, risk tier, clinical explanation, and attention heatmap.

---

## Known Limitations / Future Work

- **Dataset size and class imbalance**: HAM10000 (10,015 images total) is relatively small and heavily imbalanced (`nv` has 6,705 images vs. 115 for `df` and 142 for `vasc`).
- **Small rare-class test sets**: In the 1,503-image test split, Dermatofibroma (`df`) has only 17 images and Vascular Lesions (`vasc`) has 22, so per-class metrics for rare categories have high variance.
- **Safety-net over-flagging trade-off**: The safety net deliberately over-flags — 53.5% of all test images (804 of 1,503) are flagged HIGH RISK, including many non-melanoma lesions, which is an intentional trade-off because missing a melanoma is far more costly than sending a harmless lesion to a specialist.
- **Planned future work**: Combine HAM10000 with larger public dermoscopy datasets such as **ISIC 2019/2020** to improve generalization and rare-class evaluation.

---

## Medical Disclaimer

This project is created for **research and educational purposes only**. It is not a medical device and should not replace professional clinical diagnosis by a qualified dermatologist.
