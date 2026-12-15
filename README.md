# DermoLens AI — Skin Lesion Screening Aid

DermoLens AI is an explainable AI screening aid for dermoscopic (close-up) skin lesion photos. It scores 7 skin conditions, shows a heatmap of where the model looked, writes a plain-language summary, and assigns a clear risk level.

> **Important:** DermoLens AI is built for learning and research only. It is **not** a medical device and does **not** diagnose skin conditions. Always consult a qualified dermatologist for medical advice.

---

## What It Does

1. **Scores 7 skin lesion types** using an **EfficientNet-B3** model trained on `300x300` RGB images.
2. **Shows visual proof** with a **Grad-CAM** attention heatmap (red = high model attention, blue = low model attention) side by side with the original photo.
3. **Writes a plain-language summary** explaining the top prediction, how close the runner-up guesses were, and why the risk level was chosen.
4. **Runs a safety-net risk check** so low-confidence or possible melanoma cases are flagged **HIGH RISK** instead of slipping through:
   - **HIGH RISK**: Predicted Melanoma (`mel`), OR top confidence below `0.35` (`35%`), OR background melanoma probability `>= 0.30` (`30%`) even when another condition ranked first.
   - **MODERATE RISK**: Basal Cell Carcinoma (`bcc`) or Actinic Keratosis (`akiec`) with sufficient confidence.
   - **LOW RISK**: Melanocytic Nevi (`nv`), Benign Keratosis (`bkl`), Dermatofibroma (`df`), or Vascular Lesions (`vasc`) with sufficient confidence.
5. **Provides a fast web app and API**: A **FastAPI** backend serves predictions over HTTP to a clean, light-themed **Streamlit** web interface (`Home`, `Try It`, `How It Works`, `Performance`, and `About`).

---

## The 7 Skin Conditions Covered

| Code | Condition | Typical Risk Level |
|---|---|---|
| `mel` | Melanoma | High Risk |
| `bcc` | Basal Cell Carcinoma | Moderate Risk |
| `akiec` | Actinic Keratosis | Moderate Risk |
| `nv` | Melanocytic Nevi | Low Risk |
| `bkl` | Benign Keratosis | Low Risk |
| `df` | Dermatofibroma | Low Risk |
| `vasc` | Vascular Lesions | Low Risk |

---

## Dataset & Training Setup

- **Dataset**: **HAM10000** (`10,015` dermoscopic images total).
- **Split**: Stratified `70% / 15% / 15%` split (`7,010` train / `1,502` validation / `1,503` test images).
- **Model**: `efficientnet_b3` (via `timm` and PyTorch) trained at `300x300` resolution.
- **Overfitting & imbalance controls**: Class-weighted cross-entropy loss, minority-class oversampling (`WeightedRandomSampler`), dropout (`0.4`), weight decay (`1e-4`), label smoothing (`0.1`), gradient clipping (`1.0`), and early stopping (`patience = 5`).

---

## Verified Results (1,503-Image Test Set)

All final numbers below are measured on the `1,503` held-out test images using `CONFIDENCE_THRESHOLD = 0.35` and `MELANOMA_WATCH_THRESHOLD = 0.30`:

- **Test Accuracy**: **84.63%**
- **Macro F1**: **0.71**
- **Macro Recall**: **0.84** (84%)
- **Raw Top-1 Melanoma Recall**: **79%** (`132 of 167` true melanomas; melanoma F1: `0.69`)
- **Melanoma Safety-Net Catch Rate**: **94.6%** (`158 of 167` true melanomas flagged **HIGH RISK**)

### Test-Set Risk Tier Breakdown (n = 1,503)

| Risk Tier | Test Images Flagged | Share of Test Set |
|---|---|---|
| **HIGH RISK** | `804` | **53.5%** |
| **MODERATE RISK** | `129` | **8.6%** |
| **LOW RISK** | `570` | **37.9%** |

### Model Progression Comparison

| Model | Input Size | Test Accuracy | Macro F1 | Raw Melanoma Recall | Vascular Recall | Safety-Net Catch Rate |
|---|---|---|---|---|---|---|
| SVM Baseline | — | 73.14% | 0.35 | 25.1% | 0.0% | — |
| EfficientNet-B3 (Initial) | 224x224 | 80.17% | 0.72 | 75.0% | 95.0% | — |
| **EfficientNet-B3 (Final)** | **300x300** | **84.63%** | **0.71** | **79.0%** | **91.0%** | **94.6%** |

Evaluation charts and metrics are stored in `docs/`:
- `docs/training_curves.png`
- `docs/efficientnet_confusion_matrix.png`
- `docs/gradcam_results.png`
- `docs/severity_grading_analysis.png`
- `docs/class_distribution.png`
- `docs/sample_images_per_class.png`
- `docs/model_comparison.json`

---

## Project Structure

