# 🔬 DermoLens AI — Skin Lesion Classification

DermoLens AI is an AI-powered system designed to classify skin lesions into 7 disease categories using the **HAM10000 dataset**. It uses an **EfficientNet-B3** deep learning model, **Grad-CAM visual heatmaps** to explain predictions, and an **automated severity grading system** to guide patients and doctors.

---

## ✨ Key Features

- **7 Disease Classes**: Accurately detects common skin conditions including Melanoma, Basal Cell Carcinoma, Nevi, and more.
- **Explainable AI (Grad-CAM)**: Shows a colored visual heatmap on the image so you can see exactly which area the model focused on.
- **Automatic Severity Risk Tiers**:
  - 🔴 **HIGH RISK** (e.g., Melanoma or low model confidence) → Immediate specialist referral recommended.
  - 🟡 **MODERATE RISK** (e.g., Basal Cell Carcinoma, Actinic Keratosis) → Dermatologist consultation advised.
  - 🟢 **LOW RISK** (e.g., Nevi, Benign Keratosis) → Routine monitoring.
- **FastAPI REST Backend**: Serves predictions fast through a clean web API.
- **Streamlit Web UI**: Easy-to-use website interface where users can drag and drop images and view results.

---

## 🦠 Skin Diseases Covered

| Code | Disease Name | Risk Level |
|---|---|---|
| `mel` | Melanoma | 🔴 High Risk |
| `bcc` | Basal Cell Carcinoma | 🟡 Moderate Risk |
| `akiec` | Actinic Keratosis | 🟡 Moderate Risk |
| `nv` | Melanocytic Nevi | 🟢 Low Risk |
| `bkl` | Benign Keratosis | 🟢 Low Risk |
| `df` | Dermatofibroma | 🟢 Low Risk |
| `vasc` | Vascular Lesions | 🟢 Low Risk |

---

## 📁 Project Structure

```text
dermoscopic-lesion-classification/
├── app/
│   ├── main.py          # FastAPI web server
│   └── streamlit_app.py # Streamlit user interface
├── src/
│   ├── __init__.py      # Package initialization & exports
│   ├── model.py         # EfficientNet-B3 model definition
│   ├── dataset.py       # PyTorch dataset & data loaders
│   ├── gradcam.py       # Grad-CAM heatmap generator
│   ├── severity.py      # Severity risk grading rules
│   ├── train.py        # Model training script
│   └── evaluate.py     # Evaluation metrics & charts
├── tests/
│   └── test_severity.py # Severity grading tests
├── config.py            # Central configuration file
├── requirements.txt     # Python packages list
└── README.md            # Project guide
```

---

## 🚀 Getting Started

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

## 🧪 Running Tests & Verification

To run unit tests and confirm severity grading rules work properly:
```bash
python -m pytest tests/test_severity.py -v
```

---

## 🖥️ How to Run the Application

### Step 1: Start the FastAPI Backend Server
In your terminal, run:
```bash
uvicorn app.main:app --reload --port 8000
```
- API Documentation (Swagger UI): Open `http://localhost:8000/docs` in your browser.

### Step 2: Start the Streamlit Web UI
Open a **new terminal tab** and run:
```bash
streamlit run app/streamlit_app.py
```
- Open `http://localhost:8501` in your browser.
- Upload a skin image (JPG/PNG) to view the prediction, confidence, risk tier, and Grad-CAM heatmap.

---

## ⚠️ Medical Disclaimer

This project is created for **research and educational purposes only**. It is not a medical device and should not replace professional clinical diagnosis by a qualified dermatologist.
