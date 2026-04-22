"""
Model Predictions API - Use trained AI models to make disaster predictions
Predictions are stored and displayed to users
"""

from fastapi import APIRouter, HTTPException
from typing import Optional, List, Dict, Any
from pydantic import BaseModel
from datetime import datetime, timedelta
import logging
import json
import os

router = APIRouter(prefix="/model-predictions", tags=["Model Predictions"])
logger = logging.getLogger(__name__)

# Storage for predictions (in production, use database)
PREDICTIONS_FILE = "ai_models/user_predictions.json"


class PredictionRequest(BaseModel):
    model_id: str
    location: Dict[str, Any]  # {latitude, longitude, name}
    weather_data: Optional[Dict[str, Any]] = None
    historical_data: Optional[Dict[str, Any]] = None


class PredictionResponse(BaseModel):
    prediction_id: str
    disaster_type: str
    risk_level: str  # low, moderate, high, critical
    confidence: float
    probability: float
    predicted_date: Optional[str] = None
    location: Dict[str, Any]
    details: Dict[str, Any]
    recommendations: List[str]
    created_at: str


def load_predictions() -> List[Dict]:
    """Load predictions from file"""
    if os.path.exists(PREDICTIONS_FILE):
        try:
            with open(PREDICTIONS_FILE, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading predictions: {e}")
            return []
    return []


def save_predictions(predictions: List[Dict]):
    """Save predictions to file"""
    try:
        os.makedirs(os.path.dirname(PREDICTIONS_FILE), exist_ok=True)
        with open(PREDICTIONS_FILE, 'w') as f:
            json.dump(predictions, f, indent=2)
    except Exception as e:
        logger.error(f"Error saving predictions: {e}")


@router.post("/predict")
async def make_prediction(request: PredictionRequest):
    """
    Make a disaster prediction using a trained model
    The prediction will be visible to users in their area
    """
    try:
        # Import AI training service to get model info
        from ..services.ai_training_service import AITrainingService
        from ..models import SensorData
        from ..models.flood_predictor import FloodPredictor
        from ..models.hurricane_predictor import HurricanePredictor
        from ..models.earthquake_predictor import EarthquakePredictor
        from ..models.fire_predictor import FirePredictor

        service = AITrainingService()
        model_info = await service.get_model_info(request.model_id)

        if not model_info:
            raise HTTPException(status_code=404, detail="Model not found")

        if not (model_info.get("deployed") or model_info.get("is_deployed")):
            raise HTTPException(status_code=400, detail="Model is not deployed")

        # Build SensorData from request
        lat = float(request.location.get("latitude") or request.location.get("lat") or 0.0)
        lon = float(request.location.get("longitude") or request.location.get("lng") or 0.0)
        wd = request.weather_data or {}
        sensor = SensorData(
            latitude=lat,
            longitude=lon,
            temperature=wd.get("temperature"),
            humidity=wd.get("humidity"),
            pressure=wd.get("pressure"),
            wind_speed=wd.get("wind_speed"),
            wind_direction=wd.get("wind_direction"),
            precipitation=wd.get("precipitation"),
            water_level=wd.get("water_level"),
            soil_moisture=wd.get("soil_moisture"),
            ground_acceleration=wd.get("ground_acceleration"),
            seismic_magnitude=wd.get("seismic_magnitude"),
        )

        # Select predictor by disaster type
        disaster_type = (model_info.get("disaster_type") or "").lower().strip()
        predictor = None
        if disaster_type in ["flood"]:
            predictor = FloodPredictor()
            await predictor.initialize()
            pr = await predictor.predict(sensor)
        elif disaster_type in ["hurricane", "cyclone", "storm", "typhoon"]:
            predictor = HurricanePredictor()
            await predictor.initialize()
            pr = await predictor.predict(sensor)
        elif disaster_type in ["earthquake"]:
            predictor = EarthquakePredictor()
            await predictor.initialize()
            pr = await predictor.predict(sensor)
        elif disaster_type in ["wildfire", "fire"]:
            predictor = FirePredictor()
            await predictor.initialize()
            pr = await predictor.predict(sensor)
        else:
            raise HTTPException(status_code=400, detail=f"Unsupported disaster type: {disaster_type}")

        # Generate prediction ID
        import uuid
        prediction_id = str(uuid.uuid4())

        risk_level = pr.risk_level
        confidence = float(pr.confidence)
        probability = float(pr.probability)

        # Create prediction object
        prediction = {
            "prediction_id": prediction_id,
            "model_id": request.model_id,
            "model_type": model_info.get("model_type"),
            "disaster_type": pr.disaster_type,
            "risk_level": risk_level,
            "confidence": round(confidence, 4),
            "probability": round(probability, 4),
            "predicted_date": None,
            "location": request.location,
            "weather_data": request.weather_data,
            "details": pr.details,
            "recommendations": generate_recommendations(pr.disaster_type, risk_level),
            "created_at": datetime.utcnow().isoformat(),
            "expires_at": (datetime.utcnow() + timedelta(hours=24)).isoformat(),
        }

        # Save prediction
        predictions = load_predictions()
        predictions.append(prediction)
        if len(predictions) > 1000:
            predictions = predictions[-1000:]
        save_predictions(predictions)

        logger.info(f"Prediction created: {prediction_id} for {pr.disaster_type} at {request.location.get('name')}")
        return prediction

    except FileNotFoundError as e:
        # Model artifact missing -> service unavailable for real inference
        raise HTTPException(status_code=503, detail=str(e))
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error making prediction: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/predictions")
async def get_predictions(
    location: Optional[str] = None,
    disaster_type: Optional[str] = None,
    risk_level: Optional[str] = None,
    limit: int = 100
):
    """
    Get predictions for users
    Can filter by location, disaster type, or risk level
    """
    try:
        predictions = load_predictions()
        
        # Filter expired predictions
        current_time = datetime.utcnow()
        predictions = [
            p for p in predictions
            if datetime.fromisoformat(p["expires_at"]) > current_time
        ]
        
        # Apply filters
        if location:
            predictions = [
                p for p in predictions
                if location.lower() in p["location"].get("name", "").lower()
            ]
        
        if disaster_type:
            predictions = [p for p in predictions if p["disaster_type"] == disaster_type]
        
        if risk_level:
            predictions = [p for p in predictions if p["risk_level"] == risk_level]
        
        # Sort by risk level and creation date
        risk_priority = {"critical": 4, "high": 3, "moderate": 2, "low": 1}
        predictions.sort(
            key=lambda p: (
                risk_priority.get(p["risk_level"], 0),
                p["created_at"]
            ),
            reverse=True
        )
        
        return {
            "predictions": predictions[:limit],
            "total": len(predictions),
            "active_threats": len([p for p in predictions if p["risk_level"] in ["high", "critical"]]),
        }
        
    except Exception as e:
        logger.error(f"Error getting predictions: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/predictions/{prediction_id}")
async def get_prediction_details(prediction_id: str):
    """Get detailed information about a specific prediction"""
    try:
        predictions = load_predictions()
        prediction = next((p for p in predictions if p["prediction_id"] == prediction_id), None)
        
        if not prediction:
            raise HTTPException(status_code=404, detail="Prediction not found")
        
        return prediction
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting prediction details: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/predictions/{prediction_id}")
async def delete_prediction(prediction_id: str):
    """Delete a prediction (admin only)"""
    try:
        predictions = load_predictions()
        predictions = [p for p in predictions if p["prediction_id"] != prediction_id]
        save_predictions(predictions)
        
        return {"message": "Prediction deleted successfully"}
        
    except Exception as e:
        logger.error(f"Error deleting prediction: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/statistics")
async def get_prediction_statistics():
    """Get prediction statistics for admin dashboard"""
    try:
        predictions = load_predictions()
        
        # Filter expired predictions
        current_time = datetime.utcnow()
        active_predictions = [
            p for p in predictions
            if datetime.fromisoformat(p["expires_at"]) > current_time
        ]
        
        # Calculate statistics
        by_disaster = {}
        by_risk = {}
        by_location = {}
        
        for p in active_predictions:
            # By disaster type
            disaster = p["disaster_type"]
            by_disaster[disaster] = by_disaster.get(disaster, 0) + 1
            
            # By risk level
            risk = p["risk_level"]
            by_risk[risk] = by_risk.get(risk, 0) + 1
            
            # By location
            location = p["location"].get("name", "Unknown")
            by_location[location] = by_location.get(location, 0) + 1
        
        return {
            "total_predictions": len(active_predictions),
            "by_disaster_type": by_disaster,
            "by_risk_level": by_risk,
            "by_location": by_location,
            "critical_alerts": len([p for p in active_predictions if p["risk_level"] == "critical"]),
            "high_risk_alerts": len([p for p in active_predictions if p["risk_level"] == "high"]),
        }
        
    except Exception as e:
        logger.error(f"Error getting statistics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


def generate_recommendations(disaster_type: str, risk_level: str) -> List[str]:
    """Generate safety recommendations based on disaster type and risk level"""
    base_recommendations = {
        "cyclone": [
            "Secure outdoor furniture and loose objects",
            "Stock up on emergency supplies (water, food, batteries)",
            "Charge all electronic devices",
            "Know your evacuation routes",
            "Stay informed through official weather updates",
        ],
        "flood": [
            "Move valuables to higher ground",
            "Prepare sandbags if available",
            "Clear drainage systems around your property",
            "Prepare an evacuation kit",
            "Monitor local river levels and weather alerts",
        ],
        "wildfire": [
            "Create defensible space around your home",
            "Prepare go-bags with essentials",
            "Know multiple evacuation routes",
            "Monitor air quality and smoke conditions",
            "Have N95 masks ready for smoke protection",
        ],
        "earthquake": [
            "Secure heavy furniture and appliances",
            "Identify safe spots in each room (under tables, doorways)",
            "Prepare emergency kit with supplies",
            "Practice 'Drop, Cover, Hold On' drills",
            "Turn off gas if you smell leaks after shaking",
        ],
    }
    
    recommendations = base_recommendations.get(disaster_type, [
        "Stay informed through official channels",
        "Prepare an emergency kit",
        "Have an evacuation plan ready",
    ])
    
    if risk_level in ["high", "critical"]:
        recommendations.insert(0, "⚠️ URGENT: Consider evacuation to safer location")
        recommendations.insert(1, "Alert family members and neighbors")
    
    return recommendations


def get_analyzed_factors(disaster_type: str, weather_data: Optional[Dict]) -> List[str]:
    """Get list of factors analyzed for the prediction"""
    base_factors = {
        "cyclone": ["Wind speed", "Atmospheric pressure", "Sea surface temperature", "Wind shear"],
        "flood": ["Rainfall amount", "River levels", "Soil saturation", "Topography"],
        "wildfire": ["Temperature", "Humidity", "Wind speed", "Vegetation dryness"],
        "earthquake": ["Seismic activity", "Tectonic plate movement", "Historical patterns"],
    }
    
    factors = base_factors.get(disaster_type, ["Historical data", "Environmental conditions"])
    
    if weather_data:
        factors.append("Real-time weather data")
    
    return factors