```text
dermoscopic-lesion-classification/
├── .streamlit/
│   └── config.toml                    # Light theme settings for Streamlit
├── app/
│   ├── app.py                         # Streamlit entrypoint with 5-page top navigation
│   ├── main.py                        # FastAPI server (/, /health, /predict, /classes)
│   ├── styles.py                      # Light-theme CSS, cards, marquee, and risk badges
│   ├── assets/
│   │   ├── marquee/                   # 16 lesion thumbnails for the Home page gallery
│   │   └── sample_images/             # 3 sample images (sample_1.jpg .. sample_3.jpg)
│   └── pages/
│       ├── home.py                    # Hero, marquee, stats strip, steps, and footer
│       ├── try_it.py                  # Sample cards, image upload, Altair chart, Grad-CAM
│       ├── how_it_works.py            # Plain-language overview of model, Grad-CAM, safety net
│       ├── performance.py             # Test metrics and known limits
│       └── about.py                   # Tech stack, HAM10000 credit, and disclaimer
├── docs/                              # Saved evaluation charts and model_comparison.json
├── models/
│   └── best_model.pth                 # Trained 300x300 EfficientNet-B3 weights
├── notebooks/
│   ├── 01-data-exploration.ipynb      # Dataset exploration (EDA)
│   ├── 02-svm-baseline.ipynb          # Classical SVM baseline
│   └── 03-efficientnet-training.ipynb # EfficientNet-B3 training and test-set evaluation
├── src/
│   ├── __init__.py                    # Package exports
│   ├── dataset.py                     # Dataset class, 300x300 transforms, and splits
│   ├── evaluate.py                    # Metrics and chart helpers
│   ├── explain.py                     # Plain-language explanation generator
│   ├── gradcam.py                     # Grad-CAM heatmap generator
│   ├── model.py                       # EfficientNet-B3 model loader
│   ├── severity.py                    # Risk tier rules and melanoma safety net
│   └── train.py                       # Training loop with regularization and early stopping
├── tests/
│   └── test_severity.py               # 17 unit tests for severity grading rules
├── config.py                          # Central paths, thresholds, and model settings
├── requirements.txt                   # Python dependencies
├── start_app.bat                      # Windows one-click launcher for API and UI
└── README.md                          # Project guide
```

---

## Setup & Installation

### 1. Clone the Repository
```bash
git clone https://github.com/Ishikakaur8072005/dermoscopic-lesion-classification.git
cd dermoscopic-lesion-classification
```

### 2. Create and Activate a Virtual Environment
```bash
python -m venv venv

# Windows PowerShell:
.\venv\Scripts\Activate.ps1

# Windows Command Prompt:
venv\Scripts\activate

# Linux / macOS:
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

---

## Running Tests

Run the 17 unit tests for the severity safety-net rules:
```bash
python -m pytest tests/test_severity.py -v
```

---

## How to Run the Application

### Option 1: One-Click Launch (Windows)
Double-click `start_app.bat` in the project root (or run `start_app.bat` in Command Prompt). It opens two Command Prompt windows, activates `venv`, and starts both the FastAPI model server and the Streamlit web UI.

### Option 2: Manual Start (Two Terminals)
Activate `venv` in two separate terminals from the project root:

1. **Terminal 1 — Start the FastAPI model server**:
```bash
uvicorn app.main:app --reload
```
- Runs on `http://localhost:8000` (interactive API docs at `http://localhost:8000/docs`).

2. **Terminal 2 — Start the Streamlit web UI**:
```bash
streamlit run app/app.py
```
- Open `http://localhost:8501` in your browser.
- Optional: set `API_URL` if the FastAPI server runs on a different host or port (defaults to `http://localhost:8000`).
- On the **Try It** page, pick one of the 3 sample images or upload a JPG/PNG photo to see the predicted condition, confidence bar, risk tier, written summary, 7-class probability chart, and attention heatmap.

---

## API Endpoints

- `GET /` — Basic service info
- `GET /health` — Health check (`status`, `model`, `device`, `classes`)
- `GET /classes` — Supported 7 disease codes and full names
- `POST /predict` — Accepts a JPG or PNG file and returns predicted class, confidence (`%`), severity tier/message, 7-class probabilities, written explanation, and base64 Grad-CAM overlay

---

## Known Limitations & Future Work

- **Small and uneven dataset**: HAM10000 has `10,015` images total and is heavily unbalanced (`6,705` images for `nv` vs. `115` for `df` and `142` for `vasc`).
- **Small rare-class test sets**: Out of `1,503` test images, Dermatofibroma (`df`) has only `17` images and Vascular Lesions (`vasc`) has `22`, so per-class scores on rare types are less reliable.
- **Intentional over-flagging trade-off**: The safety net flags **53.5%** of all test images (`804 of 1,503`) as **HIGH RISK**, including many non-melanoma lesions. This is deliberate because missing a melanoma is far costlier than referring a harmless lesion to a specialist.
- **Future work**: Combine HAM10000 with larger public dermoscopy datasets such as **ISIC 2019 / 2020** to improve generalization and rare-class testing.

---

## Credits & Disclaimer

- **Dataset**: Images from the **HAM10000** dataset (Tschandl et al., CC BY-NC 4.0).
- **Disclaimer**: Created for educational and research purposes only. It is not clinically validated, is not a medical device, and must not replace evaluation or diagnosis by a qualified dermatologist.
