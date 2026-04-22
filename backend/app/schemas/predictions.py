"""
Prediction Schemas
------------------
Pydantic models for /api/v1/predictions endpoints.
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, validator


# ── Request Schemas ───────────────────────────────────────────────────────────

class SensorData(BaseModel):
    """Raw sensor/weather input for a prediction request."""
    latitude: float = Field(..., ge=-90, le=90, description="Location latitude")
    longitude: float = Field(..., ge=-180, le=180, description="Location longitude")
    temperature: float = Field(default=25.0, description="Temperature in Celsius")
    humidity: float = Field(default=60.0, ge=0, le=100, description="Relative humidity %")
    wind_speed: float = Field(default=10.0, ge=0, description="Wind speed in m/s")
    pressure: float = Field(default=1013.0, description="Atmospheric pressure in hPa")
    precipitation: float = Field(default=0.0, ge=0, description="Precipitation in mm/h")
    soil_moisture: Optional[float] = Field(default=None, description="Soil moisture %")
    river_level: Optional[float] = Field(default=None, description="River level in meters")
    seismic_activity: Optional[float] = Field(default=None, description="Seismic magnitude")


class PredictionRequest(BaseModel):
    """Request body for a manual disaster prediction."""
    disaster_type: str = Field(..., pattern="^(flood|hurricane|earthquake|fire)$",
                               description="Type of disaster to predict")
    sensor_data: SensorData
    location_name: Optional[str] = Field(default=None, description="Human-readable location name")


class BatchPredictionRequest(BaseModel):
    """Run all 4 disaster models at once for a given location."""
    sensor_data: SensorData
    location_name: Optional[str] = None


# ── Response Schemas ──────────────────────────────────────────────────────────

class PredictionResult(BaseModel):
    """Single prediction result from one model."""
    disaster_type: str
    risk_level: str  # low | medium | high | critical
    confidence: float = Field(ge=0.0, le=1.0)
    probability: float = Field(ge=0.0, le=1.0)
    predicted_at: datetime
    location_name: Optional[str] = None
    lat: Optional[float] = None
    lon: Optional[float] = None
    method: str = "ml_engine"  # ml_engine | heuristic
    details: Optional[Dict[str, Any]] = None


class PredictionResponse(BaseModel):
    """Response for a single prediction request."""
    success: bool = True
    prediction: PredictionResult
    processing_time_ms: Optional[float] = None


class BatchPredictionResponse(BaseModel):
    """Response containing predictions for all 4 disaster types."""
    success: bool = True
    predictions: List[PredictionResult]
    high_risk_count: int = 0
    critical_risk_count: int = 0
    location_name: Optional[str] = None
    predicted_at: datetime = Field(default_factory=datetime.utcnow)


class LatestPredictionsResponse(BaseModel):
    """Latest cached predictions from the PredictionAgent."""
    predictions: List[PredictionResult]
    total: int
    high_risk: int
    last_updated: Optional[datetime] = None
