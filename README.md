# 🌪️ AI-Powered Disaster Prediction & Emergency Response System

![Disaster Prediction Banner](docs/disaster_prediction_banner.png)

An advanced, end-to-end platform for real-time natural disaster forecasting and emergency response. It leverages a multi-model ensemble (Random Forest, Decision Trees, CNNs) for predicting floods, hurricanes, earthquakes, and wildfires. Powered by an autonomous AI agent architecture, it continuously monitors data feeds, manages offline Bluetooth/Wi-Fi Direct mesh networks, and coordinates evacuation plans.

---

## 🌟 Key Features

### 🤖 Autonomous AI Agents (Orchestrator Pipeline)
Five autonomous agents run continuously in the background, executing in strict dependency order:
- **DataFetchAgent**: Polls OpenWeather, USGS Earthquake Feed, and NASA FIRMS (fire data) asynchronously.
- **PredictionAgent**: Feeds live data into machine learning models (with deterministic physical fallback heuristics if the engine is offline) to calculate risk profiles.
- **AlertAgent**: Dispatches intelligent alerts (SMS/Email/In-App) when risk thresholds are exceeded.
- **ModelHealthAgent**: Monitors model accuracy drift over time and flags models needing retraining.
- **ResponseCoordinatorAgent**: Generates localized evacuation routes and shelter plans during emergencies.

### 📶 Offline Emergency Mesh Network
When the internet goes down, the system sustains communication via server-simulated edge P2P networking:
- **Bluetooth Low Energy (BLE) Mesh**: Propagates SOS messages and location updates using RSSI-based delivery probabilities.
- **Wi-Fi Direct Groups**: High-speed localized communication enabling Group Owner (GO) to client broadacasts.
- **Offline Sync Manager**: A persistent queue (saved to `offline_queue.json`) that caches outbound messages and synchronizes them aggressively the moment connectivity is restored.

### 👤 User Safety Portals
- **Intelligent Dashboard**: Real-time status tracking and safety alerts tied to user's geolocation.
- **Risk Mapping**: Dynamic Leaflet maps providing visual overlays of active hazard zones and safe routes.
- **Emergency Services**: One-click access to verified shelters, emergency contacts, and traffic-aware evacuation routing.

### 🛡️ Admin Control Panel & ML Training Center
- **Agent Dashboard**: Real-time WebSocket-enabled console to manage and monitor autonomous agents.
- **AI Model Training Center**: End-to-end data pipelines allowing admins to upload custom datasets (`.csv`), specify hyperparameters, and train new hardware-accelerated (RTX GPU) ML models.
- **Emergency Resource Management**: Manage relief camps, contact lists, and safety content dynamically.

---

## 📸 System Screenshots

### AI Training Hub & Agent Dashboard
![AI Training Center](docs/screenshots/admin_ai_training.png)
*(Admins can upload CSV datasets and train new models with real-time accuracy scoring)*

### Emergency Resource Management
![Resource Manager](docs/screenshots/admin_resources_manager.png)
*(Centralized control for deploying shelters and field hospitals)*

### Predictive Routing & SOS
![Emergency Contacts](docs/screenshots/user_emergency_contacts.png)
![Safe Routes](docs/screenshots/user_safe_routes.png)
*(Intelligent pathfinding avoids active hazard zones)*

### Live Threat Mapping
![Prediction Map](docs/screenshots/user_prediction_map.png)
![AI Predictions](docs/screenshots/user_predictions.png)

---

## 🛠️ Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | React 18, TypeScript, Material-UI, Vite, Chart.js, Leaflet |
| **Backend API** | FastAPI (Python 3.10+), Uvicorn, Pydantic, APScheduler |
| **AI / Machine Learning** | TensorFlow, PyTorch, scikit-learn, XGBoost |
| **Offline Comm. Mesh** | Simulated BLE / Wi-Fi Direct (Network APIs) |
| **Database** | SQLite + SQLAlchemy ORM (Async) |

---

## 🗂️ Project Structure

```text
disaster-prediction/
├── backend/
│   ├── app/
│   │   ├── agents/          # Autonomous background workers (Orchestrator, DataFetch, Alert)
│   │   ├── api/             # FastAPI REST endpoints
│   │   ├── database/        # Async SQLAlchemy ORM models
│   │   ├── models/          # ML predictors (flood, fire, quake, hurricane)
│   │   ├── schemas/         # Pydantic data validation schemas
│   │   └── services/        # Core business logic
│   ├── emergency_mesh/      # Offline mesh networking (BLE, Wi-Fi Direct, Sync)
│   └── main.py              # Application entry point
├── frontend/
│   └── src/
│       ├── components/      # React UI components (Maps, SOS Button, Sidebar)
│       ├── hooks/           # Custom React hooks (useTraining, usePrediction)
│       └── pages/           # Application views (Dashboards, Analytics)
├── ai_models/
│   ├── trained/             # Pre-compiled model binaries (.joblib, .h5)
│   └── run_backend.py       # Local server launcher with GPU acceleration
└── docs/
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+
- An NVIDIA RTX GPU (Recommended for accelerated local training)

### 1. Backend Setup
```bash
git clone <repository-url>
cd Disaster-Prediction-System

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # (Windows) or source venv/bin/activate (Mac/Linux)

# Install dependencies
pip install -r backend/requirements.txt
```

### 2. Frontend Setup
```bash
cd frontend
npm install
```

### 3. Running the Application
**Terminal 1 (Backend):**
```bash
# Starts FastAPI server with proper path resolutions and GPU acceleration
python ai_models/run_backend.py
```

**Terminal 2 (Frontend):**
```bash
cd frontend
npm run dev
```

Navigate to `http://localhost:3000` to view the app.

---

## 🔐 System Access

**Admin Dashboard:**
- **URL**: `http://localhost:3000/admin-login`
- **Default Username**: `admin`
- **Default Password**: `Admin@123`

---

## 📄 License
This project is licensed under the MIT License.