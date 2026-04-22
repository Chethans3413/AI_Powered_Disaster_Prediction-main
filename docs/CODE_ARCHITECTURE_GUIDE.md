# 🏗️ Code Architecture & Flow Guide

## 📋 Table of Contents
1. [System Overview](#system-overview)
2. [Project Structure](#project-structure)
3. [Backend Architecture](#backend-architecture)
4. [Frontend Architecture](#frontend-architecture)
5. [Code Flow](#code-flow)
6. [Key Components](#key-components)
7. [API Endpoints](#api-endpoints)
8. [Database & Data Models](#database--data-models)

---

## 🌐 System Overview

**Project Name:** AI-Powered Disaster Prediction & Emergency Response System  
**Architecture:** Full-Stack Web Application (FastAPI + React)  
**Primary Technologies:**
- **Backend:** Python 3.9+, FastAPI, TensorFlow, PyTorch, scikit-learn
- **Frontend:** React 18, TypeScript, Material-UI, Vite
- **AI/ML:** Random Forest, CNN, SVM, KNN, XGBoost
- **APIs:** Google Maps, Twilio SMS, Email (SMTP)

---

## 📁 Project Structure

```
DISASTER 2.0/
│
├── 📂 backend/                    # Python FastAPI Backend
│   ├── main.py                    # Main FastAPI application entry
│   ├── .env                       # Environment variables
│   ├── requirements.txt           # Python dependencies
│   │
│   └── 📂 app/
│       ├── __init__.py
│       │
│       ├── 📂 api/                # API Route Handlers
│       │   ├── predictions.py     # Disaster prediction endpoints
│       │   ├── emergency.py       # Emergency services API
│       │   ├── auth.py            # Admin authentication
│       │   ├── data_management.py # CRUD operations for disaster data
│       │   ├── notifications.py   # Email/SMS notification endpoints
│       │   ├── user_contacts.py   # User contact management
│       │   ├── broadcast_alerts.py# Alert broadcasting system
│       │   ├── safety.py          # Safety protocols API
│       │   ├── navigation.py      # Safe routing API
│       │   ├── location.py        # Location services API
│       │   ├── offline.py         # Offline mesh network API
│       │   ├── weather.py         # Weather data API
│       │   ├── health.py          # System health checks
│       │   └── ai_training.py     # AI model training API
│       │
│       ├── 📂 models/             # AI/ML Prediction Models
│       │   ├── flood_predictor.py    # Flood prediction (Random Forest)
│       │   ├── hurricane_predictor.py# Hurricane tracking (CNN + DT)
│       │   ├── earthquake_predictor.py# Earthquake detection (Ensemble)
│       │   ├── fire_predictor.py     # Fire detection (FireNet CNN)
│       │   ├── auth.py               # Auth data models
│       │   ├── user.py               # User data models
│       │   └── data_management.py    # Disaster data models
│       │
│       ├── 📂 services/           # Business Logic Services
│       │   ├── disaster_prediction_engine.py  # Core prediction engine
│       │   ├── ai_prediction_engine.py        # Advanced AI engine
│       │   ├── ai_training_service.py         # Model training service
│       │   ├── notification_service.py        # Email/SMS notifications
│       │   ├── enhanced_notification_service.py
│       │   ├── data_management_service.py     # Data CRUD operations
│       │   ├── auth_service.py               # JWT authentication
│       │   ├── location_services.py          # GPS tracking
│       │   ├── offline_communication.py       # Mesh network
│       │   ├── weather_service.py            # Weather data
│       │   ├── user_service.py               # User management
│       │   ├── modern_user_service.py
│       │   └── user_contacts_service.py
│       │
│       ├── 📂 database/           # Database Configuration
│       │   ├── __init__.py
│       │   └── database.py        # SQLAlchemy setup
│       │
│       └── 📂 middleware/         # Custom Middleware
│           └── logging_middleware.py
│
├── 📂 frontend/                   # React Frontend
│   ├── package.json               # Node.js dependencies
│   ├── vite.config.ts             # Vite configuration
│   ├── index.html                 # Main HTML file
│   │
│   └── 📂 src/
│       ├── main.tsx               # React entry point
│       ├── App.tsx                # Main App component with routing
│       ├── index.css              # Global styles
│       │
│       ├── 📂 pages/              # Main Page Components
│       │   ├── Dashboard.tsx           # Home dashboard
│       │   ├── ModernPredictionMap.tsx # Interactive map
│       │   ├── Predictions.tsx         # AI predictions view
│       │   ├── EmergencyServices.tsx   # Emergency services
│       │   ├── SafetyDashboard.tsx     # Safety features
│       │   ├── SafetyPage.tsx          # Safety protocols
│       │   ├── DataAnalytics.tsx       # Analytics dashboard
│       │   ├── Settings.tsx            # User settings
│       │   ├── AdminLogin.tsx          # Admin login page
│       │   ├── AdminDashboard.tsx      # Admin data management
│       │   └── AITrainingPanel.tsx     # AI training interface
│       │
│       ├── 📂 components/         # Reusable UI Components
│       │   ├── Navbar.tsx              # Top navigation bar
│       │   ├── Sidebar.tsx             # Side navigation
│       │   ├── SOSButton.tsx           # Emergency SOS button
│       │   └── ...
│       │
│       ├── 📂 services/           # API Service Layer
│       │   └── api.ts                  # Axios API client
│       │
│       ├── 📂 contexts/           # React Contexts
│       │   ├── AdminContext.tsx        # Admin auth context
│       │   └── GoogleMapsContext.tsx   # Maps API context
│       │
│       ├── 📂 config/             # Configuration Files
│       │   └── maps.config.ts          # Google Maps config
│       │
│       ├── 📂 i18n/               # Internationalization
│       │   └── ...
│       │
│       └── 📂 utils/              # Utility Functions
│           └── ...
│
├── 📂 ai_models/                  # Trained AI Models Storage
│   ├── flood/
│   ├── hurricane/
│   ├── earthquake/
│   ├── fire/
│   └── datasets/
│
├── 📂 data_ingestion/             # Data Ingestion Scripts
├── 📂 tests/                      # Test Files
│
└── 📄 Configuration Files
    ├── requirements.txt           # Python dependencies
    ├── docker-compose.yml         # Docker configuration
    ├── .env                       # Environment variables
    └── README.md                  # Main documentation

```

---

## 🔧 Backend Architecture

### 1. **Main Application Entry** (`backend/main.py`)

**Location:** `backend/main.py`

**Purpose:** FastAPI application initialization and configuration

**Key Components:**
```python
# Core FastAPI app
app = FastAPI(
    title="AI-Powered Disaster Prediction System",
    version="1.0.0",
    docs_url="/api/docs"
)

# Middleware configuration
- CORSMiddleware: Handles cross-origin requests
- GZipMiddleware: Compresses responses
- TrustedHostMiddleware: Security layer
- Custom logging middleware: Request/response logging

# Router inclusions
- predictions: /api/v1 (disaster predictions)
- emergency: /api/v1 (emergency services)
- auth: /api/v1 (authentication)
- data_management: /api/v1 (CRUD operations)
- notifications: /api/v1 (alerts)
- safety, navigation, location, offline, weather, health
- ai_training: /api/v1 (model training)
```

**Startup Process:**
1. Load environment variables from `.env`
2. Configure logging (console + file)
3. Initialize FastAPI app with middleware
4. Include all API routers
5. Start server with uvicorn (lazy-load AI models on first request)

---

### 2. **API Routes** (`backend/app/api/`)

#### **predictions.py** - Disaster Predictions
**Location:** `backend/app/api/predictions.py`

**Endpoints:**
- `POST /api/v1/predict/all` - Combined predictions for all disasters
- `POST /api/v1/predict/flood` - Flood-specific prediction
- `POST /api/v1/predict/hurricane` - Hurricane prediction
- `POST /api/v1/predict/earthquake` - Earthquake prediction
- `POST /api/v1/predict/fire` - Fire detection prediction

**Logic Flow:**
```
Request → Validate sensor data → Initialize predictors (lazy) 
→ Call predictor.predict() → Calculate risk level 
→ Return prediction response
```

**Request Model:**
```python
class SensorDataRequest(BaseModel):
    latitude: float
    longitude: float
    temperature: Optional[float]
    humidity: Optional[float]
    pressure: Optional[float]
    wind_speed: Optional[float]
    # ... more sensor fields
```

---

#### **emergency.py** - Emergency Services
**Location:** `backend/app/api/emergency.py`

**Endpoints:**
- `GET /api/v1/emergency/shelters` - Find nearby shelters
- `POST /api/v1/emergency/route` - Calculate safe evacuation route
- `GET /api/v1/emergency/alerts` - Active disaster alerts
- `GET /api/v1/emergency/contacts` - Emergency contact info

**Features:**
- Real-time shelter availability
- Safe route calculation avoiding disaster zones
- Integration with Google Maps API
- Distance-based sorting

---

#### **auth.py** - Admin Authentication
**Location:** `backend/app/api/auth.py`

**Endpoints:**
- `POST /api/v1/auth/login` - Admin login (JWT token generation)
- `POST /api/v1/auth/verify` - Verify JWT token

**Authentication Flow:**
```
Login Request → Validate credentials → Generate JWT token 
→ Return token → Client stores token 
→ Future requests include token in header 
→ Middleware validates token
```

**Default Credentials:**
- Username: `admin`
- Password: `Admin@123`

---

#### **data_management.py** - Disaster Data CRUD
**Location:** `backend/app/api/data_management.py`

**Endpoints:**
- `GET /api/v1/disaster-data/` - List all disaster records
- `POST /api/v1/disaster-data/` - Create new record
- `PUT /api/v1/disaster-data/{id}` - Update existing record
- `DELETE /api/v1/disaster-data/{id}` - Delete record

**Protected:** Requires admin JWT token

---

#### **notifications.py** - Alert System
**Location:** `backend/app/api/notifications.py`

**Endpoints:**
- `POST /api/v1/notifications/send-test` - Send test notification
- `GET /api/v1/notifications/config-status` - Check email/SMS config
- `POST /api/v1/notifications/disaster-alert` - Send disaster alert

**Integration:**
- Email: SMTP (Gmail, Outlook, SendGrid)
- SMS: Twilio API

---

### 3. **AI/ML Models** (`backend/app/models/`)

#### **Flood Predictor** (`flood_predictor.py`)
**Location:** `backend/app/models/flood_predictor.py`

**Algorithm:** Random Forest Classifier

**Features Used:**
- Precipitation rate
- Water level
- Soil moisture
- Historical rainfall
- Elevation data

**Training Process:**
1. Generate synthetic training data
2. Extract relevant features
3. Train Random Forest model
4. Optimize hyperparameters
5. Validate model accuracy

**Prediction Output:**
```python
{
    "disaster_type": "flood",
    "risk_level": "high",  # low/medium/high/critical
    "confidence": 0.85,
    "probability": 0.72,
    "time_horizon": 6,  # hours
    "details": {...}
}
```

---

#### **Hurricane Predictor** (`hurricane_predictor.py`)
**Location:** `backend/app/models/hurricane_predictor.py`

**Algorithm:** CNN (for satellite imagery) + Decision Tree (for path)

**Features:**
- Wind speed & direction
- Atmospheric pressure
- Sea surface temperature
- Satellite imagery analysis
- Historical hurricane paths

**Unique Capabilities:**
- Real-time hurricane tracking
- Path prediction
- Intensity forecasting

---

#### **Earthquake Predictor** (`earthquake_predictor.py`)
**Location:** `backend/app/models/earthquake_predictor.py`

**Algorithm:** Ensemble (Random Forest + SVM + KNN)

**Features:**
- Ground acceleration
- Seismic magnitude
- P-wave/S-wave velocity
- Geological fault data
- Historical seismic activity

**Ensemble Voting:**
- Combines predictions from 3 models
- Weighted by model confidence
- Reduces false positives

---

#### **Fire Predictor** (`fire_predictor.py`)
**Location:** `backend/app/models/fire_predictor.py`

**Algorithm:** FireNet CNN + Random Forest

**Features:**
- Thermal signature
- Smoke density
- Vegetation moisture
- Temperature
- Wind conditions
- Thermal imagery

**Detection Types:**
- Wildfire detection
- Urban fire detection
- Early smoke detection

---

### 4. **Core Services** (`backend/app/services/`)

#### **Disaster Prediction Engine**
**Location:** `backend/app/services/disaster_prediction_engine.py`

**Purpose:** Coordinates all AI models and combines predictions

**Key Classes:**

**SensorData:**
```python
@dataclass
class SensorData:
    latitude: float
    longitude: float
    temperature: Optional[float]
    # ... all sensor fields
```

**PredictionResult:**
```python
@dataclass
class PredictionResult:
    disaster_type: str
    risk_level: str
    confidence: float
    probability: float
    location: Dict[str, float]
    time_horizon: int
    details: Dict[str, Any]
```

**FusionEngine:**
- Combines predictions from multiple models
- Uses ensemble voting
- Confidence-weighted averaging
- Identifies priority threats

**DisasterPredictionEngine:**
```python
async def predict_all(sensor_data: SensorData):
    # Run all models in parallel
    # Combine results using FusionEngine
    # Return fused prediction
```

---

#### **Notification Service**
**Location:** `backend/app/services/notification_service.py`

**Features:**
- Email alerts (HTML formatted)
- SMS alerts (Twilio)
- Multi-provider support
- User preference management
- Quiet hours support

**Configuration:**
```env
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=app-password
TWILIO_ACCOUNT_SID=...
TWILIO_AUTH_TOKEN=...
```

---

#### **Location Services**
**Location:** `backend/app/services/location_services.py`

**Features:**
- GPS tracking
- Location prediction (trajectory-based)
- Reverse geocoding
- Nearest hospital/shelter finder
- Safe zone identification

---

#### **Offline Communication**
**Location:** `backend/app/services/offline_communication.py`

**Features:**
- Bluetooth mesh network
- Wi-Fi Direct groups
- Emergency broadcasting
- Device discovery
- Message relay (up to 10 hops)

---

## 🎨 Frontend Architecture

### 1. **Main Application** (`frontend/src/App.tsx`)

**Location:** `frontend/src/App.tsx`

**Purpose:** Root component with routing and theme management

**Key Features:**
- React Router for navigation
- Material-UI theming (light/dark mode)
- Lazy loading for performance
- Google Maps context
- Admin authentication context

**Routes:**
```tsx
/ → Dashboard
/map → ModernPredictionMap
/predictions → Predictions (AI analytics)
/emergency → EmergencyServices
/analytics → DataAnalytics
/safety → SafetyPage
/safety-dashboard → SafetyDashboard
/settings → Settings
/admin-login → AdminLogin
/admin-dashboard → AdminDashboard (protected)
```

**Theme Context:**
```tsx
export const ThemeModeContext = createContext({
  mode: 'light' | 'dark',
  toggleTheme: () => {},
});
```

---

### 2. **Pages** (`frontend/src/pages/`)

#### **Dashboard.tsx** - Home Page
**Location:** `frontend/src/pages/Dashboard.tsx`

**Features:**
- Overview cards (active disasters, predictions, users)
- Recent activity feed
- Quick action buttons
- System health metrics
- Real-time updates

**API Calls:**
- `GET /api/v1/health` - System status
- `POST /api/v1/predict/all` - Get predictions
- `GET /api/v1/emergency/alerts` - Active alerts

---

#### **ModernPredictionMap.tsx** - Interactive Map
**Location:** `frontend/src/pages/ModernPredictionMap.tsx`

**Features:**
- Google Maps integration
- Real-time disaster markers
- Heat maps for risk zones
- Shelter locations
- Route visualization
- User location tracking

**Map Layers:**
- Disaster markers (color-coded by severity)
- Risk heat map overlay
- Shelter pins
- Safe zones (green polygons)
- Evacuation routes

---

#### **Predictions.tsx** - AI Analytics
**Location:** `frontend/src/pages/Predictions.tsx`

**Features:**
- Historical data analysis
- Risk score calculation (0-100%)
- Trend analysis (increasing/decreasing/stable)
- Interactive charts (Chart.js)
- Personalized safety recommendations
- No login required

**Data Flow:**
```
User enters location → API call to /api/v1/disaster-data/ 
→ Filter by location → Calculate risk scores 
→ Generate trends → Display charts
```

---

#### **AdminDashboard.tsx** - Data Management
**Location:** `frontend/src/pages/AdminDashboard.tsx`

**Features:**
- CRUD operations for disaster records
- Data table with search/filter
- Create/Edit forms
- Real-time data sync
- CSV export
- Protected route (requires login)

**Protected Route:**
```tsx
<Route 
  path="/admin-dashboard" 
  element={
    <ProtectedRoute>
      <AdminDashboard />
    </ProtectedRoute>
  } 
/>
```

---

#### **Settings.tsx** - Configuration
**Location:** `frontend/src/pages/Settings.tsx`

**Features:**
- User profile
- Notification preferences (email/SMS)
- Contact information management
- Test notification sending
- Theme toggle
- Language selection

**Tabs:**
1. Profile - User info
2. Notifications - Email/SMS settings
3. Preferences - App settings
4. About - System info

---

### 3. **Components** (`frontend/src/components/`)

#### **Navbar.tsx** - Top Navigation
**Features:**
- Logo and title
- Navigation links
- Theme toggle
- Admin login button
- User profile dropdown

#### **Sidebar.tsx** - Side Menu
**Features:**
- Collapsible menu
- Icon navigation
- Active route highlighting
- Quick access to all pages

#### **SOSButton.tsx** - Emergency Button
**Features:**
- Fixed position (bottom-right)
- Press-and-hold activation (3 seconds)
- Emergency broadcast
- Location sharing
- Quick dial to 911

---

### 4. **Services** (`frontend/src/services/`)

#### **api.ts** - API Client
**Location:** `frontend/src/services/api.ts`

**Configuration:**
```typescript
const api = axios.create({
  baseURL: 'http://localhost:8000/api/v1',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
});

// Request interceptor (add JWT token)
api.interceptors.request.use(config => {
  const token = localStorage.getItem('adminToken');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});
```

**API Methods:**
- `api.get(url, params)`
- `api.post(url, data)`
- `api.put(url, data)`
- `api.delete(url)`

---

## 🔄 Code Flow

### **Disaster Prediction Flow**

```
┌─────────────────┐
│  User Opens Map │
└────────┬────────┘
         │
         ▼
┌─────────────────────────┐
│ Frontend: Map Component │
│ - Get user location     │
│ - Display map           │
└────────┬────────────────┘
         │
         │ API Request
         ▼
┌──────────────────────────────────┐
│ Backend: POST /api/v1/predict/all│
│ - Receive location data           │
└────────┬─────────────────────────┘
         │
         ▼
┌─────────────────────────────┐
│ predictions.py              │
│ - Validate request          │
│ - Initialize predictors     │
└────────┬────────────────────┘
         │
         ▼
┌────────────────────────────────┐
│ FloodPredictor.predict()       │
│ HurricanePredictor.predict()   │
│ EarthquakePredictor.predict()  │
│ FirePredictor.predict()        │
│ (Run in parallel)              │
└────────┬───────────────────────┘
         │
         ▼
┌───────────────────────────┐
│ FusionEngine              │
│ - Combine predictions     │
│ - Calculate overall risk  │
│ - Identify priority threat│
└────────┬──────────────────┘
         │
         │ JSON Response
         ▼
┌─────────────────────────┐
│ Frontend: Map Component │
│ - Display markers       │
│ - Show risk heat map    │
│ - Display alerts        │
└─────────────────────────┘
```

---

### **Admin Data Management Flow**

```
┌──────────────────┐
│ Admin Login Page │
└────────┬─────────┘
         │
         │ POST /api/v1/auth/login
         ▼
┌─────────────────────────┐
│ auth.py                 │
│ - Validate credentials  │
│ - Generate JWT token    │
└────────┬────────────────┘
         │
         │ Return JWT
         ▼
┌──────────────────────────┐
│ Frontend: Store token in │
│ localStorage             │
└────────┬─────────────────┘
         │
         │ Navigate to Admin Dashboard
         ▼
┌────────────────────────────┐
│ AdminDashboard Component   │
│ - GET /api/v1/disaster-data│
└────────┬───────────────────┘
         │
         ▼
┌─────────────────────────────┐
│ data_management.py          │
│ - Verify JWT token          │
│ - Query database            │
│ - Return disaster records   │
└────────┬────────────────────┘
         │
         │ JSON Response
         ▼
┌──────────────────────────┐
│ Frontend: Display table  │
│ - CRUD operations        │
│ - Real-time sync         │
└──────────────────────────┘
```

---

### **Notification Alert Flow**

```
┌────────────────────────────┐
│ Disaster Detected (AI)     │
│ OR                         │
│ User Triggers Alert        │
└────────┬───────────────────┘
         │
         ▼
┌──────────────────────────────────┐
│ notification_service.py          │
│ - Load user contacts from DB     │
│ - Filter by severity threshold   │
└────────┬─────────────────────────┘
         │
         ├──────────┬─────────────┐
         │          │             │
         ▼          ▼             ▼
  ┌──────────┐ ┌────────┐  ┌──────────┐
  │ Email    │ │ SMS    │  │ Push     │
  │ (SMTP)   │ │(Twilio)│  │ Notif.   │
  └──────────┘ └────────┘  └──────────┘
         │          │             │
         └──────────┴─────────────┘
                    │
                    ▼
         ┌──────────────────┐
         │ Users Notified   │
         └──────────────────┘
```

---

## 🗄️ Database & Data Models

### **SQLAlchemy Models**

**Location:** `backend/app/database/database.py`

**Configuration:**
```python
SQLALCHEMY_DATABASE_URL = "sqlite:///./disaster_data.db"
# Or PostgreSQL for production:
# SQLALCHEMY_DATABASE_URL = "postgresql://user:pass@localhost/disaster_db"

engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()
```

---

### **Data Models**

#### **User Model** (`backend/app/models/user.py`)
```python
class User(Base):
    __tablename__ = "users"
    
    id: int
    username: str
    email: str
    hashed_password: str
    is_admin: bool
    created_at: datetime
```

#### **DisasterRecord Model** (`backend/app/models/data_management.py`)
```python
class DisasterRecord(Base):
    __tablename__ = "disaster_records"
    
    id: int
    disaster_type: str  # flood, hurricane, earthquake, fire
    location: str
    latitude: float
    longitude: float
    severity: str  # low, medium, high, critical
    date_occurred: datetime
    affected_area: float
    casualties: int
    description: str
    created_at: datetime
```

---

## 🔑 Key Environment Variables

**Location:** `backend/.env`

```env
# Backend Configuration
FASTAPI_HOST=0.0.0.0
FASTAPI_PORT=8000
DEBUG=False

# Database
DATABASE_URL=sqlite:///./disaster_data.db

# Google Maps
VITE_GOOGLE_MAPS_API_KEY=your_api_key

# Email (Notifications)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
FROM_EMAIL=your-email@gmail.com
FROM_NAME=AI Disaster Alert

# SMS (Twilio)
TWILIO_ACCOUNT_SID=your_sid
TWILIO_AUTH_TOKEN=your_token
TWILIO_PHONE_NUMBER=+1234567890

# Security
SECRET_KEY=your-secret-key
JWT_SECRET_KEY=your-jwt-secret
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

---

## 🚀 Startup Sequence

### **Backend Startup:**
1. Load `.env` variables
2. Configure logging
3. Initialize FastAPI app
4. Add middleware (CORS, GZip, etc.)
5. Include API routers
6. Start uvicorn server (port 8000)
7. AI models load lazily on first request

### **Frontend Startup:**
1. Run Vite dev server (port 3000/5173)
2. Load React app
3. Initialize contexts (Theme, Admin, Maps)
4. Lazy load page components
5. Connect to backend API (localhost:8000)

---

## 📊 Performance Optimizations

### **Backend:**
- Lazy loading of AI models (only when needed)
- Parallel prediction execution (asyncio)
- GZip compression (70% size reduction)
- Response caching (60s for GET requests)
- Connection pooling for database

### **Frontend:**
- Code splitting (lazy loading routes)
- Component memoization (React.memo)
- Debounced API calls
- Optimized re-renders
- CDN for static assets

---

## 🛡️ Security Measures

1. **JWT Authentication** - Token-based admin access
2. **CORS Configuration** - Restricted origins
3. **Input Validation** - Pydantic models
4. **SQL Injection Prevention** - ORM parameterized queries
5. **XSS Protection** - React sanitization
6. **HTTPS** - Production SSL/TLS
7. **Rate Limiting** - Prevent API abuse
8. **Password Hashing** - bcrypt

---

## 📝 Summary

This project is a **full-stack disaster prediction system** with:

**Backend (Python/FastAPI):**
- 17 API route files in `backend/app/api/`
- 4 AI prediction models in `backend/app/models/`
- 13 service layers in `backend/app/services/`
- Main entry: `backend/main.py`

**Frontend (React/TypeScript):**
- 13 main pages in `frontend/src/pages/`
- 5+ reusable components in `frontend/src/components/`
- API service layer in `frontend/src/services/`
- Main entry: `frontend/src/main.tsx` → `App.tsx`

**Data Flow:**
User → Frontend (React) → API (FastAPI) → AI Models/Services → Database → Response → UI Update

**Key Features:**
- Real-time disaster predictions (4 types)
- Emergency services integration
- Admin data management (CRUD)
- Email/SMS notifications
- Interactive map with routing
- Offline mesh communication
- AI model training interface

---

**Total Files:** 100+ files across backend and frontend
**Code Lines:** ~50,000+ lines of code
**APIs:** 50+ REST endpoints
**Technologies:** 20+ libraries and frameworks

---

*Generated on: November 6, 2024*
*Last Updated: Project Version 1.2.0*
