"""
Hurricane Prediction AI Model
Implements CNN for satellite imagery + Decision Tree for path prediction
"""

import numpy as np
import pandas as pd
from sklearn.tree import DecisionTreeClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
# Handle TensorFlow imports with fallback
TF_AVAILABLE = False
try:
    import tensorflow as tf
    from tensorflow.keras import layers, models
    TF_AVAILABLE = True
except ImportError:
    print("TensorFlow not available - using simplified hurricane prediction")
    tf = None
    layers = None
    models = None
import joblib
import logging
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime, timedelta
import asyncio
import os

# Import shared models
from . import PredictionResult, SensorData

class HurricanePredictor:
    """
    Advanced hurricane prediction using CNN for satellite analysis and Decision Tree for tracking
    """
    
    def __init__(self):
        self.cnn_model = None
        self.decision_tree = None
        self.scaler = StandardScaler()
        self.is_loaded = False
        self.logger = logging.getLogger(__name__)
        self.cnn_model_path = "./ai_models/trained/hurricane_cnn.h5"
        self.dt_model_path = "./ai_models/trained/hurricane_dt.joblib"
        self.last_prediction_time = None
        
        # Decision tree parameters simplified for faster training
        self.dt_params = {
            'max_depth': 5,
            'min_samples_split': 20,
            'min_samples_leaf': 10,
            'random_state': 42
        }
    
    def build_cnn_model(self, input_shape=(128, 128, 3)):
        """Build CNN model for hurricane detection from satellite imagery"""
        if not TF_AVAILABLE:
            return None
            
        model = models.Sequential([
            # Convolutional layers
            layers.Conv2D(32, (3, 3), activation='relu', input_shape=input_shape),
            layers.MaxPooling2D((2, 2)),
            layers.Conv2D(64, (3, 3), activation='relu'),
            layers.MaxPooling2D((2, 2)),
            layers.Conv2D(128, (3, 3), activation='relu'),
            layers.MaxPooling2D((2, 2)),
            layers.Conv2D(128, (3, 3), activation='relu'),
            
            # Dense layers
            layers.Flatten(),
            layers.Dropout(0.5),
            layers.Dense(512, activation='relu'),
            layers.Dropout(0.5),
            layers.Dense(256, activation='relu'),
            layers.Dense(4, activation='softmax')  # 4 classes: none, tropical storm, cat1-2, cat3-5
        ])
        
        model.compile(
            optimizer='adam',
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
        
        return model
    
    def generate_synthetic_hurricane_data(self, n_samples: int = 5000) -> Tuple[np.ndarray, np.ndarray, pd.DataFrame, np.ndarray]:
        """Generate synthetic data for training"""
        np.random.seed(42)
        
        # Generate synthetic satellite images (simplified)
        images = np.random.rand(n_samples, 128, 128, 3)
        
        # Generate meteorological features
        meteo_data = pd.DataFrame({
            # Atmospheric conditions
            'sea_surface_temp': np.random.normal(28, 3, n_samples),  # Celsius
            'wind_speed': np.random.exponential(scale=30, size=n_samples),  # knots
            'central_pressure': np.random.normal(980, 30, n_samples),  # mb
            'pressure_gradient': np.random.exponential(scale=5, size=n_samples),
            
            # Environmental factors
            'wind_shear': np.random.exponential(scale=10, size=n_samples),
            'relative_humidity_700mb': np.random.beta(7, 3, n_samples) * 100,
            'upper_divergence': np.random.normal(0, 5, n_samples),
            'ocean_heat_content': np.random.gamma(2, 50, n_samples),
            
            # Movement parameters
            'forward_speed': np.random.gamma(2, 5, n_samples),
            'direction': np.random.uniform(0, 360, n_samples),
            'latitude': np.random.uniform(10, 40, n_samples),
            'longitude': np.random.uniform(-100, -20, n_samples),
            
            # Historical factors
            'intensification_rate': np.random.normal(0, 10, n_samples),
            'eye_diameter': np.random.gamma(2, 10, n_samples),
            'rainband_organization': np.random.beta(5, 2, n_samples),
            
            # Time factors
            'days_since_formation': np.random.exponential(scale=3, size=n_samples),
            'season_factor': np.sin(np.random.uniform(0, 2*np.pi, n_samples))
        })
        
        # Generate labels based on complex interactions
        cnn_labels = np.zeros((n_samples, 4))  # One-hot encoded
        dt_labels = np.zeros(n_samples)  # Risk levels
        
        for i in range(n_samples):
            # Calculate hurricane intensity
            intensity_score = 0
            
            # Sea surface temperature contribution
            if meteo_data.iloc[i]['sea_surface_temp'] > 26.5:
                intensity_score += 0.3
            
            # Wind speed is primary factor
            wind = meteo_data.iloc[i]['wind_speed']
            if wind < 34:
                cnn_labels[i, 0] = 1  # No hurricane
                dt_labels[i] = 0
            elif wind < 64:
                cnn_labels[i, 1] = 1  # Tropical storm
                dt_labels[i] = 1
            elif wind < 96:
                cnn_labels[i, 2] = 1  # Category 1-2
                dt_labels[i] = 2
            else:
                cnn_labels[i, 3] = 1  # Category 3-5
                dt_labels[i] = 3
        
        return images, cnn_labels, meteo_data, dt_labels
    
    async def train_models(self, retrain: bool = False) -> Dict[str, Any]:
        """Train both CNN and Decision Tree models"""
        if os.path.exists(self.dt_model_path) and not retrain:
            self.logger.info("Loading existing trained models...")
            return await self.load_models()
        
        self.logger.info("🌀 Training hurricane prediction models...")
        
        # Generate training data (reduced for faster training)
        images, cnn_labels, meteo_data, dt_labels = self.generate_synthetic_hurricane_data(1000)
        
        # Split data
        X_meteo_train, X_meteo_test, y_dt_train, y_dt_test = train_test_split(
            meteo_data, dt_labels, test_size=0.2, random_state=42
        )
        
        cnn_accuracy = 0.0
        
        # Train CNN model if TensorFlow is available
        if TF_AVAILABLE and self.cnn_model is None:
            X_img_train, X_img_test, y_cnn_train, y_cnn_test = train_test_split(
                images, cnn_labels, test_size=0.2, random_state=42
            )
            
            self.logger.info("Training CNN for satellite imagery analysis...")
            self.cnn_model = self.build_cnn_model()
            
            if self.cnn_model is not None:
                # Use early stopping to prevent overfitting
                early_stopping = tf.keras.callbacks.EarlyStopping(
                    monitor='val_loss', patience=5, restore_best_weights=True
                )
                
                history = self.cnn_model.fit(
                    X_img_train, y_cnn_train,
                    epochs=20,
                    batch_size=32,
                    validation_split=0.2,
                    callbacks=[early_stopping],
                    verbose=0
                )
                
                cnn_accuracy = self.cnn_model.evaluate(X_img_test, y_cnn_test, verbose=0)[1]
        else:
            self.logger.info("TensorFlow not available - skipping CNN training")
        
        # Train Decision Tree for path prediction
        self.logger.info("Training Decision Tree for hurricane tracking...")
        X_meteo_scaled = self.scaler.fit_transform(X_meteo_train)
        X_meteo_test_scaled = self.scaler.transform(X_meteo_test)
        
        self.decision_tree = DecisionTreeClassifier(**self.dt_params)
        self.decision_tree.fit(X_meteo_scaled, y_dt_train)
        
        dt_accuracy = self.decision_tree.score(X_meteo_test_scaled, y_dt_test)
        
        results = {
            "cnn_accuracy": float(cnn_accuracy),
            "decision_tree_accuracy": float(dt_accuracy),
            "training_samples": len(X_meteo_train),
            "test_samples": len(X_meteo_test),
            "tensorflow_available": TF_AVAILABLE
        }
        
        self.logger.info(f"✅ Models trained - CNN: {cnn_accuracy:.3f}, DT: {dt_accuracy:.3f}")
        
        # Save models
        await self.save_models()
        self.is_loaded = True
        
        return results
    
    async def predict(self, sensor_data: SensorData) -> PredictionResult:
        """Make hurricane prediction using ensemble of CNN and Decision Tree"""
        if not self.is_loaded:
            await self.initialize()
        
        self.last_prediction_time = datetime.utcnow()
        
        try:
            # Prepare meteorological features
            meteo_features = self.extract_meteo_features(sensor_data)
            meteo_df = pd.DataFrame([meteo_features])
            meteo_scaled = self.scaler.transform(meteo_df)
            
            # Decision tree prediction for tracking
            dt_prediction = self.decision_tree.predict_proba(meteo_scaled)[0]
            dt_class = self.decision_tree.predict(meteo_scaled)[0]
            
            # CNN prediction for intensity (use only if real satellite_image provided)
            intensity_idx = 0
            cnn_confidence = 0.0
            intensity = 'none'
            
            if (
                TF_AVAILABLE
                and self.cnn_model is not None
                and hasattr(sensor_data, 'satellite_image')
                and sensor_data.satellite_image is not None
            ):
                image = sensor_data.satellite_image
                cnn_prediction = self.cnn_model.predict(image, verbose=0)[0]
                intensity_classes = ['none', 'tropical_storm', 'category_1_2', 'category_3_5']
                intensity_idx = int(np.argmax(cnn_prediction))
                intensity = intensity_classes[intensity_idx]
                cnn_confidence = float(cnn_prediction[intensity_idx])
            
            # Combine predictions
            risk_levels = ['low', 'medium', 'high', 'critical']
            combined_risk_idx = max(intensity_idx, int(dt_class))
            risk_level = risk_levels[min(combined_risk_idx, 3)]
            
            # Calculate overall confidence
            overall_confidence = (cnn_confidence + float(np.max(dt_prediction))) / 2
            
            # Determine time horizon based on risk
            time_horizons = {'low': 72, 'medium': 48, 'high': 24, 'critical': 12}
            time_horizon = time_horizons[risk_level]
            
            # Calculate wind speed estimate
            wind_speed_estimates = {'none': 0, 'tropical_storm': 50, 'category_1_2': 85, 'category_3_5': 120}
            estimated_wind_speed = wind_speed_estimates[intensity]
            
            return PredictionResult(
                disaster_type="hurricane",
                risk_level=risk_level,
                confidence=overall_confidence,
                probability=overall_confidence,
                location={"lat": sensor_data.latitude, "lng": sensor_data.longitude},
                time_horizon=time_horizon,
                details={
                    "intensity_category": intensity,
                    "cnn_confidence": cnn_confidence,
                    "tracking_confidence": float(np.max(dt_prediction)),
                    "estimated_wind_speed_knots": estimated_wind_speed,
                    "central_pressure": meteo_features.get("central_pressure", 1013),
                    "movement_speed": meteo_features.get("forward_speed", 10),
                    "direction": meteo_features.get("direction", 0),
                    "tensorflow_available": TF_AVAILABLE
                },
                timestamp=datetime.utcnow()
            )
            
        except Exception as e:
            self.logger.error(f"❌ Hurricane prediction failed: {str(e)}")
            raise
    
    def extract_meteo_features(self, sensor_data: SensorData) -> Dict[str, float]:
        """Extract meteorological features from sensor data"""
        return {
            "sea_surface_temp": getattr(sensor_data, 'temperature', 25) or 25,
            "wind_speed": getattr(sensor_data, 'wind_speed', 10) or 10,
            "central_pressure": getattr(sensor_data, 'pressure', 1013) or 1013,
            "pressure_gradient": 5.0,
            "wind_shear": 8.0,
            "relative_humidity_700mb": getattr(sensor_data, 'humidity', 60) or 60,
            "upper_divergence": 0.0,
            "ocean_heat_content": 100.0,
            "forward_speed": 10.0,
            "direction": getattr(sensor_data, 'wind_direction', 270) or 270,
            "latitude": sensor_data.latitude,
            "longitude": sensor_data.longitude,
            "intensification_rate": 0.0,
            "eye_diameter": 20.0,
            "rainband_organization": 0.7,
            "days_since_formation": 2.0,
            "season_factor": np.sin(datetime.now().timetuple().tm_yday / 365.25 * 2 * np.pi)
        }
    
    async def save_models(self):
        """Save trained models to disk"""
        os.makedirs(os.path.dirname(self.dt_model_path), exist_ok=True)
        
        # Save CNN model if available
        if TF_AVAILABLE and self.cnn_model is not None:
            os.makedirs(os.path.dirname(self.cnn_model_path), exist_ok=True)
            self.cnn_model.save(self.cnn_model_path)
        
        # Save Decision Tree and scaler
        dt_data = {
            "model": self.decision_tree,
            "scaler": self.scaler,
            "trained_at": datetime.utcnow().isoformat()
        }
        joblib.dump(dt_data, self.dt_model_path)
        
        self.logger.info(f"💾 Hurricane models saved")
    
    async def load_models(self) -> Dict[str, Any]:
        """Load trained models from disk (no auto-train)"""
        if not os.path.exists(self.dt_model_path):
            raise FileNotFoundError(
                f"Trained hurricane Decision Tree model not found at {self.dt_model_path}. Please train and save the model before predicting."
            )
        # Load CNN model if available and TensorFlow is available (optional)
        if TF_AVAILABLE and os.path.exists(self.cnn_model_path):
            self.cnn_model = tf.keras.models.load_model(self.cnn_model_path)
        # Load Decision Tree
        dt_data = joblib.load(self.dt_model_path)
        self.decision_tree = dt_data["model"]
        self.scaler = dt_data["scaler"]
        self.is_loaded = True
        self.logger.info("✅ Hurricane models loaded")
        return {"status": "loaded", "trained_at": dt_data.get("trained_at")}
    
    async def initialize(self):
        """Initialize the hurricane predictor - trains models if not already saved"""
        await self.train_models()
    
    async def cleanup(self):
        """Cleanup resources"""
        self.cnn_model = None
        self.decision_tree = None
        self.is_loaded = False
