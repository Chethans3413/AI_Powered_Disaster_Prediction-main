"""
Fire Prediction AI Model
Implements FireNet CNN with thermal analysis for forest fire detection
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
import joblib
import logging
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime, timedelta
import asyncio
import os

# Handle TensorFlow imports with fallback
TF_AVAILABLE = False
try:
    import tensorflow as tf
    from tensorflow.keras import layers, models
    TF_AVAILABLE = True
except ImportError:
    print("TensorFlow not available - using simplified fire prediction")
    tf = None
    layers = None
    models = None

# Import shared models
from . import PredictionResult, SensorData

class FirePredictor:
    """
    Advanced fire prediction using FireNet CNN for thermal analysis and Random Forest for risk assessment
    """
    
    def __init__(self):
        self.fire_cnn = None
        self.risk_model = None
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()
        self.feature_names = []
        self.is_loaded = False
        self.logger = logging.getLogger(__name__)
        self.cnn_model_path = "./ai_models/trained/fire_cnn.h5"
        self.rf_model_path = "./ai_models/trained/fire_rf.joblib"
        self.last_prediction_time = None
        
        # Random Forest parameters simplified for faster training
        self.rf_params = {
            'n_estimators': 40,
            'max_depth': 6,
            'min_samples_split': 10,
            'min_samples_leaf': 5,
            'max_features': 'sqrt',
            'bootstrap': True,
            'random_state': 42,
            'n_jobs': 1
        }
    
    def build_fire_cnn(self, input_shape=(64, 64, 3)):
        """Build FireNet CNN model for thermal image analysis"""
        if not TF_AVAILABLE:
            return None
            
        model = models.Sequential([
            # First convolutional block
            layers.Conv2D(32, (3, 3), activation='relu', input_shape=input_shape),
            layers.BatchNormalization(),
            layers.Conv2D(32, (3, 3), activation='relu'),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.25),
            
            # Second convolutional block
            layers.Conv2D(64, (3, 3), activation='relu'),
            layers.BatchNormalization(),
            layers.Conv2D(64, (3, 3), activation='relu'),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.25),
            
            # Third convolutional block
            layers.Conv2D(128, (3, 3), activation='relu'),
            layers.BatchNormalization(),
            layers.Conv2D(128, (3, 3), activation='relu'),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.25),
            
            # Dense layers
            layers.Flatten(),
            layers.Dense(512, activation='relu'),
            layers.BatchNormalization(),
            layers.Dropout(0.5),
            layers.Dense(256, activation='relu'),
            layers.Dropout(0.5),
            layers.Dense(4, activation='softmax')  # 4 classes: no_fire, smoke, small_fire, large_fire
        ])
        
        model.compile(
            optimizer='adam',
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
        
        return model
    
    def generate_synthetic_fire_data(self, n_samples: int = 6000) -> Tuple[np.ndarray, np.ndarray, pd.DataFrame, np.ndarray]:
        """Generate synthetic fire prediction data for training"""
        np.random.seed(42)
        
        # Generate synthetic thermal images
        thermal_images = np.random.rand(n_samples, 64, 64, 3)
        
        # Generate environmental features
        env_data = pd.DataFrame({
            # Weather conditions
            'temperature': np.random.normal(loc=25, scale=8, size=n_samples),
            'humidity': np.random.beta(a=2, b=3, size=n_samples) * 100,
            'wind_speed': np.random.exponential(scale=12, size=n_samples),
            'wind_direction': np.random.uniform(0, 360, size=n_samples),
            'precipitation': np.random.exponential(scale=2, size=n_samples),
            'pressure': np.random.normal(loc=1013, scale=15, size=n_samples),
            
            # Vegetation factors
            'vegetation_moisture': np.random.beta(a=3, b=2, size=n_samples) * 100,
            'vegetation_density': np.random.beta(a=4, b=2, size=n_samples) * 100,
            'fuel_load': np.random.gamma(shape=2, scale=3, size=n_samples),
            'canopy_cover': np.random.beta(a=3, b=3, size=n_samples) * 100,
            
            # Topographical factors
            'elevation': np.random.gamma(shape=2, scale=150, size=n_samples),
            'slope': np.random.exponential(scale=8, size=n_samples),
            'aspect': np.random.uniform(0, 360, size=n_samples),
            'solar_radiation': np.random.gamma(shape=3, scale=200, size=n_samples),
            
            # Fire history
            'days_since_last_fire': np.random.exponential(scale=500, size=n_samples),
            'fire_frequency_10yr': np.random.poisson(lam=1.5, size=n_samples),
            'burn_severity_history': np.random.beta(a=2, b=4, size=n_samples) * 100,
            
            # Human factors
            'distance_to_road': np.random.exponential(scale=2000, size=n_samples),
            'distance_to_settlement': np.random.exponential(scale=5000, size=n_samples),
            'human_activity_index': np.random.beta(a=2, b=3, size=n_samples) * 100,
            
            # Atmospheric conditions
            'drought_index': np.random.beta(a=2, b=3, size=n_samples) * 100,
            'fire_weather_index': np.random.gamma(shape=2, scale=5, size=n_samples),
            'haines_index': np.random.uniform(2, 6, size=n_samples),
            
            # Thermal signatures
            'thermal_anomaly': np.random.exponential(scale=10, size=n_samples),
            'smoke_density': np.random.exponential(scale=5, size=n_samples),
            'hotspot_count': np.random.poisson(lam=2, size=n_samples),
        })
        
        # Generate labels based on fire risk factors
        cnn_labels = np.zeros((n_samples, 4))  # One-hot encoded
        rf_labels = np.zeros(n_samples)  # Risk levels
        
        for i in range(n_samples):
            risk_score = 0
            
            # Weather impact
            if env_data.iloc[i]['temperature'] > 30 and env_data.iloc[i]['humidity'] < 30:
                risk_score += 0.3
            if env_data.iloc[i]['wind_speed'] > 20:
                risk_score += 0.2
            if env_data.iloc[i]['precipitation'] < 1:
                risk_score += 0.2
            
            # Vegetation conditions
            if env_data.iloc[i]['vegetation_moisture'] < 20:
                risk_score += 0.3
            if env_data.iloc[i]['fuel_load'] > 5:
                risk_score += 0.2
            
            # Drought conditions
            if env_data.iloc[i]['drought_index'] > 70:
                risk_score += 0.25
            if env_data.iloc[i]['fire_weather_index'] > 15:
                risk_score += 0.2
            
            # Thermal signatures
            if env_data.iloc[i]['thermal_anomaly'] > 15:
                risk_score += 0.4
            if env_data.iloc[i]['smoke_density'] > 8:
                risk_score += 0.3
            
            # Topographical factors
            if env_data.iloc[i]['slope'] > 15 and env_data.iloc[i]['aspect'] in range(135, 225):  # South-facing slopes
                risk_score += 0.15
            
            # Add randomness
            risk_score += np.random.normal(0, 0.1)
            risk_score = max(0, min(1, risk_score))
            
            # Convert to categorical labels
            if risk_score < 0.25:
                cnn_labels[i, 0] = 1  # No fire
                rf_labels[i] = 0
            elif risk_score < 0.5:
                cnn_labels[i, 1] = 1  # Smoke detected
                rf_labels[i] = 1
            elif risk_score < 0.75:
                cnn_labels[i, 2] = 1  # Small fire
                rf_labels[i] = 2
            else:
                cnn_labels[i, 3] = 1  # Large fire
                rf_labels[i] = 3
        
        self.logger.info(f"Generated {n_samples} synthetic fire samples")
        self.logger.info(f"Risk distribution: {np.bincount(rf_labels.astype(int))}")
        
        return thermal_images, cnn_labels, env_data, rf_labels
    
    async def train_models(self, retrain: bool = False) -> Dict[str, Any]:
        """Train both FireNet CNN and Random Forest models"""
        if os.path.exists(self.rf_model_path) and not retrain:
            self.logger.info("Loading existing trained models...")
            return await self.load_models()
        
        self.logger.info("🔥 Training fire prediction models...")
        
        # Generate training data (reduced for faster training)
        thermal_images, cnn_labels, env_data, rf_labels = self.generate_synthetic_fire_data(1200)
        self.feature_names = list(env_data.columns)
        
        # Split data
        X_env_train, X_env_test, y_rf_train, y_rf_test = train_test_split(
            env_data, rf_labels, test_size=0.2, random_state=42, stratify=rf_labels
        )
        
        cnn_accuracy = 0.0
        
        # Train CNN model if TensorFlow is available
        if TF_AVAILABLE:
            X_img_train, X_img_test, y_cnn_train, y_cnn_test = train_test_split(
                thermal_images, cnn_labels, test_size=0.2, random_state=42
            )
            
            self.logger.info("Training FireNet CNN for thermal analysis...")
            self.fire_cnn = self.build_fire_cnn()
            
            if self.fire_cnn is not None:
                # Use early stopping and reduce learning rate on plateau
                early_stopping = tf.keras.callbacks.EarlyStopping(
                    monitor='val_loss', patience=7, restore_best_weights=True
                )
                reduce_lr = tf.keras.callbacks.ReduceLROnPlateau(
                    monitor='val_loss', factor=0.2, patience=3, min_lr=0.0001
                )
                
                history = self.fire_cnn.fit(
                    X_img_train, y_cnn_train,
                    epochs=25,
                    batch_size=32,
                    validation_split=0.2,
                    callbacks=[early_stopping, reduce_lr],
                    verbose=0
                )
                
                cnn_accuracy = self.fire_cnn.evaluate(X_img_test, y_cnn_test, verbose=0)[1]
        else:
            self.logger.info("TensorFlow not available - skipping CNN training")
        
        # Train Random Forest for environmental risk assessment
        self.logger.info("Training Random Forest for fire risk assessment...")
        X_env_scaled = self.scaler.fit_transform(X_env_train)
        X_env_test_scaled = self.scaler.transform(X_env_test)
        
        # Encode labels
        y_rf_train_encoded = self.label_encoder.fit_transform(y_rf_train)
        y_rf_test_encoded = self.label_encoder.transform(y_rf_test)
        
        self.risk_model = RandomForestClassifier(**self.rf_params)
        self.risk_model.fit(X_env_scaled, y_rf_train_encoded)
        
        rf_accuracy = self.risk_model.score(X_env_test_scaled, y_rf_test_encoded)
        
        results = {
            "cnn_accuracy": float(cnn_accuracy),
            "random_forest_accuracy": float(rf_accuracy),
            "training_samples": len(X_env_train),
            "test_samples": len(X_env_test),
            "tensorflow_available": TF_AVAILABLE
        }
        
        self.logger.info(f"✅ Models trained - CNN: {cnn_accuracy:.3f}, RF: {rf_accuracy:.3f}")
        
        # Save models
        await self.save_models()
        self.is_loaded = True
        
        return results
    
    async def predict(self, sensor_data: SensorData) -> PredictionResult:
        """Make fire prediction using FireNet CNN and Random Forest ensemble"""
        if not self.is_loaded:
            await self.initialize()
        
        self.last_prediction_time = datetime.utcnow()
        
        try:
            # Prepare environmental features
            env_features = self.extract_environmental_features(sensor_data)
            env_df = pd.DataFrame([env_features])
            
            # Ensure all features are present
            for feature in self.feature_names:
                if feature not in env_df.columns:
                    env_df[feature] = 0
            
            # Reorder columns to match training
            env_df = env_df.reindex(columns=self.feature_names, fill_value=0)
            
            # Scale features
            env_scaled = self.scaler.transform(env_df)
            
            # Random Forest prediction
            rf_prediction = self.risk_model.predict_proba(env_scaled)[0]
            rf_class = self.risk_model.predict(env_scaled)[0]
            
            # CNN prediction for thermal analysis (only if real thermal_image provided)
            cnn_class = 0
            cnn_confidence = 0.0
            fire_type = 'no_fire'
            
            if (
                TF_AVAILABLE
                and self.fire_cnn is not None
                and hasattr(sensor_data, 'thermal_image')
                and sensor_data.thermal_image is not None
            ):
                thermal_image = sensor_data.thermal_image
                cnn_prediction = self.fire_cnn.predict(thermal_image, verbose=0)[0]
                fire_types = ['no_fire', 'smoke', 'small_fire', 'large_fire']
                cnn_class = int(np.argmax(cnn_prediction))
                fire_type = fire_types[cnn_class]
                cnn_confidence = float(cnn_prediction[cnn_class])
            
            # Combine predictions
            risk_levels = ['low', 'medium', 'high', 'critical']
            combined_risk_idx = max(cnn_class, int(rf_class))
            risk_level = risk_levels[min(combined_risk_idx, 3)]
            
            # Calculate overall confidence
            overall_confidence = (cnn_confidence + float(np.max(rf_prediction))) / 2
            
            # Determine time horizon based on risk
            time_horizons = {'low': 48, 'medium': 24, 'high': 8, 'critical': 2}
            time_horizon = time_horizons[risk_level]
            
            return PredictionResult(
                disaster_type="fire",
                risk_level=risk_level,
                confidence=overall_confidence,
                probability=overall_confidence,
                location={"lat": sensor_data.latitude, "lng": sensor_data.longitude},
                time_horizon=time_horizon,
                details={
                    "fire_type": fire_type,
                    "cnn_confidence": cnn_confidence,
                    "environmental_risk": float(np.max(rf_prediction)),
                    "temperature": env_features.get("temperature", 0),
                    "humidity": env_features.get("humidity", 0),
                    "wind_speed": env_features.get("wind_speed", 0),
                    "vegetation_moisture": env_features.get("vegetation_moisture", 0),
                    "drought_index": env_features.get("drought_index", 0),
                    "thermal_anomaly": env_features.get("thermal_anomaly", 0),
                    "tensorflow_available": TF_AVAILABLE
                },
                timestamp=datetime.utcnow()
            )
            
        except Exception as e:
            self.logger.error(f"❌ Fire prediction failed: {str(e)}")
            raise
    
    def extract_environmental_features(self, sensor_data: SensorData) -> Dict[str, float]:
        """Extract environmental features from sensor data"""
        return {
            "temperature": getattr(sensor_data, 'temperature', 20) or 20,
            "humidity": getattr(sensor_data, 'humidity', 60) or 60,
            "wind_speed": getattr(sensor_data, 'wind_speed', 5) or 5,
            "wind_direction": getattr(sensor_data, 'wind_direction', 180) or 180,
            "precipitation": getattr(sensor_data, 'precipitation', 0) or 0,
            "pressure": getattr(sensor_data, 'pressure', 1013) or 1013,
            "vegetation_moisture": getattr(sensor_data, 'vegetation_moisture', 50) or 50,
            "vegetation_density": 70.0,
            "fuel_load": 3.0,
            "canopy_cover": 60.0,
            "elevation": 200.0,
            "slope": 5.0,
            "aspect": 180.0,
            "solar_radiation": 500.0,
            "days_since_last_fire": 365.0,
            "fire_frequency_10yr": 1,
            "burn_severity_history": 20.0,
            "distance_to_road": 1000.0,
            "distance_to_settlement": 3000.0,
            "human_activity_index": 30.0,
            "drought_index": 40.0,
            "fire_weather_index": 8.0,
            "haines_index": 4.0,
            "thermal_anomaly": getattr(sensor_data, 'thermal_signature', 5) or 5,
            "smoke_density": getattr(sensor_data, 'smoke_density', 0) or 0,
            "hotspot_count": 0,
        }
    
    async def save_models(self):
        """Save trained models to disk"""
        os.makedirs(os.path.dirname(self.rf_model_path), exist_ok=True)
        
        # Save CNN model if available
        if TF_AVAILABLE and self.fire_cnn is not None:
            os.makedirs(os.path.dirname(self.cnn_model_path), exist_ok=True)
            self.fire_cnn.save(self.cnn_model_path)
        
        # Save Random Forest and preprocessing
        rf_data = {
            "model": self.risk_model,
            "scaler": self.scaler,
            "label_encoder": self.label_encoder,
            "feature_names": self.feature_names,
            "trained_at": datetime.utcnow().isoformat()
        }
        joblib.dump(rf_data, self.rf_model_path)
        
        self.logger.info(f"💾 Fire models saved")
    
    async def load_models(self) -> Dict[str, Any]:
        """Load trained models from disk (no auto-train)"""
        if not os.path.exists(self.rf_model_path):
            raise FileNotFoundError(
                f"Trained fire Random Forest model not found at {self.rf_model_path}. Please train and save the model before predicting."
            )
        # Load CNN model if available (optional)
        if TF_AVAILABLE and os.path.exists(self.cnn_model_path):
            self.fire_cnn = tf.keras.models.load_model(self.cnn_model_path)
        # Load Random Forest and preprocessing
        rf_data = joblib.load(self.rf_model_path)
        self.risk_model = rf_data["model"]
        self.scaler = rf_data["scaler"]
        self.label_encoder = rf_data["label_encoder"]
        self.feature_names = rf_data["feature_names"]
        
        self.is_loaded = True
        self.logger.info("✅ Fire models loaded")
        return {"status": "loaded", "trained_at": rf_data.get("trained_at")}
    
    async def initialize(self):
        """Initialize the fire predictor - trains models if not already saved"""
        await self.train_models()
    
    async def cleanup(self):
        """Cleanup resources"""
        self.fire_cnn = None
        self.risk_model = None
        self.is_loaded = False
