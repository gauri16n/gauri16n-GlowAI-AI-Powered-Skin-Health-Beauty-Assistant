# GlowAI: AI-Powered Skin Health & Beauty Assistant

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9+-blue.svg" alt="Python">
  <img src="https://img.shields.io/badge/OpenCV-4.x-orange.svg" alt="OpenCV">
  <img src="https://img.shields.io/badge/Streamlit-1.30-red.svg" alt="Streamlit">
  <img src="https://img.shields.io/badge/FastAPI-0.109-green.svg" alt="FastAPI">
  <img src="https://img.shields.io/badge/Google_Gemini-API-purple.svg" alt="Gemini">
  <img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License">
</p>

---

## 📋 Project Overview

**GlowAI** is a sophisticated, AI-driven web application designed to provide users with instant, personalized skin health analysis. By uploading a photo or using a live camera, users receive a detailed breakdown of key skin metrics. The platform features an integrated AI assistant, powered by Google's Gemini API, to offer bespoke skincare advice and generate unique daily routines based on the analysis results.

The system uses **OpenCV** for algorithmic image analysis and **Google MediaPipe** for accurate facial detection, ensuring that the analysis is focused and relevant. All user data and analysis history can be persistently stored in a PostgreSQL database, transforming it from a simple tool into a personal skin health journey tracker.

---

## 🎯 Key Features

-   **Dual Analysis Modes**: Analyze skin via **file upload** or a **live webcam feed**.
-   **Real-Time CV Analysis**: Utilizes **OpenCV** and **MediaPipe** to algorithmically assess wrinkles, dark spots, puffy eyes, acne, and blackheads without needing a pre-trained deep learning model.
-   **AI-Powered Chat Assistant**: A conversational AI, powered by **Google Gemini**, that provides skincare advice contextualized with the user's latest scan results.
-   **Personalized Routine Generation**: Dynamically creates unique morning and night skincare routines using Gemini, tailored to the user's specific analysis scores and age.
-   **User Authentication & History**: Full user registration and login system with a **PostgreSQL** backend to save analysis history and track progress over time.
-   **Interactive Dashboard**: A beautiful and responsive UI built with **Streamlit**, providing clear visualizations of skin health scores.
-   **Decoupled Backend**: A robust **FastAPI** server handles the heavy-lifting of image analysis, ensuring the dashboard remains fast and responsive.

---

## 🚀 Quick Start

Follow these steps to get GlowAI running on your local machine.

### 1. Prerequisites

-   **Python 3.11**
-   **PostgreSQL & pgAdmin** (Optional, for saving user data. If not installed, the app runs in Demo Mode).
-   **Git**

### 2. Get the Project

Place the project in a GitHub repository before deploying it to Streamlit
Community Cloud. The working folder itself may be uploaded to a new repository.

### 3. Environment Setup

The app requires a Google Gemini API key to power the AI assistant and routine generator.

1.  **Create a `.env` file** by copying the example:
    ```bash
    # On Windows
    copy .env.example .env

    # On Linux / macOS
    cp .env.example .env
    ```
2.  **Edit the `.env` file** and add your API key:
    ```
    GEMINI_API_KEY="your_google_gemini_api_key_here"
    # The DATABASE_URL is pre-configured for local use.
    # Change it only if your PostgreSQL setup is different.
    DATABASE_URL="postgresql://postgres:replace_with_your_password@localhost:5432/ai_dermal"
    ```

### 4. Database Setup (Optional)

To enable user accounts and save history, set up the PostgreSQL database.

1.  Open **pgAdmin**.
2.  Connect to your PostgreSQL server.
3.  Right-click `Databases` -> `Create` -> `Database...` and name it **`ai_dermal`**.
4.  Connect to the new `ai_dermal` database and open the **Query Tool**.
5.  Open the `users_table.sql` file, copy its content into the Query Tool, and run it to create the user table.
6.  Clear the Query Tool, then open `database_setup.sql`, copy its content, and run it to create the analysis logs table.

Your database is now ready! The app will automatically connect if it's running.

### 5. Run the Application

#### On Windows (Recommended)

The project includes convenient startup scripts. Simply double-click:

-   **`RUN_GLOWAI.bat`**

This script will automatically:
1.  Create a Python 3.11 virtual environment (`.venv`) if it doesn't exist.
2.  Install dashboard and FastAPI dependencies from `requirements.txt` and `requirements-api.txt`.
3.  Start the FastAPI backend server.
4.  Launch the Streamlit dashboard in your browser.

#### On Linux / macOS

```bash
# 1. Create and activate a virtual environment
python3.11 -m venv .venv
source .venv/bin/activate

# 2. Install dashboard and API dependencies
pip install -r requirements.txt -r requirements-api.txt

# 3. Run the FastAPI backend in one terminal
uvicorn src.api.main:app --reload

# 4. Run the Streamlit dashboard in a second terminal
streamlit run glowai_dashboard.py
```

---

## ☁️ Streamlit Community Cloud

The dashboard and image-analysis API are separate services. Streamlit Cloud runs
the dashboard only, so the FastAPI service must also be hosted at a public HTTPS
URL using a Python web-service deployment such as Render.

1. Push the project to a GitHub repository.
2. In Streamlit Community Cloud, create an app from that repository, select
   Python 3.11, and set the main file to `glowai_dashboard.py`. The root
   `requirements.txt` contains only the dashboard dependencies.
3. Deploy the FastAPI service separately on Render using the included
   `render.yaml` blueprint. Confirm `https://<api-host>/api/v1/health` responds
   before connecting the dashboard. Set `DATABASE_URL` in the Render service
   environment too if the API should initialize its optional PostgreSQL tables.
