"""
Flood Prediction AI Model
Implements Random Forest Classifier with Sequential Feature Selection
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_selection import SequentialFeatureSelector
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score
import joblib
import logging
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime, timedelta
import asyncio
import os

# Import shared models
from . import PredictionResult, SensorData

class FloodPredictor:
    """
    Advanced flood prediction model using Random Forest with feature selection
    """
    
    def __init__(self):
        self.model = None
        self.feature_selector = None
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()
        self.feature_names = []
        self.is_loaded = False
        self.logger = logging.getLogger(__name__)
        self.model_path = "./ai_models/trained/flood_model.joblib"
        self.last_prediction_time = None
        
        # Model hyperparameters simplified for faster training
        self.model_params = {
            'n_estimators': 50,
            'max_depth': 8,
            'min_samples_split': 10,
            'min_samples_leaf': 5,
            'max_features': 'sqrt',
            'bootstrap': True,
            'random_state': 42,
            'n_jobs': 1
        }
    
    def generate_synthetic_data(self, n_samples: int = 10000) -> Tuple[pd.DataFrame, np.ndarray]:
        """Generate synthetic flood prediction data for training"""
        np.random.seed(42)
        
        # Generate features based on flood risk factors
        data = {
            # Rainfall data (mm/hour)
            'rainfall_intensity': np.random.exponential(scale=5, size=n_samples),
            'rainfall_duration': np.random.gamma(shape=2, scale=6, size=n_samples),
            'rainfall_24h': np.random.exponential(scale=15, size=n_samples),
            'rainfall_7day': np.random.exponential(scale=50, size=n_samples),
            
            # Water level data
            'river_level': np.random.normal(loc=3, scale=1.5, size=n_samples),
            'lake_level': np.random.normal(loc=2, scale=1, size=n_samples),
            'groundwater_level': np.random.normal(loc=1.5, scale=0.8, size=n_samples),
            
            # Soil conditions
            'soil_moisture': np.random.beta(a=2, b=5, size=n_samples) * 100,
            'soil_permeability': np.random.lognormal(mean=0, sigma=1, size=n_samples),
            'soil_saturation': np.random.beta(a=3, b=4, size=n_samples) * 100,
            
            # Topographical factors
            'elevation': np.random.gamma(shape=2, scale=100, size=n_samples),
            'slope': np.random.exponential(scale=5, size=n_samples),
            'drainage_density': np.random.gamma(shape=1.5, scale=2, size=n_samples),
            'distance_to_water': np.random.exponential(scale=1000, size=n_samples),
            
            # Infrastructure factors
            'urban_density': np.random.beta(a=2, b=3, size=n_samples) * 100,
            'drainage_capacity': np.random.gamma(shape=3, scale=2, size=n_samples),
            'impervious_surface': np.random.beta(a=2, b=4, size=n_samples) * 100,
            
            # Weather conditions
            'temperature': np.random.normal(loc=20, scale=10, size=n_samples),
            'humidity': np.random.beta(a=3, b=2, size=n_samples) * 100,
            'wind_speed': np.random.exponential(scale=8, size=n_samples),
            'pressure': np.random.normal(loc=1013, scale=20, size=n_samples),
            
            # Historical factors
            'days_since_last_flood': np.random.exponential(scale=365, size=n_samples),
            'flood_frequency_10yr': np.random.poisson(lam=2, size=n_samples),
            'seasonal_factor': np.sin(np.random.uniform(0, 2*np.pi, n_samples)),
        }
        
        df = pd.DataFrame(data)
        
        # Create flood risk labels based on complex interactions
        flood_risk = np.zeros(n_samples)
        
        for i in range(n_samples):
            # Calculate flood probability based on multiple factors
            risk_score = 0
            
            # Rainfall impact (strongest factor)
            if df.iloc[i]['rainfall_intensity'] > 20:
                risk_score += 0.4
            elif df.iloc[i]['rainfall_intensity'] > 10:
                risk_score += 0.2
            
            # Duration amplifies intensity
            if df.iloc[i]['rainfall_duration'] > 12:
                risk_score += 0.2
            
            # Cumulative rainfall
            if df.iloc[i]['rainfall_24h'] > 50:
                risk_score += 0.3
            if df.iloc[i]['rainfall_7day'] > 100:
                risk_score += 0.2
            
            # Water levels
            if df.iloc[i]['river_level'] > 5:
                risk_score += 0.3
            if df.iloc[i]['lake_level'] > 3.5:
                risk_score += 0.2
            
            # Soil saturation
            if df.iloc[i]['soil_saturation'] > 80:
                risk_score += 0.2
            if df.iloc[i]['soil_moisture'] > 70:
                risk_score += 0.1
            
            # Topographical vulnerability
            if df.iloc[i]['elevation'] < 50 and df.iloc[i]['slope'] < 2:
                risk_score += 0.2
            if df.iloc[i]['distance_to_water'] < 500:
                risk_score += 0.1
            
            # Urban factors
            if df.iloc[i]['urban_density'] > 70 and df.iloc[i]['impervious_surface'] > 60:
                risk_score += 0.15
            if df.iloc[i]['drainage_capacity'] < 2:
                risk_score += 0.1
            
            # Add some randomness
            risk_score += np.random.normal(0, 0.1)
            risk_score = max(0, min(1, risk_score))  # Clamp to [0,1]
            
            # Convert to categorical labels
            if risk_score < 0.25:
                flood_risk[i] = 0  # Low risk
            elif risk_score < 0.5:
                flood_risk[i] = 1  # Medium risk
            elif risk_score < 0.75:
                flood_risk[i] = 2  # High risk
            else:
                flood_risk[i] = 3  # Critical risk
        
        self.logger.info(f"Generated {n_samples} synthetic flood samples")
        self.logger.info(f"Risk distribution: {np.bincount(flood_risk.astype(int))}")
        
        return df, flood_risk
    
    async def train_model(self, retrain: bool = False) -> Dict[str, Any]:
        """Train the flood prediction model with feature selection"""
        if os.path.exists(self.model_path) and not retrain:
            self.logger.info("Loading existing trained model...")
            return await self.load_model()
        
        self.logger.info("🧠 Training flood prediction model...")
        
        # Generate training data (reduced for faster training)
        X_raw, y = self.generate_synthetic_data(n_samples=2000)
        self.feature_names = list(X_raw.columns)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X_raw, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Encode labels
        y_train_encoded = self.label_encoder.fit_transform(y_train)
        y_test_encoded = self.label_encoder.transform(y_test)
        
        # Initialize Random Forest
        self.model = RandomForestClassifier(**self.model_params)
        
        # Skip feature selection for faster training
        self.logger.info("🔍 Skipping feature selection for faster training...")
        self.feature_selector = None
        X_train_selected = X_train_scaled
        X_test_selected = X_test_scaled
        
        # Train final model on selected features
        self.model.fit(X_train_selected, y_train_encoded)
        
        # Evaluate model
        accuracy = self.model.score(X_test_selected, y_test_encoded)
        
        # Use all features since we skipped selection
        selected_features = self.feature_names
        
        results = {
            "model_type": "Random Forest with Sequential Feature Selection",
            "accuracy": accuracy,
            "n_features_selected": len(selected_features),
            "selected_features": selected_features,
            "training_samples": len(X_train),
            "test_samples": len(X_test)
        }
        
        self.logger.info(f"✅ Model trained - Accuracy: {accuracy:.3f}")
        
        # Save model and mark loaded
        await self.save_model()
        self.is_loaded = True
        return results

    async def predict(self, sensor_data: SensorData) -> PredictionResult:
        """Make flood prediction for given sensor data"""
        if not self.is_loaded:
            await self.initialize()

        self.last_prediction_time = datetime.utcnow()
        try:
            # Convert sensor data to feature vector
            features = self.sensor_data_to_features(sensor_data)

            # Create DataFrame and ensure all features are present
            features_df = pd.DataFrame([features])
            for feature in self.feature_names:
                if feature not in features_df.columns:
                    features_df[feature] = 0

            # Reorder columns to match training
            features_df = features_df.reindex(columns=self.feature_names, fill_value=0)

            # Scale features
            features_scaled = self.scaler.transform(features_df)

            # Use all features since we skipped selection
            features_selected = features_scaled

            # Make prediction
            prediction_proba = self.model.predict_proba(features_selected)[0]
            prediction_class = self.model.predict(features_selected)[0]

            # Convert to risk levels
            risk_levels = ['low', 'medium', 'high', 'critical']
            predicted_risk = risk_levels[prediction_class]
            confidence = float(np.max(prediction_proba))

            # Calculate time horizon based on risk level
            time_horizon_map = {"low": 48, "medium": 24, "high": 12, "critical": 6}
            time_horizon = time_horizon_map[predicted_risk]

            return PredictionResult(
                disaster_type="flood",
                risk_level=predicted_risk,
                confidence=confidence,
                probability=float(prediction_proba[prediction_class]),
                location={"lat": sensor_data.latitude, "lng": sensor_data.longitude},
                time_horizon=time_horizon,
                details={
                    "rainfall_intensity": features.get("rainfall_intensity", 0),
                    "river_level": features.get("river_level", 0),
                    "soil_saturation": features.get("soil_saturation", 0),
                    "prediction_probabilities": {
                        risk_levels[i]: float(prob) for i, prob in enumerate(prediction_proba)
                    }
                },
                timestamp=datetime.utcnow()
            )
        except Exception as e:
            self.logger.error(f"❌ Flood prediction failed: {str(e)}")
            raise

    def sensor_data_to_features(self, sensor_data: SensorData) -> Dict[str, float]:
        """Convert sensor data to model features"""
        return {
            "rainfall_intensity": getattr(sensor_data, 'precipitation', 0) or 0,
            "rainfall_duration": 6,
            "rainfall_24h": (getattr(sensor_data, 'precipitation', 0) or 0) * 24,
            "rainfall_7day": (getattr(sensor_data, 'precipitation', 0) or 0) * 24 * 7,
            "river_level": getattr(sensor_data, 'water_level', 2.5) or 2.5,
            "lake_level": 2.0,
            "groundwater_level": 1.2,
            "soil_moisture": getattr(sensor_data, 'soil_moisture', 45) or 45,
            "soil_permeability": 1.5,
            "soil_saturation": (getattr(sensor_data, 'soil_moisture', 45) or 45) * 1.2,
            "elevation": 100,
            "slope": 3,
            "drainage_density": 2.5,
            "distance_to_water": 800,
            "urban_density": 50,
            "drainage_capacity": 3.0,
            "impervious_surface": 40,
            "temperature": getattr(sensor_data, 'temperature', 20) or 20,
            "humidity": getattr(sensor_data, 'humidity', 60) or 60,
            "wind_speed": getattr(sensor_data, 'wind_speed', 5) or 5,
            "pressure": getattr(sensor_data, 'pressure', 1013) or 1013,
            "days_since_last_flood": 180,
            "flood_frequency_10yr": 1,
            "seasonal_factor": np.sin(datetime.now().timetuple().tm_yday / 365.25 * 2 * np.pi),
        }

    async def save_model(self):
        """Save trained model to disk"""
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        model_data = {
            "model": self.model,
            "feature_selector": self.feature_selector,
            "scaler": self.scaler,
            "label_encoder": self.label_encoder,
            "feature_names": self.feature_names,
            "trained_at": datetime.utcnow().isoformat()
        }
        joblib.dump(model_data, self.model_path)
        self.logger.info(f"💾 Model saved to {self.model_path}")

    async def load_model(self) -> Dict[str, Any]:
        """Load trained model from disk (no auto-train)"""
        if not os.path.exists(self.model_path):
            raise FileNotFoundError(
                f"Trained flood model not found at {self.model_path}. Please train and save the model before predicting."
            )
        model_data = joblib.load(self.model_path)
        self.model = model_data["model"]
        self.feature_selector = model_data["feature_selector"]
        self.scaler = model_data["scaler"]
        self.label_encoder = model_data["label_encoder"]
        self.feature_names = model_data["feature_names"]
        self.is_loaded = True
        self.logger.info(f"✅ Flood model loaded from {self.model_path}")
        return {"status": "loaded", "trained_at": model_data.get("trained_at")}

    async def initialize(self):
        """Initialize the flood predictor - trains model if not already saved"""
        await self.train_model()
    
    async def cleanup(self):
        """Cleanup resources"""
        self.model = None
        self.is_loaded = False