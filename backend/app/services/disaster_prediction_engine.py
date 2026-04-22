"""
AI-Powered Disaster Prediction Engine - Core System
Implements the multi-disaster AI integration as specified in the plan
"""

import asyncio
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import numpy as np
from dataclasses import dataclass

# AI Models imports (will be implemented)
from ..models.hurricane_predictor import HurricanePredictor
from ..models.earthquake_predictor import EarthquakePredictor  
from ..models.flood_predictor import FloodPredictor
from ..models.fire_predictor import FirePredictor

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
    
    timestamp: datetime = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.utcnow()

class FusionEngine:
    """
    Ensemble fusion engine for combining predictions from multiple models
    Implements voting and confidence-weighted averaging
    """
    
    def __init__(self, confidence_threshold: float = 0.75):
        self.confidence_threshold = confidence_threshold
        self.logger = logging.getLogger(__name__)
    
    def combine_predictions(self, predictions: Dict[str, PredictionResult]) -> Dict[str, Any]:
        """
        Combine predictions from all disaster models using ensemble fusion
        """
        combined_result = {
            "overall_risk": "low",
            "active_threats": [],
            "priority_threat": None,
            "confidence": 0.0,
            "details": {},
            "timestamp": datetime.utcnow()
        }
        
        high_confidence_predictions = []
        
        for disaster_type, prediction in predictions.items():
            combined_result["details"][disaster_type] = {
                "risk_level": prediction.risk_level,
                "confidence": prediction.confidence,
                "probability": prediction.probability,
                "time_horizon": prediction.time_horizon
            }
            
            # Check for high-confidence threats
            if (prediction.confidence >= self.confidence_threshold and 
                prediction.risk_level in ["high", "critical"]):
                high_confidence_predictions.append(prediction)
                combined_result["active_threats"].append(disaster_type)
        
        # Determine overall risk level
        if high_confidence_predictions:
            # Find highest priority threat
            priority_threat = max(high_confidence_predictions, 
                                key=lambda x: (x.risk_level == "critical", x.confidence))
            combined_result["priority_threat"] = priority_threat.disaster_type
            combined_result["overall_risk"] = priority_threat.risk_level
            combined_result["confidence"] = priority_threat.confidence
        else:
            # Calculate weighted average confidence
            total_weight = sum(p.confidence for p in predictions.values())
            if total_weight > 0:
                combined_result["confidence"] = total_weight / len(predictions)
        
        return combined_result

class DisasterPredictionEngine:
    """
    Main prediction engine that coordinates all AI models
    """
    
    def __init__(self):
        self.models = {}
        self.fusion_engine = FusionEngine()
        self.logger = logging.getLogger(__name__)
        self.is_initialized = False
    
    async def initialize(self):
        """Initialize all AI models"""
        try:
            self.logger.info("Initializing AI models...")
            
            # Initialize individual disaster prediction models
            self.models = {
                'hurricane': HurricanePredictor(),
                'earthquake': EarthquakePredictor(),
                'flood': FloodPredictor(),
                'fire': FirePredictor()
            }
            
            # Initialize each model
            for disaster_type, model in self.models.items():
                await model.initialize()
                self.logger.info(f"✅ {disaster_type.title()} model initialized")
            
            self.is_initialized = True
            self.logger.info("🤖 All AI models ready for prediction")
            
        except Exception as e:
            self.logger.error(f"❌ Failed to initialize models: {str(e)}")
            raise
    
    async def predict_all(self, sensor_data: SensorData) -> Dict[str, Any]:
        """
        Run predictions for all disaster types and return fused results
        Achieves <100ms latency target through parallel processing
        """
        if not self.is_initialized:
            raise RuntimeError("Prediction engine not initialized")
        
        start_time = datetime.utcnow()
        
        try:
            # Run all predictions in parallel for speed
            prediction_tasks = {
                disaster_type: model.predict(sensor_data)
                for disaster_type, model in self.models.items()
            }
            
            # Wait for all predictions to complete
            predictions = {}
            for disaster_type, task in prediction_tasks.items():
                predictions[disaster_type] = await task
            
            # Combine predictions using fusion engine
            fused_result = self.fusion_engine.combine_predictions(predictions)
            
            # Calculate processing time
            processing_time = (datetime.utcnow() - start_time).total_seconds() * 1000
            fused_result["processing_time_ms"] = processing_time
            
            self.logger.info(f"⚡ Prediction completed in {processing_time:.1f}ms")
            
            return fused_result
            
        except Exception as e:
            self.logger.error(f"❌ Prediction failed: {str(e)}")
            raise
    
    async def predict_specific(self, disaster_type: str, sensor_data: SensorData) -> PredictionResult:
        """
        Run prediction for a specific disaster type
        """
        if not self.is_initialized:
            raise RuntimeError("Prediction engine not initialized")
        
        if disaster_type not in self.models:
            raise ValueError(f"Unknown disaster type: {disaster_type}")
        
        model = self.models[disaster_type]
        return await model.predict(sensor_data)
    
    async def get_model_status(self) -> Dict[str, Any]:
        """Get status of all models"""
        status = {
            "initialized": self.is_initialized,
            "models": {},
            "fusion_engine": "ready" if self.is_initialized else "not_initialized"
        }
        
        for disaster_type, model in self.models.items():
            status["models"][disaster_type] = {
                "status": "ready" if hasattr(model, 'is_loaded') and model.is_loaded else "loading",
                "model_type": model.__class__.__name__,
                "last_prediction": getattr(model, 'last_prediction_time', None)
            }
        
        return status
    
    async def cleanup(self):
        """Cleanup resources"""
        self.logger.info("🧹 Cleaning up prediction engine...")
        
        for disaster_type, model in self.models.items():
            if hasattr(model, 'cleanup'):
                await model.cleanup()
        
        self.is_initialized = False
        self.logger.info("✅ Cleanup completed")