4. Add these values under the Streamlit app's **Settings → Secrets**. Use the
   hosted PostgreSQL URL; the example file is
   `.streamlit/secrets.toml.example`.

   ```toml
   GEMINI_API_KEY = "your_gemini_api_key"
   API_BASE_URL = "https://<api-host>"
   DATABASE_URL = "postgresql://user:password@host:5432/database"
   ```

The Gemini integration is already in the dashboard and reads `GEMINI_API_KEY`
from Streamlit secrets or a local `.env` file. A hosted PostgreSQL database is
needed for persistent accounts and analysis history; without it, the dashboard
uses demo mode. Do not commit real keys, passwords, a `secrets.toml` file, the
face-photo dataset, local database files, or trained model weights. Those data
and artifacts are excluded by `.gitignore`.

For model training, use Python 3.11 and install `requirements-ml.txt`, then run:

```bash
py -3.11 -m pip install -r requirements-ml.txt
py -3.11 -u src\ml\train_skin_condition_model.py --epochs 50
```

To continue from the saved best checkpoint, add `--resume` to the training
command.

The training script saves the model and class labels under `models/`. The
FastAPI image endpoint currently calculates OpenCV-based scores; the trained
four-class classifier is not yet connected to that endpoint.

---

## 📈 Skin Health Score

### Formula

The wrinkle score (0-5) is first normalized to a 0-100 scale.
`Normalized Wrinkle = (wrinkle_score / 5) * 100`

```
Skin Health Score = 100 - (0.4 × Wrinkle Score + 0.3 × Dark Spot Score + 0.3 × Puffy Eye Score)
```

### Categories

| Score Range | Category | Color |
|-------------|----------|-------|
| 80-100 | Excellent | 🟢 Green |
| 60-79 | Moderate | 🟡 Yellow |
| 0-59 | Needs Care | 🔴 Red |

---

## 🔌 API Endpoints

### POST /api/v1/analyze-image

Analyze a facial image using the current OpenCV-based scoring endpoint.

**Request:**
```bash
curl -X POST "http://localhost:8000/api/v1/analyze-image" \
  -F "file=@face.jpg"
```

**Response:**
```json
{
  "wrinkle_score": 2.5,
  "dark_spot_score": 15.3,
  "puffy_eye_score": 8.7,
  "acne_score": 5.0,
  "blackheads_score": 8.0,
  "predicted_skin_age": 28,
  "health_score": 78.5,
  "confidence": 0.95,
  "health_category": "Moderate",
  "filename": "face.jpg",
  "timestamp": "2026-12-31T14:00:00"
}
```

### Other Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/health` | GET | API health check |

---

## 📱 Dashboard Features

The Streamlit dashboard contains upload and camera scanning, Gemini chat and
routine generation, wellness suggestions, and a progress/history page. Analysis
requests go to the separately hosted FastAPI service.

---

## 🧪 Evaluation Metrics

The values below are goals only; this project has not reported measured held-out
model results. Do not present them as achieved performance.

### Target Metrics

| Metric | Target |
|--------|--------|
| Accuracy | > 85% |
| Precision | > 80% |
| Recall | > 80% |
| F1-Score | > 80% |
| ROC-AUC | > 85% |

---

## 🛠️ Planned MLOps Work

MLflow experiment tracking and production drift monitoring are not implemented
yet.

---

## 📝 Resume Bullet Points

### Accurate Project Summary

- Built a Streamlit skincare assistant with photo upload, camera capture,
  analysis history, and Gemini-powered chat and routine generation.
- Implemented a FastAPI image endpoint using OpenCV and MediaPipe-based
  heuristics for skin metrics.
- Added an EfficientNetB0 four-class model training script. Its trained model is
  not currently connected to the FastAPI inference endpoint.
- Treat model accuracy, production usage, and business-impact measurements as
  unreported until they have been measured and verified.

---

## 🔮 Future Scope

### Phase 2 Enhancements

1. **3D Face Analysis**: Integrate 3D facial modeling for deeper analysis
2. **Treatment Recommendations**: AI-powered skincare product suggestions
3. **Multi-Skin Type Support**: Expand to diverse skin tones with fair AI
4. **Real-Time Video Analysis**: Live camera feed processing
5. **Mobile SDK**: iOS/Android native SDK development

### Research Directions

- Transformer-based architectures for better feature extraction
- Self-supervised learning for reduced annotation requirements
- Federated learning for privacy-preserving training

---

## 📄 License

No `LICENSE` file is included yet. Choose and add a license before publishing
the source as an open-source project.

---

## 🙏 Acknowledgments

- [MediaPipe](https://google.github.io/mediapipe/) - Face detection
- [TensorFlow](https://www.tensorflow.org/) - Deep learning framework
- [EfficientNet](https://arxiv.org/abs/1905.11946) - Model architecture

---

<div align="center">

**Made with ❤️ for Skin Health AI**

**GlowAI — Skin Health AI**
outputs:
<img width="950" height="449" alt="Screenshot 2026-06-04 075549" src="https://github.com/user-attachments/assets/5a0f00b0-8f20-4598-a311-e0ad459c6766" />
<img width="948" height="437" alt="Screenshot 2026-06-04 075631" src="https://github.com/user-attachments/assets/2a1b397c-a279-474d-be46-2c8d68d358f2" />
<img width="941" height="430" alt="Screenshot 2026-06-04 075654" src="https://github.com/user-attachments/assets/70feadce-c82c-4b6d-a253-e6b892815b41" />
<img width="950" height="433" alt="Screenshot 2026-06-04 075719" src="https://github.com/user-attachments/assets/a4dc095a-45fd-4004-8992-9e319df42d26" />




</div>
