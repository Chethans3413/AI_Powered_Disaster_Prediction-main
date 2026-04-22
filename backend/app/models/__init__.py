"""
ML Predictor Classes  (backend/app/models/)
--------------------------------------------
This package contains the ML predictor classes for each disaster type:
  - FloodPredictor     → flood_predictor.py   (RandomForest + SFS)
  - HurricanePredictor → hurricane_predictor.py (Decision Tree)
  - EarthquakePredictor→ earthquake_predictor.py (Random Forest)
  - FirePredictor      → fire_predictor.py   (Random Forest)

NOTE: This is NOT the SQLAlchemy ORM layer.
For database ORM models, see: backend/app/database/models.py
For Pydantic API schemas, see: backend/app/schemas/
"""

import numpy as np
from dataclasses import dataclass
from typing import Dict, Any, Optional
from datetime import datetime

@dataclass
class PredictionResult:
    """Standardized prediction result structure"""
    disaster_type: str
    risk_level: str  # "low", "medium", "high", "critical"
    confidence: float  # 0.0 to 1.0
    probability: float  # 0.0 to 1.0
    location: Dict[str, float]  # {"lat": float, "lng": float}
    time_horizon: int  # hours until predicted event
    details: Dict[str, Any]
    timestamp: datetime

@dataclass
class SensorData:
    """Unified sensor data structure for all disaster types"""
    # Location
    latitude: float
    longitude: float
    
    # Weather data
    temperature: Optional[float] = None
    humidity: Optional[float] = None
    pressure: Optional[float] = None
    wind_speed: Optional[float] = None
    wind_direction: Optional[float] = None
    precipitation: Optional[float] = None
    
    # Seismic data
    ground_acceleration: Optional[float] = None
    seismic_magnitude: Optional[float] = None
    p_wave_velocity: Optional[float] = None
    s_wave_velocity: Optional[float] = None
    
    # Hydrological data
    water_level: Optional[float] = None
    soil_moisture: Optional[float] = None
    flow_rate: Optional[float] = None
    
    # Fire detection data
    thermal_signature: Optional[float] = None
    smoke_density: Optional[float] = None
    vegetation_moisture: Optional[float] = None
    
    # Satellite/imagery data
    satellite_image: Optional[np.ndarray] = None
    thermal_image: Optional[np.ndarray] = None
    
    timestamp: Optional[datetime] = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.utcnow()

# Export the classes
__all__ = ['PredictionResult', 'SensorData']
