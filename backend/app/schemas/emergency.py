"""
Emergency & Safety Schemas
---------------------------
Pydantic models for /api/v1/emergency and /api/v1/safety endpoints.
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


# ── Emergency Resource Schemas ────────────────────────────────────────────────

class EmergencyResourceBase(BaseModel):
    name: str = Field(..., min_length=1)
    resource_type: str = Field(..., description="shelter | hospital | fire_station | police | evacuation_point")
    address: Optional[str] = None
    lat: float = Field(..., ge=-90, le=90)
    lon: float = Field(..., ge=-180, le=180)
    phone: Optional[str] = None
    capacity: Optional[int] = None
    is_active: bool = True
    notes: Optional[str] = None


class EmergencyResourceCreate(EmergencyResourceBase):
    pass


class EmergencyResourceUpdate(BaseModel):
    name: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    capacity: Optional[int] = None
    is_active: Optional[bool] = None
    notes: Optional[str] = None


class EmergencyResourceResponse(EmergencyResourceBase):
    resource_id: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    distance_km: Optional[float] = None  # populated when querying near a location


class EmergencyResourceListResponse(BaseModel):
    resources: List[EmergencyResourceResponse]
    total: int


# ── Safe Route Schemas ────────────────────────────────────────────────────────

class RouteRequest(BaseModel):
    origin_lat: float = Field(..., ge=-90, le=90)
    origin_lon: float = Field(..., ge=-180, le=180)
    disaster_type: Optional[str] = None
    max_results: int = Field(default=3, ge=1, le=10)


class SafeRouteStep(BaseModel):
    instruction: str
    distance_m: float
    duration_s: float
    lat: float
    lon: float


class SafeRouteResponse(BaseModel):
    route_id: str
    name: str
    destination_name: str
    destination_lat: float
    destination_lon: float
    total_distance_km: float
    estimated_time_minutes: int
    safety_score: float = Field(ge=0.0, le=1.0)
    steps: List[SafeRouteStep] = []
    avoids_hazards: List[str] = []


# ── SOS / Incident Schemas ────────────────────────────────────────────────────

class SOSRequest(BaseModel):
    lat: float = Field(..., ge=-90, le=90)
    lon: float = Field(..., ge=-180, le=180)
    incident_type: str = Field(default="general_emergency")
    message: Optional[str] = None
    contact_name: Optional[str] = None
    contact_phone: Optional[str] = None


class SOSResponse(BaseModel):
    sos_id: str
    status: str = "dispatched"
    nearest_resources: List[EmergencyResourceResponse] = []
    message: str
    created_at: datetime = Field(default_factory=datetime.utcnow)


# ── Safety Tip Schemas ────────────────────────────────────────────────────────

class SafetyTipResponse(BaseModel):
    tip_id: str
    disaster_type: str
    title: str
    content: str
    priority: int = 1  # 1 = highest
    icon: Optional[str] = None
