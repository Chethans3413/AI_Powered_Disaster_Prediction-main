"""
Data management models for historical disaster data
"""
from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class DisasterType(str, Enum):
    """Types of disasters"""
    FLOOD = "flood"
    HURRICANE = "hurricane"
    EARTHQUAKE = "earthquake"
    FIRE = "fire"
    TORNADO = "tornado"
    TSUNAMI = "tsunami"
    DROUGHT = "drought"
    OTHER = "other"


class SeverityLevel(str, Enum):
    """Severity levels"""
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"


class HistoricalDisasterData(BaseModel):
    """Historical disaster data entry"""
    id: Optional[str] = None
    disaster_type: DisasterType
    date: datetime
    location: str
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    severity: SeverityLevel
    casualties: Optional[int] = Field(None, ge=0)
    injuries: Optional[int] = Field(None, ge=0)
    affected_population: Optional[int] = Field(None, ge=0)
    economic_loss: Optional[float] = Field(None, ge=0)  # in USD
    description: Optional[str] = None
    source: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class DisasterDataCreate(BaseModel):
    """Model for creating new disaster data"""
    disaster_type: DisasterType
    date: datetime
    location: str
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    severity: SeverityLevel
    casualties: Optional[int] = Field(None, ge=0)
    injuries: Optional[int] = Field(None, ge=0)
    affected_population: Optional[int] = Field(None, ge=0)
    economic_loss: Optional[float] = Field(None, ge=0)
    description: Optional[str] = None
    source: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class DisasterDataUpdate(BaseModel):
    """Model for updating disaster data"""
    disaster_type: Optional[DisasterType] = None
    date: Optional[datetime] = None
    location: Optional[str] = None
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    severity: Optional[SeverityLevel] = None
    casualties: Optional[int] = Field(None, ge=0)
    injuries: Optional[int] = Field(None, ge=0)
    affected_population: Optional[int] = Field(None, ge=0)
    economic_loss: Optional[float] = Field(None, ge=0)
    description: Optional[str] = None
    source: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class DisasterStatistics(BaseModel):
    """Statistics about disasters"""
    total_disasters: int
    by_type: Dict[str, int]
    by_severity: Dict[str, int]
    total_casualties: int
    total_injuries: int
    total_affected: int
    total_economic_loss: float
    time_range: Dict[str, datetime]


class PredictionAnalytics(BaseModel):
    """Prediction analytics based on historical data"""
    disaster_type: DisasterType
    risk_score: float = Field(..., ge=0, le=100)
    predicted_severity: SeverityLevel
    confidence: float = Field(..., ge=0, le=1)
    historical_frequency: int
    last_occurrence: Optional[datetime] = None
    factors: List[str]
    recommendations: List[str]
    trend: str  # increasing, decreasing, stable
