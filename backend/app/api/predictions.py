"""
Prediction API Endpoints
Main API routes for disaster predictions
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional, List
from datetime import datetime
import logging

# Import the shared models and predictors
from ..models import SensorData, PredictionResult
from ..models.flood_predictor import FloodPredictor
from ..models.hurricane_predictor import HurricanePredictor
from ..models.earthquake_predictor import EarthquakePredictor
from ..models.fire_predictor import FirePredictor

router = APIRouter()
logger = logging.getLogger(__name__)

# Pydantic models for API
class SensorDataRequest(BaseModel):
    """Request model for sensor data"""
    latitude: float = Field(..., ge=-90, le=90, description="Latitude coordinate")
    longitude: float = Field(..., ge=-180, le=180, description="Longitude coordinate")
    
    # Weather data (optional)
    temperature: Optional[float] = Field(None, description="Temperature in Celsius")
    humidity: Optional[float] = Field(None, ge=0, le=100, description="Humidity percentage")
    pressure: Optional[float] = Field(None, description="Atmospheric pressure in hPa")
    wind_speed: Optional[float] = Field(None, ge=0, description="Wind speed in m/s")
    wind_direction: Optional[float] = Field(None, ge=0, le=360, description="Wind direction in degrees")
    precipitation: Optional[float] = Field(None, ge=0, description="Precipitation in mm/hour")
    
    # Seismic data (optional)
    ground_acceleration: Optional[float] = Field(None, description="Ground acceleration in g")
    seismic_magnitude: Optional[float] = Field(None, description="Seismic magnitude")
    p_wave_velocity: Optional[float] = Field(None, description="P-wave velocity in km/s")
    s_wave_velocity: Optional[float] = Field(None, description="S-wave velocity in km/s")
    
    # Hydrological data (optional)
    water_level: Optional[float] = Field(None, description="Water level in meters")
    soil_moisture: Optional[float] = Field(None, ge=0, le=100, description="Soil moisture percentage")
    flow_rate: Optional[float] = Field(None, description="Water flow rate in m³/s")
    
    # Fire detection data (optional)
    thermal_signature: Optional[float] = Field(None, description="Thermal signature intensity")
    smoke_density: Optional[float] = Field(None, description="Smoke density measurement")
    vegetation_moisture: Optional[float] = Field(None, description="Vegetation moisture content")

class PredictionResponse(BaseModel):
    """Response model for predictions"""
    disaster_type: str
    risk_level: str
    confidence: float
    probability: float
    location: Dict[str, float]
    time_horizon: int
    details: Dict[str, Any]
    timestamp: datetime
    processing_time_ms: Optional[float] = None

class CombinedPredictionResponse(BaseModel):
    """Response model for combined predictions"""
    overall_risk: str
    active_threats: List[str]
    priority_threat: Optional[str]
    confidence: float
    details: Dict[str, Any]
    timestamp: datetime
    processing_time_ms: float

# Initialize predictors (lazy loading)
flood_predictor = None
hurricane_predictor = None
earthquake_predictor = None
fire_predictor = None

def get_predictors():
    """Get predictors with lazy initialization"""
    global flood_predictor, hurricane_predictor, earthquake_predictor, fire_predictor
    
    if flood_predictor is None:
        print("[*] Initializing flood predictor...")
        flood_predictor = FloodPredictor()
    
    if hurricane_predictor is None:
        print("[*] Initializing hurricane predictor...")
        hurricane_predictor = HurricanePredictor()
    
    if earthquake_predictor is None:
        print("[*] Initializing earthquake predictor...")
        earthquake_predictor = EarthquakePredictor()
    
    if fire_predictor is None:
        print("[*] Initializing fire predictor...")
        fire_predictor = FirePredictor()
    
    return flood_predictor, hurricane_predictor, earthquake_predictor, fire_predictor

def convert_sensor_request_to_data(request: SensorDataRequest) -> SensorData:
    """Convert API request to SensorData object"""
    return SensorData(
        latitude=request.latitude,
        longitude=request.longitude,
        temperature=request.temperature,
        humidity=request.humidity,
        pressure=request.pressure,
        wind_speed=request.wind_speed,
        wind_direction=request.wind_direction,
        precipitation=request.precipitation,
        ground_acceleration=request.ground_acceleration,
        seismic_magnitude=request.seismic_magnitude,
        p_wave_velocity=request.p_wave_velocity,
        s_wave_velocity=request.s_wave_velocity,
        water_level=request.water_level,
        soil_moisture=request.soil_moisture,
        flow_rate=request.flow_rate,
        thermal_signature=request.thermal_signature,
        smoke_density=request.smoke_density,
        vegetation_moisture=request.vegetation_moisture
    )

@router.post("/predict/all", response_model=CombinedPredictionResponse)
async def predict_all_disasters(sensor_data: SensorDataRequest):
    """
    Get predictions for all disaster types and return fused results
    Achieves <100ms latency target through parallel processing
    """
    start_time = datetime.utcnow()
    
    try:
        # Convert request to sensor data
        sensor_data_obj = convert_sensor_request_to_data(sensor_data)
        
        # Get lazy-loaded predictors
        flood_pred, hurricane_pred, earthquake_pred, fire_pred = get_predictors()
        
        # Run all predictions in parallel
        import asyncio
        flood_task = flood_pred.predict(sensor_data_obj)
        hurricane_task = hurricane_pred.predict(sensor_data_obj)
        earthquake_task = earthquake_pred.predict(sensor_data_obj)
        fire_task = fire_pred.predict(sensor_data_obj)
        
        # Wait for all predictions
        flood_result, hurricane_result, earthquake_result, fire_result = await asyncio.gather(
            flood_task, hurricane_task, earthquake_task, fire_task
        )
        
        # Simple fusion logic (will be enhanced)
        predictions = [flood_result, hurricane_result, earthquake_result, fire_result]
        high_risk_predictions = [p for p in predictions if p.risk_level in ["high", "critical"]]
        
        if high_risk_predictions:
            # Find highest priority threat
            priority_prediction = max(high_risk_predictions, key=lambda x: x.confidence)
            overall_risk = priority_prediction.risk_level
            priority_threat = priority_prediction.disaster_type
            active_threats = [p.disaster_type for p in high_risk_predictions]
            overall_confidence = priority_prediction.confidence
        else:
            overall_risk = "low"
            priority_threat = None
            active_threats = []
            overall_confidence = sum(p.confidence for p in predictions) / len(predictions)
        
        # Calculate processing time
        processing_time = (datetime.utcnow() - start_time).total_seconds() * 1000
        
        return CombinedPredictionResponse(
            overall_risk=overall_risk,
            active_threats=active_threats,
            priority_threat=priority_threat,
            confidence=overall_confidence,
            details={
                "flood": {
                    "risk_level": flood_result.risk_level,
                    "confidence": flood_result.confidence,
                    "time_horizon": flood_result.time_horizon
                },
                "hurricane": {
                    "risk_level": hurricane_result.risk_level,
                    "confidence": hurricane_result.confidence,
                    "time_horizon": hurricane_result.time_horizon
                },
                "earthquake": {
                    "risk_level": earthquake_result.risk_level,
                    "confidence": earthquake_result.confidence,
                    "time_horizon": earthquake_result.time_horizon
                },
                "fire": {
                    "risk_level": fire_result.risk_level,
                    "confidence": fire_result.confidence,
                    "time_horizon": fire_result.time_horizon
                }
            },
            timestamp=datetime.utcnow(),
            processing_time_ms=processing_time
        )
        
    except FileNotFoundError as e:
        logger.error(f"Prediction failed (model missing): {str(e)}")
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        logger.error(f"Prediction failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")

@router.post("/predict/flood", response_model=PredictionResponse)
async def predict_flood(sensor_data: SensorDataRequest):
    """Get flood-specific prediction"""
    start_time = datetime.utcnow()
    
    try:
        sensor_data_obj = convert_sensor_request_to_data(sensor_data)
        flood_pred, _, _, _ = get_predictors()
        result = await flood_pred.predict(sensor_data_obj)
        
        processing_time = (datetime.utcnow() - start_time).total_seconds() * 1000
        
        return PredictionResponse(
            disaster_type=result.disaster_type,
            risk_level=result.risk_level,
            confidence=result.confidence,
            probability=result.probability,
            location=result.location,
            time_horizon=result.time_horizon,
            details=result.details,
            timestamp=result.timestamp,
            processing_time_ms=processing_time
        )
        
    except FileNotFoundError as e:
        logger.error(f"Flood prediction failed (model missing): {str(e)}")
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        logger.error(f"Flood prediction failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Flood prediction failed: {str(e)}")

@router.post("/predict/hurricane", response_model=PredictionResponse)
async def predict_hurricane(sensor_data: SensorDataRequest):
    """Get hurricane-specific prediction"""
    start_time = datetime.utcnow()
    
    try:
        sensor_data_obj = convert_sensor_request_to_data(sensor_data)
        _, hurricane_pred, _, _ = get_predictors()
        result = await hurricane_pred.predict(sensor_data_obj)
        
        processing_time = (datetime.utcnow() - start_time).total_seconds() * 1000
        
        return PredictionResponse(
            disaster_type=result.disaster_type,
            risk_level=result.risk_level,
            confidence=result.confidence,
            probability=result.probability,
            location=result.location,
            time_horizon=result.time_horizon,
            details=result.details,
            timestamp=result.timestamp,
            processing_time_ms=processing_time
        )
        
    except FileNotFoundError as e:
        logger.error(f"Hurricane prediction failed (model missing): {str(e)}")
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        logger.error(f"Hurricane prediction failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Hurricane prediction failed: {str(e)}")

@router.post("/predict/earthquake", response_model=PredictionResponse)
async def predict_earthquake(sensor_data: SensorDataRequest):
    """Get earthquake-specific prediction"""
    start_time = datetime.utcnow()
    
    try:
        sensor_data_obj = convert_sensor_request_to_data(sensor_data)
        _, _, earthquake_pred, _ = get_predictors()
        result = await earthquake_pred.predict(sensor_data_obj)
        
        processing_time = (datetime.utcnow() - start_time).total_seconds() * 1000
        
        return PredictionResponse(
            disaster_type=result.disaster_type,
            risk_level=result.risk_level,
            confidence=result.confidence,
            probability=result.probability,
            location=result.location,
            time_horizon=result.time_horizon,
            details=result.details,
            timestamp=result.timestamp,
            processing_time_ms=processing_time
        )
        
    except FileNotFoundError as e:
        logger.error(f"Earthquake prediction failed (model missing): {str(e)}")
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        logger.error(f"Earthquake prediction failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Earthquake prediction failed: {str(e)}")

@router.post("/predict/fire", response_model=PredictionResponse)
async def predict_fire(sensor_data: SensorDataRequest):
    """Get fire-specific prediction"""
    start_time = datetime.utcnow()
    
    try:
        sensor_data_obj = convert_sensor_request_to_data(sensor_data)
        _, _, _, fire_pred = get_predictors()
        result = await fire_pred.predict(sensor_data_obj)
        
        processing_time = (datetime.utcnow() - start_time).total_seconds() * 1000
        
        return PredictionResponse(
            disaster_type=result.disaster_type,
            risk_level=result.risk_level,
            confidence=result.confidence,
            probability=result.probability,
            location=result.location,
            time_horizon=result.time_horizon,
            details=result.details,
            timestamp=result.timestamp,
            processing_time_ms=processing_time
        )
        
    except FileNotFoundError as e:
        logger.error(f"Fire prediction failed (model missing): {str(e)}")
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        logger.error(f"Fire prediction failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Fire prediction failed: {str(e)}")

@router.get("/models/status")
async def get_models_status():
    """Get status of all AI models"""
    return {
        "models": {
            "flood": {
                "loaded": flood_predictor is not None and flood_predictor.is_loaded,
                "last_prediction": flood_predictor.last_prediction_time if flood_predictor else None
            },
            "hurricane": {
                "loaded": hurricane_predictor is not None and hurricane_predictor.is_loaded,
                "last_prediction": hurricane_predictor.last_prediction_time if hurricane_predictor else None
            },
            "earthquake": {
                "loaded": earthquake_predictor is not None and earthquake_predictor.is_loaded,
                "last_prediction": earthquake_predictor.last_prediction_time if earthquake_predictor else None
            },
            "fire": {
                "loaded": fire_predictor is not None and fire_predictor.is_loaded,
                "last_prediction": fire_predictor.last_prediction_time if fire_predictor else None
            }
        },
        "timestamp": datetime.utcnow()
    }