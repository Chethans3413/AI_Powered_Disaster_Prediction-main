"""
Pydantic Schemas Package
--------------------------
Separates API request/response validation schemas from SQLAlchemy ORM models.

Usage:
    from backend.app.schemas import PredictionRequest, PredictionResponse
    from backend.app.schemas import TrainingJobCreate, TrainingJobResponse
    from backend.app.schemas import UserCreate, UserResponse, LoginRequest
    from backend.app.schemas import AgentStatusResponse, AgentAlert, ResponsePlan
    from backend.app.schemas import EmergencyResourceCreate, SOSRequest
"""

# Prediction schemas
from .predictions import (
    SensorData,
    PredictionRequest,
    BatchPredictionRequest,
    PredictionResult,
    PredictionResponse,
    BatchPredictionResponse,
    LatestPredictionsResponse,
)

# Training schemas
from .training import (
    TrainingJobCreate,
    TrainingJobAbortRequest,
    TrainingMetrics,
    TrainingJobResponse,
    TrainingJobListResponse,
    DatasetUploadResponse,
    ModelInfo,
    TrainingStatusResponse,
)

# User / Auth schemas
from .users import (
    LoginRequest,
    AdminLoginRequest,
    TokenResponse,
    UserCreate,
    UserUpdate,
    UserResponse,
    UserListResponse,
    EmergencyContactCreate,
    EmergencyContactResponse,
    NotificationPreferencesUpdate,
)

# Agent schemas
from .agents import (
    AgentStatusResponse,
    AllAgentsStatusResponse,
    AgentTriggerResponse,
    AgentToggleResponse,
    AgentAlert,
    AlertsListResponse,
    EvacuationRoute,
    ShelterLocation,
    ResponsePlan,
    ResponsePlansListResponse,
    AgentFeedMessage,
)

# Emergency schemas
from .emergency import (
    EmergencyResourceCreate,
    EmergencyResourceUpdate,
    EmergencyResourceResponse,
    EmergencyResourceListResponse,
    RouteRequest,
    SafeRouteResponse,
    SOSRequest,
    SOSResponse,
    SafetyTipResponse,
)

__all__ = [
    # Prediction
    "SensorData", "PredictionRequest", "BatchPredictionRequest",
    "PredictionResult", "PredictionResponse", "BatchPredictionResponse",
    "LatestPredictionsResponse",
    # Training
    "TrainingJobCreate", "TrainingJobAbortRequest", "TrainingMetrics",
    "TrainingJobResponse", "TrainingJobListResponse", "DatasetUploadResponse",
    "ModelInfo", "TrainingStatusResponse",
    # Users / Auth
    "LoginRequest", "AdminLoginRequest", "TokenResponse",
    "UserCreate", "UserUpdate", "UserResponse", "UserListResponse",
    "EmergencyContactCreate", "EmergencyContactResponse",
    "NotificationPreferencesUpdate",
    # Agents
    "AgentStatusResponse", "AllAgentsStatusResponse", "AgentTriggerResponse",
    "AgentToggleResponse", "AgentAlert", "AlertsListResponse",
    "EvacuationRoute", "ShelterLocation", "ResponsePlan",
    "ResponsePlansListResponse", "AgentFeedMessage",
    # Emergency
    "EmergencyResourceCreate", "EmergencyResourceUpdate",
    "EmergencyResourceResponse", "EmergencyResourceListResponse",
    "RouteRequest", "SafeRouteResponse", "SOSRequest", "SOSResponse",
    "SafetyTipResponse",
]

