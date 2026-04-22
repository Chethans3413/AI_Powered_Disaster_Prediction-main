"""
Earthquake Prediction AI Model
Implements Random Forest + SVM + KNN ensemble for seismic analysis
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from sklearn.svm import SVC
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
import joblib
import logging
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime, timedelta
import asyncio
import os

# Import shared models
from . import PredictionResult, SensorData

class EarthquakePredictor:
    """
    Advanced earthquake prediction using ensemble of Random Forest, SVM, and KNN
    """
    
    def __init__(self):
        self.ensemble_model = None
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()
        self.feature_names = []
        self.is_loaded = False
        self.logger = logging.getLogger(__name__)
        self.model_path = "./ai_models/trained/earthquake_model.joblib"
        self.last_prediction_time = None
        
        # Model parameters simplified for faster training
        self.rf_params = {
            'n_estimators': 30,
            'max_depth': 6,
            'min_samples_split': 10,
            'min_samples_leaf': 5,
            'random_state': 42
        }
        
        self.svm_params = {
            'C': 1.0,
            'kernel': 'rbf',
            'gamma': 'scale',
            'probability': True,
            'random_state': 42
        }
        
        self.knn_params = {
            'n_neighbors': 5,
            'weights': 'uniform',
            'metric': 'minkowski'
        }
    
    def generate_synthetic_data(self, n_samples: int = 8000) -> Tuple[pd.DataFrame, np.ndarray]:
        """Generate synthetic earthquake prediction data for training"""
        np.random.seed(42)
        
        # Generate features based on seismic risk factors
        data = {
            # Seismic measurements
            'p_wave_velocity': np.random.normal(loc=6.5, scale=1.2, size=n_samples),
            's_wave_velocity': np.random.normal(loc=3.8, scale=0.8, size=n_samples),
            'ground_acceleration': np.random.exponential(scale=0.1, size=n_samples),
            'seismic_magnitude_history': np.random.exponential(scale=2.5, size=n_samples),
            
            # Geological factors
            'fault_distance': np.random.exponential(scale=50, size=n_samples),
            'rock_density': np.random.normal(loc=2.7, scale=0.3, size=n_samples),
            'soil_type': np.random.randint(1, 6, size=n_samples),  # 1-5 soil types
            'bedrock_depth': np.random.exponential(scale=30, size=n_samples),
            
            # Tectonic activity
            'plate_boundary_distance': np.random.exponential(scale=200, size=n_samples),
            'stress_accumulation': np.random.beta(a=2, b=5, size=n_samples) * 100,
            'fault_slip_rate': np.random.exponential(scale=5, size=n_samples),
            'crustal_deformation': np.random.normal(loc=0, scale=2, size=n_samples),
            
            # Historical seismicity
            'earthquake_frequency_10yr': np.random.poisson(lam=3, size=n_samples),
            'max_magnitude_100yr': np.random.gamma(shape=2, scale=2, size=n_samples),
            'days_since_last_earthquake': np.random.exponential(scale=180, size=n_samples),
            'foreshock_activity': np.random.poisson(lam=1, size=n_samples),
            
            # Environmental factors
            'groundwater_level': np.random.normal(loc=10, scale=5, size=n_samples),
            'atmospheric_pressure': np.random.normal(loc=1013, scale=15, size=n_samples),
            'tidal_stress': np.random.uniform(-1, 1, size=n_samples),
            'temperature_gradient': np.random.normal(loc=25, scale=5, size=n_samples),
            
            # Geophysical anomalies
            'magnetic_field_anomaly': np.random.normal(loc=0, scale=10, size=n_samples),
            'gravity_anomaly': np.random.normal(loc=0, scale=5, size=n_samples),
            'radon_concentration': np.random.exponential(scale=50, size=n_samples),
            'electrical_resistivity': np.random.lognormal(mean=2, sigma=1, size=n_samples),
            
            # Location factors
            'elevation': np.random.gamma(shape=2, scale=200, size=n_samples),
            'latitude': np.random.uniform(-60, 60, size=n_samples),
            'longitude': np.random.uniform(-180, 180, size=n_samples)
        }
        
        df = pd.DataFrame(data)
        
        # Create earthquake risk labels based on complex interactions
        earthquake_risk = np.zeros(n_samples)
        
        for i in range(n_samples):
            risk_score = 0
            
            # Seismic activity indicators
            if df.iloc[i]['ground_acceleration'] > 0.2:
                risk_score += 0.4
            elif df.iloc[i]['ground_acceleration'] > 0.1:
                risk_score += 0.2
            
            # Historical seismicity
            if df.iloc[i]['seismic_magnitude_history'] > 4.0:
                risk_score += 0.3
            if df.iloc[i]['earthquake_frequency_10yr'] > 5:
                risk_score += 0.2
            
            # Geological vulnerability
            if df.iloc[i]['fault_distance'] < 20:
                risk_score += 0.3
            if df.iloc[i]['plate_boundary_distance'] < 100:
                risk_score += 0.2
            
            # Stress accumulation
            if df.iloc[i]['stress_accumulation'] > 70:
                risk_score += 0.25
            if df.iloc[i]['fault_slip_rate'] > 8:
                risk_score += 0.15
            
            # Recent activity
            if df.iloc[i]['days_since_last_earthquake'] < 30:
                risk_score += 0.2
            if df.iloc[i]['foreshock_activity'] > 3:
                risk_score += 0.15
            
            # Geophysical anomalies
            if abs(df.iloc[i]['magnetic_field_anomaly']) > 15:
                risk_score += 0.1
            if df.iloc[i]['radon_concentration'] > 100:
                risk_score += 0.1
            
            # Add some randomness
            risk_score += np.random.normal(0, 0.1)
            risk_score = max(0, min(1, risk_score))
            
            # Convert to categorical labels
            if risk_score < 0.25:
                earthquake_risk[i] = 0  # Low risk
            elif risk_score < 0.5:
                earthquake_risk[i] = 1  # Medium risk
            elif risk_score < 0.75:
                earthquake_risk[i] = 2  # High risk
            else:
                earthquake_risk[i] = 3  # Critical risk
        
        self.logger.info(f"Generated {n_samples} synthetic earthquake samples")
        self.logger.info(f"Risk distribution: {np.bincount(earthquake_risk.astype(int))}")
        
        return df, earthquake_risk
    
    async def train_model(self, retrain: bool = False) -> Dict[str, Any]:
        """Train the earthquake prediction ensemble model"""
        if os.path.exists(self.model_path) and not retrain:
            self.logger.info("Loading existing trained model...")
            return await self.load_model()
        
        self.logger.info("🌍 Training earthquake prediction ensemble...")
        
        # Generate training data (reduced for faster training)
        X_raw, y = self.generate_synthetic_data(n_samples=1500)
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
        
        # Create ensemble model
        rf_model = RandomForestClassifier(**self.rf_params)
        svm_model = SVC(**self.svm_params)
        knn_model = KNeighborsClassifier(**self.knn_params)
        
        self.ensemble_model = VotingClassifier(
            estimators=[
                ('rf', rf_model),
                ('svm', svm_model),
                ('knn', knn_model)
            ],
            voting='soft'  # Use probability-based voting
        )
        
        # Train ensemble
        self.logger.info("Training ensemble model (RF + SVM + KNN)...")
        self.ensemble_model.fit(X_train_scaled, y_train_encoded)
        
        # Evaluate model
        accuracy = self.ensemble_model.score(X_test_scaled, y_test_encoded)
        
        results = {
            "model_type": "Ensemble (Random Forest + SVM + KNN)",
            "accuracy": accuracy,
            "training_samples": len(X_train),
            "test_samples": len(X_test),
            "n_features": len(self.feature_names)
        }
        
        self.logger.info(f"✅ Ensemble model trained - Accuracy: {accuracy:.3f}")
        
        # Save model
        await self.save_model()
        self.is_loaded = True
        
        return results
    
    async def predict(self, sensor_data: SensorData) -> PredictionResult:
        """Make earthquake prediction for given sensor data"""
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
            
            # Make prediction
            prediction_proba = self.ensemble_model.predict_proba(features_scaled)[0]
            prediction_class = self.ensemble_model.predict(features_scaled)[0]
            
            # Convert to risk levels
            risk_levels = ['low', 'medium', 'high', 'critical']
            predicted_risk = risk_levels[prediction_class]
            confidence = float(np.max(prediction_proba))
            
            # Calculate time horizon based on risk level
            time_horizon_map = {"low": 168, "medium": 72, "high": 24, "critical": 6}  # hours
            time_horizon = time_horizon_map[predicted_risk]
            
            # Estimate magnitude based on risk level
            magnitude_estimates = {"low": 2.5, "medium": 4.0, "high": 5.5, "critical": 7.0}
            estimated_magnitude = magnitude_estimates[predicted_risk]
            
            return PredictionResult(
                disaster_type="earthquake",
                risk_level=predicted_risk,
                confidence=confidence,
                probability=float(prediction_proba[prediction_class]),
                location={"lat": sensor_data.latitude, "lng": sensor_data.longitude},
                time_horizon=time_horizon,
                details={
                    "estimated_magnitude": estimated_magnitude,
                    "ground_acceleration": features.get("ground_acceleration", 0),
                    "fault_distance": features.get("fault_distance", 0),
                    "stress_accumulation": features.get("stress_accumulation", 0),
                    "seismic_activity": features.get("seismic_magnitude_history", 0),
                    "prediction_probabilities": {
                        risk_levels[i]: float(prob) for i, prob in enumerate(prediction_proba)
                    }
                },
                timestamp=datetime.utcnow()
            )
            
        except Exception as e:
            self.logger.error(f"❌ Earthquake prediction failed: {str(e)}")
            raise
    
    def sensor_data_to_features(self, sensor_data: SensorData) -> Dict[str, float]:
        """Convert sensor data to model features"""
        return {
            "p_wave_velocity": getattr(sensor_data, 'p_wave_velocity', 6.5) or 6.5,
            "s_wave_velocity": getattr(sensor_data, 's_wave_velocity', 3.8) or 3.8,
            "ground_acceleration": getattr(sensor_data, 'ground_acceleration', 0.05) or 0.05,
            "seismic_magnitude_history": getattr(sensor_data, 'seismic_magnitude', 2.0) or 2.0,
            "fault_distance": 25.0,  # Default values for demo
            "rock_density": 2.7,
            "soil_type": 3,
            "bedrock_depth": 20.0,
            "plate_boundary_distance": 150.0,
            "stress_accumulation": 45.0,
            "fault_slip_rate": 3.0,
            "crustal_deformation": 0.5,
            "earthquake_frequency_10yr": 2,
            "max_magnitude_100yr": 4.5,
            "days_since_last_earthquake": 90,
            "foreshock_activity": 0,
            "groundwater_level": 8.0,
            "atmospheric_pressure": getattr(sensor_data, 'pressure', 1013) or 1013,
            "tidal_stress": 0.2,
            "temperature_gradient": getattr(sensor_data, 'temperature', 20) or 20,
            "magnetic_field_anomaly": 2.0,
            "gravity_anomaly": 1.0,
            "radon_concentration": 30.0,
            "electrical_resistivity": 100.0,
            "elevation": 200.0,
            "latitude": sensor_data.latitude,
            "longitude": sensor_data.longitude
        }
    
    async def save_model(self):
        """Save trained model to disk"""
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        
        model_data = {
            "model": self.ensemble_model,
            "scaler": self.scaler,
            "label_encoder": self.label_encoder,
            "feature_names": self.feature_names,
            "trained_at": datetime.utcnow().isoformat()
        }
        
        joblib.dump(model_data, self.model_path)
        self.logger.info(f"💾 Earthquake model saved to {self.model_path}")
    
    async def load_model(self) -> Dict[str, Any]:
        """Load trained model from disk (no auto-train)"""
        if not os.path.exists(self.model_path):
            raise FileNotFoundError(
                f"Trained earthquake model not found at {self.model_path}. Please train and save the model before predicting."
            )
        try:
            model_data = joblib.load(self.model_path)
            self.ensemble_model = model_data["model"]
            self.scaler = model_data["scaler"]
            self.label_encoder = model_data["label_encoder"]
            self.feature_names = model_data["feature_names"]
            self.is_loaded = True
            
            self.logger.info(f"✅ Earthquake model loaded from {self.model_path}")
            return {"status": "loaded", "trained_at": model_data.get("trained_at")}
            
        except Exception as e:
            self.logger.error(f"❌ Failed to load earthquake model: {str(e)}")
            raise
    
    async def initialize(self):
        """Initialize the earthquake predictor - trains model if not already saved"""
        await self.train_model()
    
    async def cleanup(self):
        """Cleanup resources"""
        self.ensemble_model = None
        self.is_loaded = False
