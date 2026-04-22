"""
Advanced AI Prediction Engine with CSV Processing
Features:
- Real-time ML predictions with multiple models
- Automated CSV data processing and validation
- Model training and retraining pipelines
- Feature engineering and data preprocessing
- Performance monitoring and model drift detection
- Ensemble methods for improved accuracy
"""

import asyncio
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional, Tuple, Union
from datetime import datetime, timedelta
import logging
import pickle
import json
import os
from pathlib import Path
from dataclasses import dataclass, field
from enum import Enum
import joblib
from concurrent.futures import ThreadPoolExecutor
import warnings
warnings.filterwarnings('ignore')

# ML Libraries
try:
    from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.svm import SVC
    from sklearn.preprocessing import StandardScaler, LabelEncoder
    from sklearn.model_selection import train_test_split, cross_val_score
    from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
    from sklearn.pipeline import Pipeline
    import xgboost as xgb
    ML_AVAILABLE = True
except ImportError:
    ML_AVAILABLE = False
    logging.warning("⚠️ ML libraries not available. Install scikit-learn, xgboost for full functionality")

from ..database.models import DisasterType, SeverityLevel

logger = logging.getLogger(__name__)

class ModelType(Enum):
    RANDOM_FOREST = "random_forest"
    GRADIENT_BOOSTING = "gradient_boosting"
    LOGISTIC_REGRESSION = "logistic_regression"
    SVM = "svm"
    XGBOOST = "xgboost"
    ENSEMBLE = "ensemble"

class PredictionConfidence(Enum):
    VERY_LOW = "very_low"    # < 0.3
    LOW = "low"              # 0.3 - 0.5
    MODERATE = "moderate"    # 0.5 - 0.7
    HIGH = "high"            # 0.7 - 0.9
    VERY_HIGH = "very_high"  # > 0.9

@dataclass
class ModelMetrics:
    """Model performance metrics"""
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    training_time: float
    prediction_time: float
    model_size_mb: float
    last_trained: datetime
    training_samples: int

@dataclass
class PredictionResult:
    """Enhanced prediction result"""
    disaster_type: DisasterType
    severity: SeverityLevel
    probability: float
    confidence: PredictionConfidence
    risk_factors: List[str]
    recommendations: List[str]
    model_used: str
    processing_time_ms: float
    feature_importance: Dict[str, float]
    uncertainty_bounds: Tuple[float, float]
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class SensorData:
    """Enhanced sensor data structure"""
    # Environmental
    temperature: float
    humidity: float
    pressure: float
    wind_speed: float
    wind_direction: float
    precipitation: float
    
    # Geological
    seismic_activity: float = 0.0
    ground_moisture: float = 0.0
    soil_stability: float = 1.0
    
    # Location
    latitude: float = 0.0
    longitude: float = 0.0
    elevation: float = 0.0
    
    # Time
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    # Additional features
    season: str = "unknown"
    time_of_day: str = "unknown"
    historical_risk: float = 0.0

class CSVDataProcessor:
    """Advanced CSV data processing for ML training"""
    
    def __init__(self):
        self.required_columns = [
            'temperature', 'humidity', 'pressure', 'wind_speed', 
            'precipitation', 'disaster_type', 'severity'
        ]
        self.optional_columns = [
            'wind_direction', 'seismic_activity', 'ground_moisture',
            'soil_stability', 'latitude', 'longitude', 'elevation',
            'season', 'time_of_day', 'historical_risk'
        ]
        
    async def process_csv_file(self, file_path: str) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Process CSV file with comprehensive validation and cleaning"""
        try:
            # Read CSV
            df = pd.read_csv(file_path)
            
            # Validation report
            report = {
                "original_rows": len(df),
                "original_columns": len(df.columns),
                "missing_columns": [],
                "invalid_rows": 0,
                "cleaned_rows": 0,
                "warnings": [],
                "errors": []
            }
            
            # Check required columns
            missing_cols = [col for col in self.required_columns if col not in df.columns]
            if missing_cols:
                report["missing_columns"] = missing_cols
                report["errors"].append(f"Missing required columns: {missing_cols}")
                raise ValueError(f"Missing required columns: {missing_cols}")
            
            # Data cleaning and validation
            df_cleaned = await self._clean_dataframe(df, report)
            
            # Feature engineering
            df_enhanced = await self._engineer_features(df_cleaned, report)
            
            report["cleaned_rows"] = len(df_enhanced)
            
            logger.info(f"✅ CSV processed: {report['cleaned_rows']}/{report['original_rows']} rows valid")
            
            return df_enhanced, report
            
        except Exception as e:
            logger.error(f"❌ CSV processing failed: {e}")
            raise
    
    async def _clean_dataframe(self, df: pd.DataFrame, report: Dict[str, Any]) -> pd.DataFrame:
        """Clean and validate dataframe"""
        df_clean = df.copy()
        
        # Remove rows with missing required data
        initial_rows = len(df_clean)
        df_clean = df_clean.dropna(subset=self.required_columns)
        dropped_rows = initial_rows - len(df_clean)
        
        if dropped_rows > 0:
            report["invalid_rows"] += dropped_rows
            report["warnings"].append(f"Dropped {dropped_rows} rows with missing required data")
        
        # Validate numeric ranges
        numeric_validations = {
            'temperature': (-50, 60),
            'humidity': (0, 100),
            'pressure': (800, 1200),
            'wind_speed': (0, 200),
            'precipitation': (0, 1000)
        }
        
        for column, (min_val, max_val) in numeric_validations.items():
            if column in df_clean.columns:
                invalid_mask = (df_clean[column] < min_val) | (df_clean[column] > max_val)
                invalid_count = invalid_mask.sum()
                
                if invalid_count > 0:
                    # Remove invalid rows
                    df_clean = df_clean[~invalid_mask]
                    report["invalid_rows"] += invalid_count
                    report["warnings"].append(f"Removed {invalid_count} rows with invalid {column} values")
        
        # Validate categorical data
        if 'disaster_type' in df_clean.columns:
            valid_disasters = [dt.value for dt in DisasterType]
            invalid_disasters = ~df_clean['disaster_type'].isin(valid_disasters)
            invalid_count = invalid_disasters.sum()
            
            if invalid_count > 0:
                df_clean = df_clean[~invalid_disasters]
                report["invalid_rows"] += invalid_count
                report["warnings"].append(f"Removed {invalid_count} rows with invalid disaster types")
        
        if 'severity' in df_clean.columns:
            valid_severities = [sl.value for sl in SeverityLevel]
            invalid_severities = ~df_clean['severity'].isin(valid_severities)
            invalid_count = invalid_severities.sum()
            
            if invalid_count > 0:
                df_clean = df_clean[~invalid_severities]
                report["invalid_rows"] += invalid_count
                report["warnings"].append(f"Removed {invalid_count} rows with invalid severity levels")
        
        return df_clean
    
    async def _engineer_features(self, df: pd.DataFrame, report: Dict[str, Any]) -> pd.DataFrame:
        """Engineer additional features from existing data"""
        df_enhanced = df.copy()
        
        # Temperature-based features
        if 'temperature' in df_enhanced.columns:
            df_enhanced['temp_extreme'] = (
                (df_enhanced['temperature'] < -10) | 
                (df_enhanced['temperature'] > 40)
            ).astype(int)
            
            df_enhanced['temp_category'] = pd.cut(
                df_enhanced['temperature'],
                bins=[-np.inf, 0, 10, 25, 35, np.inf],
                labels=['freezing', 'cold', 'mild', 'warm', 'hot']
            )
        
        # Weather severity index
        weather_cols = ['temperature', 'humidity', 'pressure', 'wind_speed', 'precipitation']
        if all(col in df_enhanced.columns for col in weather_cols):
            # Normalize each component
            temp_norm = np.abs(df_enhanced['temperature'] - 20) / 40  # Deviation from 20°C
            humidity_norm = np.abs(df_enhanced['humidity'] - 50) / 50  # Deviation from 50%
            pressure_norm = np.abs(df_enhanced['pressure'] - 1013) / 200  # Deviation from standard
            wind_norm = df_enhanced['wind_speed'] / 100  # Wind speed factor
            precip_norm = df_enhanced['precipitation'] / 100  # Precipitation factor
            
            df_enhanced['weather_severity_index'] = (
                temp_norm + humidity_norm + pressure_norm + wind_norm + precip_norm
            ) / 5
        
        # Seasonal features
        if 'timestamp' in df_enhanced.columns:
            df_enhanced['timestamp'] = pd.to_datetime(df_enhanced['timestamp'])
            df_enhanced['month'] = df_enhanced['timestamp'].dt.month
            df_enhanced['season'] = df_enhanced['month'].map({
                12: 'winter', 1: 'winter', 2: 'winter',
                3: 'spring', 4: 'spring', 5: 'spring',
                6: 'summer', 7: 'summer', 8: 'summer',
                9: 'autumn', 10: 'autumn', 11: 'autumn'
            })
            df_enhanced['hour'] = df_enhanced['timestamp'].dt.hour
            df_enhanced['time_of_day'] = pd.cut(
                df_enhanced['hour'],
                bins=[0, 6, 12, 18, 24],
                labels=['night', 'morning', 'afternoon', 'evening'],
                include_lowest=True
            )
        
        # Risk interaction features
        if 'seismic_activity' in df_enhanced.columns and 'ground_moisture' in df_enhanced.columns:
            df_enhanced['seismic_moisture_risk'] = (
                df_enhanced['seismic_activity'] * df_enhanced['ground_moisture']
            )
        
        report["warnings"].append(f"Added {len(df_enhanced.columns) - len(df.columns)} engineered features")
        
        return df_enhanced

class MLModelManager:
    """Advanced ML model management with multiple algorithms"""
    
    def __init__(self):
        self.models: Dict[str, Any] = {}
        self.scalers: Dict[str, StandardScaler] = {}
        self.encoders: Dict[str, LabelEncoder] = {}
        self.metrics: Dict[str, ModelMetrics] = {}
        self.model_dir = Path("models")
        self.model_dir.mkdir(exist_ok=True)
        
        # Thread pool for CPU-intensive operations
        self.executor = ThreadPoolExecutor(max_workers=4)
        
    async def train_models(self, df: pd.DataFrame) -> Dict[str, ModelMetrics]:
        """Train multiple ML models on the dataset"""
        if not ML_AVAILABLE:
            raise RuntimeError("ML libraries not available")
        
        try:
            # Prepare data
            X, y_disaster, y_severity = await self._prepare_training_data(df)
            
            # Split data
            X_train, X_test, y_disaster_train, y_disaster_test, y_severity_train, y_severity_test = train_test_split(
                X, y_disaster, y_severity, test_size=0.2, random_state=42, stratify=y_disaster
            )
            
            # Train disaster type models
            disaster_metrics = await self._train_disaster_models(
                X_train, X_test, y_disaster_train, y_disaster_test
            )
            
            # Train severity models
            severity_metrics = await self._train_severity_models(
                X_train, X_test, y_severity_train, y_severity_test
            )
            
            # Combine metrics
            all_metrics = {**disaster_metrics, **severity_metrics}
            
            # Save models
            await self._save_models()
            
            logger.info(f"✅ Trained {len(all_metrics)} models successfully")
            
            return all_metrics
            
        except Exception as e:
            logger.error(f"❌ Model training failed: {e}")
            raise
    
    async def _prepare_training_data(self, df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Prepare data for training"""
        # Select features
        feature_columns = [
            'temperature', 'humidity', 'pressure', 'wind_speed', 'precipitation',
            'wind_direction', 'seismic_activity', 'ground_moisture', 'soil_stability',
            'latitude', 'longitude', 'elevation', 'weather_severity_index'
        ]
        
        # Use available features
        available_features = [col for col in feature_columns if col in df.columns]
        X = df[available_features].fillna(0)
        
        # Encode categorical features if present
        categorical_features = ['season', 'time_of_day']
        for cat_feature in categorical_features:
            if cat_feature in df.columns:
                if cat_feature not in self.encoders:
                    self.encoders[cat_feature] = LabelEncoder()
                encoded = self.encoders[cat_feature].fit_transform(df[cat_feature].fillna('unknown'))
                X[f'{cat_feature}_encoded'] = encoded
        
        # Scale features
        if 'main' not in self.scalers:
            self.scalers['main'] = StandardScaler()
        X_scaled = self.scalers['main'].fit_transform(X)
        
        # Prepare targets
        disaster_encoder = LabelEncoder()
        severity_encoder = LabelEncoder()
        
        y_disaster = disaster_encoder.fit_transform(df['disaster_type'])
        y_severity = severity_encoder.fit_transform(df['severity'])
        
        # Save encoders
        self.encoders['disaster_type'] = disaster_encoder
        self.encoders['severity'] = severity_encoder
        
        return X_scaled, y_disaster, y_severity
    
    async def _train_disaster_models(
        self, 
        X_train: np.ndarray, 
        X_test: np.ndarray, 
        y_train: np.ndarray, 
        y_test: np.ndarray
    ) -> Dict[str, ModelMetrics]:
        """Train disaster type classification models"""
        models_config = {
            'disaster_rf': RandomForestClassifier(n_estimators=100, random_state=42),
            'disaster_gb': GradientBoostingClassifier(n_estimators=100, random_state=42),
            'disaster_lr': LogisticRegression(random_state=42, max_iter=1000),
        }
        
        if ML_AVAILABLE:
            try:
                models_config['disaster_xgb'] = xgb.XGBClassifier(random_state=42)
            except:
                pass
        
        metrics = {}
        
        for model_name, model in models_config.items():
            try:
                start_time = datetime.utcnow()
                
                # Train model
                model.fit(X_train, y_train)
                
                # Predict
                y_pred = model.predict(X_test)
                
                # Calculate metrics
                training_time = (datetime.utcnow() - start_time).total_seconds()
                
                # Prediction timing
                pred_start = datetime.utcnow()
                _ = model.predict(X_test[:10])  # Sample prediction
                pred_time = (datetime.utcnow() - pred_start).total_seconds() / 10
                
                # Model size
                model_size = len(pickle.dumps(model)) / (1024 * 1024)  # MB
                
                metrics[model_name] = ModelMetrics(
                    accuracy=accuracy_score(y_test, y_pred),
                    precision=precision_score(y_test, y_pred, average='weighted'),
                    recall=recall_score(y_test, y_pred, average='weighted'),
                    f1_score=f1_score(y_test, y_pred, average='weighted'),
                    training_time=training_time,
                    prediction_time=pred_time,
                    model_size_mb=model_size,
                    last_trained=datetime.utcnow(),
                    training_samples=len(X_train)
                )
                
                # Save model
                self.models[model_name] = model
                
                logger.info(f"✅ Trained {model_name}: Accuracy={metrics[model_name].accuracy:.3f}")
                
            except Exception as e:
                logger.error(f"❌ Failed to train {model_name}: {e}")
        
        return metrics
    
    async def _train_severity_models(
        self, 
        X_train: np.ndarray, 
        X_test: np.ndarray, 
        y_train: np.ndarray, 
        y_test: np.ndarray
    ) -> Dict[str, ModelMetrics]:
        """Train severity classification models"""
        models_config = {
            'severity_rf': RandomForestClassifier(n_estimators=100, random_state=42),
            'severity_gb': GradientBoostingClassifier(n_estimators=100, random_state=42),
            'severity_lr': LogisticRegression(random_state=42, max_iter=1000),
        }
        
        metrics = {}
        
        for model_name, model in models_config.items():
            try:
                start_time = datetime.utcnow()
                
                # Train model
                model.fit(X_train, y_train)
                
                # Predict
                y_pred = model.predict(X_test)
                
                # Calculate metrics
                training_time = (datetime.utcnow() - start_time).total_seconds()
                
                # Prediction timing
                pred_start = datetime.utcnow()
                _ = model.predict(X_test[:10])
                pred_time = (datetime.utcnow() - pred_start).total_seconds() / 10
                
                # Model size
                model_size = len(pickle.dumps(model)) / (1024 * 1024)
                
                metrics[model_name] = ModelMetrics(
                    accuracy=accuracy_score(y_test, y_pred),
                    precision=precision_score(y_test, y_pred, average='weighted'),
                    recall=recall_score(y_test, y_pred, average='weighted'),
                    f1_score=f1_score(y_test, y_pred, average='weighted'),
                    training_time=training_time,
                    prediction_time=pred_time,
                    model_size_mb=model_size,
                    last_trained=datetime.utcnow(),
                    training_samples=len(X_train)
                )
                
                # Save model
                self.models[model_name] = model
                
                logger.info(f"✅ Trained {model_name}: Accuracy={metrics[model_name].accuracy:.3f}")
                
            except Exception as e:
                logger.error(f"❌ Failed to train {model_name}: {e}")
        
        return metrics
    
    async def predict(self, sensor_data: SensorData) -> PredictionResult:
        """Make prediction using ensemble of models"""
        if not self.models:
            # Use fallback prediction
            return await self._fallback_prediction(sensor_data)
        
        try:
            start_time = datetime.utcnow()
            
            # Prepare input data
            X = await self._prepare_prediction_data(sensor_data)
            
            # Get predictions from all models
            disaster_predictions = []
            severity_predictions = []
            
            for model_name, model in self.models.items():
                try:
                    if 'disaster' in model_name:
                        pred_proba = model.predict_proba(X)[0]
                        disaster_predictions.append(pred_proba)
                    elif 'severity' in model_name:
                        pred_proba = model.predict_proba(X)[0]
                        severity_predictions.append(pred_proba)
                except Exception as e:
                    logger.warning(f"Model {model_name} prediction failed: {e}")
            
            # Ensemble predictions
            if disaster_predictions:
                disaster_proba = np.mean(disaster_predictions, axis=0)
                disaster_idx = np.argmax(disaster_proba)
                disaster_confidence = disaster_proba[disaster_idx]
                
                disaster_types = list(DisasterType)
                predicted_disaster = disaster_types[disaster_idx]
            else:
                predicted_disaster = DisasterType.FLOOD  # Default
                disaster_confidence = 0.5
            
            if severity_predictions:
                severity_proba = np.mean(severity_predictions, axis=0)
                severity_idx = np.argmax(severity_proba)
                severity_confidence = severity_proba[severity_idx]
                
                severity_levels = list(SeverityLevel)
                predicted_severity = severity_levels[severity_idx]
            else:
                predicted_severity = SeverityLevel.MODERATE  # Default
                severity_confidence = 0.5
            
            # Calculate overall confidence
            overall_confidence = (disaster_confidence + severity_confidence) / 2
            
            # Determine confidence level
            if overall_confidence < 0.3:
                confidence_level = PredictionConfidence.VERY_LOW
            elif overall_confidence < 0.5:
                confidence_level = PredictionConfidence.LOW
            elif overall_confidence < 0.7:
                confidence_level = PredictionConfidence.MODERATE
            elif overall_confidence < 0.9:
                confidence_level = PredictionConfidence.HIGH
            else:
                confidence_level = PredictionConfidence.VERY_HIGH
            
            # Generate risk factors and recommendations
            risk_factors = await self._generate_risk_factors(sensor_data, predicted_disaster)
            recommendations = await self._generate_recommendations(predicted_disaster, predicted_severity)
            
            # Feature importance (from Random Forest if available)
            feature_importance = {}
            if 'disaster_rf' in self.models:
                try:
                    rf_model = self.models['disaster_rf']
                    feature_names = [
                        'temperature', 'humidity', 'pressure', 'wind_speed', 'precipitation'
                    ]  # Simplified for demo
                    importance = rf_model.feature_importances_[:len(feature_names)]
                    feature_importance = dict(zip(feature_names, importance))
                except:
                    pass
            
            processing_time = (datetime.utcnow() - start_time).total_seconds() * 1000
            
            return PredictionResult(
                disaster_type=predicted_disaster,
                severity=predicted_severity,
                probability=overall_confidence,
                confidence=confidence_level,
                risk_factors=risk_factors,
                recommendations=recommendations,
                model_used="ensemble",
                processing_time_ms=processing_time,
                feature_importance=feature_importance,
                uncertainty_bounds=(
                    max(0, overall_confidence - 0.1),
                    min(1, overall_confidence + 0.1)
                ),
                metadata={
                    "models_used": len(self.models),
                    "disaster_confidence": disaster_confidence,
                    "severity_confidence": severity_confidence
                }
            )
            
        except Exception as e:
            logger.error(f"❌ Prediction failed: {e}")
            return await self._fallback_prediction(sensor_data)
    
    async def _prepare_prediction_data(self, sensor_data: SensorData) -> np.ndarray:
        """Prepare sensor data for prediction"""
        # Create feature vector
        features = [
            sensor_data.temperature,
            sensor_data.humidity,
            sensor_data.pressure,
            sensor_data.wind_speed,
            sensor_data.precipitation,
            sensor_data.wind_direction,
            sensor_data.seismic_activity,
            sensor_data.ground_moisture,
            sensor_data.soil_stability,
            sensor_data.latitude,
            sensor_data.longitude,
            sensor_data.elevation,
        ]
        
        # Add weather severity index
        temp_norm = abs(sensor_data.temperature - 20) / 40
        humidity_norm = abs(sensor_data.humidity - 50) / 50
        pressure_norm = abs(sensor_data.pressure - 1013) / 200
        wind_norm = sensor_data.wind_speed / 100
        precip_norm = sensor_data.precipitation / 100
        
        weather_severity = (temp_norm + humidity_norm + pressure_norm + wind_norm + precip_norm) / 5
        features.append(weather_severity)
        
        # Scale features
        X = np.array(features).reshape(1, -1)
        if 'main' in self.scalers:
            X = self.scalers['main'].transform(X)
        
        return X
    
    async def _fallback_prediction(self, sensor_data: SensorData) -> PredictionResult:
        """Fallback prediction when ML models are not available"""
        # Simple rule-based prediction
        risk_score = 0
        risk_factors = []
        
        # Temperature risk
        if sensor_data.temperature > 35 or sensor_data.temperature < -10:
            risk_score += 0.3
            risk_factors.append("Extreme temperature conditions")
        
        # Wind risk
        if sensor_data.wind_speed > 50:
            risk_score += 0.4
            risk_factors.append("High wind speeds")
        
        # Precipitation risk
        if sensor_data.precipitation > 50:
            risk_score += 0.3
            risk_factors.append("Heavy precipitation")
        
        # Seismic risk
        if sensor_data.seismic_activity > 0.5:
            risk_score += 0.5
            risk_factors.append("Elevated seismic activity")
        
        # Determine disaster type based on conditions
        if sensor_data.seismic_activity > 0.3:
            disaster_type = DisasterType.EARTHQUAKE
        elif sensor_data.precipitation > 30:
            disaster_type = DisasterType.FLOOD
        elif sensor_data.wind_speed > 40:
            disaster_type = DisasterType.HURRICANE
        elif sensor_data.temperature > 40:
            disaster_type = DisasterType.WILDFIRE
        else:
            disaster_type = DisasterType.FLOOD  # Default
        
        # Determine severity
        if risk_score > 0.8:
            severity = SeverityLevel.CRITICAL
        elif risk_score > 0.6:
            severity = SeverityLevel.HIGH
        elif risk_score > 0.4:
            severity = SeverityLevel.MODERATE
        else:
            severity = SeverityLevel.LOW
        
        # Confidence based on risk score
        confidence = min(risk_score + 0.2, 0.9)
        
        if confidence < 0.3:
            confidence_level = PredictionConfidence.VERY_LOW
        elif confidence < 0.5:
            confidence_level = PredictionConfidence.LOW
        elif confidence < 0.7:
            confidence_level = PredictionConfidence.MODERATE
        elif confidence < 0.9:
            confidence_level = PredictionConfidence.HIGH
        else:
            confidence_level = PredictionConfidence.VERY_HIGH
        
        recommendations = await self._generate_recommendations(disaster_type, severity)
        
        return PredictionResult(
            disaster_type=disaster_type,
            severity=severity,
            probability=confidence,
            confidence=confidence_level,
            risk_factors=risk_factors,
            recommendations=recommendations,
            model_used="rule_based_fallback",
            processing_time_ms=5.0,
            feature_importance={},
            uncertainty_bounds=(max(0, confidence - 0.2), min(1, confidence + 0.2)),
            metadata={"fallback_mode": True, "risk_score": risk_score}
        )
    
    async def _generate_risk_factors(self, sensor_data: SensorData, disaster_type: DisasterType) -> List[str]:
        """Generate risk factors based on sensor data and predicted disaster"""
        factors = []
        
        if sensor_data.temperature > 35:
            factors.append("Extreme high temperature")
        elif sensor_data.temperature < -10:
            factors.append("Extreme low temperature")
        
        if sensor_data.wind_speed > 50:
            factors.append("Dangerous wind speeds")
        
        if sensor_data.precipitation > 50:
            factors.append("Heavy rainfall")
        
        if sensor_data.seismic_activity > 0.3:
            factors.append("Seismic activity detected")
        
        if sensor_data.ground_moisture > 0.8:
            factors.append("Saturated ground conditions")
        
        if sensor_data.pressure < 980:
            factors.append("Low atmospheric pressure")
        
        return factors
    
    async def _generate_recommendations(self, disaster_type: DisasterType, severity: SeverityLevel) -> List[str]:
        """Generate recommendations based on disaster type and severity"""
        base_recommendations = {
            DisasterType.EARTHQUAKE: [
                "Drop, Cover, and Hold On",
                "Stay away from windows and heavy objects",
                "If outdoors, move away from buildings"
            ],
            DisasterType.FLOOD: [
                "Move to higher ground immediately",
                "Avoid walking or driving through flood water",
                "Stay informed through official channels"
            ],
            DisasterType.HURRICANE: [
                "Secure loose objects outdoors",
                "Stay indoors and away from windows",
                "Have emergency supplies ready"
            ],
            DisasterType.WILDFIRE: [
                "Evacuate if advised by authorities",
                "Close all windows and doors",
                "Have evacuation route planned"
            ],
            DisasterType.TORNADO: [
                "Seek shelter in lowest floor interior room",
                "Stay away from windows",
                "Cover yourself with blankets or mattress"
            ]
        }
        
        recommendations = base_recommendations.get(disaster_type, [
            "Stay alert and follow official guidance",
            "Have emergency supplies ready",
            "Stay informed through official channels"
        ])
        
        # Add severity-specific recommendations
        if severity in [SeverityLevel.HIGH, SeverityLevel.CRITICAL]:
            recommendations.extend([
                "Consider immediate evacuation",
                "Contact emergency services if needed",
                "Ensure family members are accounted for"
            ])
        
        return recommendations
    
    async def _save_models(self):
        """Save trained models to disk"""
        try:
            # Save models
            for model_name, model in self.models.items():
                model_path = self.model_dir / f"{model_name}.pkl"
                joblib.dump(model, model_path)
            
            # Save scalers and encoders
            for scaler_name, scaler in self.scalers.items():
                scaler_path = self.model_dir / f"scaler_{scaler_name}.pkl"
                joblib.dump(scaler, scaler_path)
            
            for encoder_name, encoder in self.encoders.items():
                encoder_path = self.model_dir / f"encoder_{encoder_name}.pkl"
                joblib.dump(encoder, encoder_path)
            
            # Save metrics
            metrics_path = self.model_dir / "metrics.json"
            metrics_dict = {}
            for model_name, metrics in self.metrics.items():
                metrics_dict[model_name] = {
                    "accuracy": metrics.accuracy,
                    "precision": metrics.precision,
                    "recall": metrics.recall,
                    "f1_score": metrics.f1_score,
                    "training_time": metrics.training_time,
                    "prediction_time": metrics.prediction_time,
                    "model_size_mb": metrics.model_size_mb,
                    "last_trained": metrics.last_trained.isoformat(),
                    "training_samples": metrics.training_samples
                }
            
            with open(metrics_path, 'w') as f:
                json.dump(metrics_dict, f, indent=2)
            
            logger.info(f"✅ Models saved to {self.model_dir}")
            
        except Exception as e:
            logger.error(f"❌ Failed to save models: {e}")
    
    async def load_models(self):
        """Load trained models from disk"""
        try:
            # Load models
            for model_file in self.model_dir.glob("*.pkl"):
                if model_file.stem.startswith(('scaler_', 'encoder_')):
                    continue
                
                model = joblib.load(model_file)
                self.models[model_file.stem] = model
            
            # Load scalers
            for scaler_file in self.model_dir.glob("scaler_*.pkl"):
                scaler_name = scaler_file.stem.replace('scaler_', '')
                scaler = joblib.load(scaler_file)
                self.scalers[scaler_name] = scaler
            
            # Load encoders
            for encoder_file in self.model_dir.glob("encoder_*.pkl"):
                encoder_name = encoder_file.stem.replace('encoder_', '')
                encoder = joblib.load(encoder_file)
                self.encoders[encoder_name] = encoder
            
            # Load metrics
            metrics_path = self.model_dir / "metrics.json"
            if metrics_path.exists():
                with open(metrics_path, 'r') as f:
                    metrics_dict = json.load(f)
                
                for model_name, metrics_data in metrics_dict.items():
                    self.metrics[model_name] = ModelMetrics(
                        accuracy=metrics_data["accuracy"],
                        precision=metrics_data["precision"],
                        recall=metrics_data["recall"],
                        f1_score=metrics_data["f1_score"],
                        training_time=metrics_data["training_time"],
                        prediction_time=metrics_data["prediction_time"],
                        model_size_mb=metrics_data["model_size_mb"],
                        last_trained=datetime.fromisoformat(metrics_data["last_trained"]),
                        training_samples=metrics_data["training_samples"]
                    )
            
            logger.info(f"✅ Loaded {len(self.models)} models from {self.model_dir}")
            
        except Exception as e:
            logger.error(f"❌ Failed to load models: {e}")

class AIDisasterPredictionEngine:
    """Main AI prediction engine with CSV processing capabilities"""
    
    def __init__(self):
        self.csv_processor = CSVDataProcessor()
        self.model_manager = MLModelManager()
        self.is_initialized = False
    
    async def initialize(self):
        """Initialize the prediction engine"""
        try:
            # Load existing models
            await self.model_manager.load_models()
            
            self.is_initialized = True
            logger.info("🤖 AI Prediction Engine initialized")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize AI engine: {e}")
            raise
    
    async def train_from_csv(self, csv_file_path: str) -> Dict[str, Any]:
        """Train models from CSV data"""
        try:
            # Process CSV
            df, processing_report = await self.csv_processor.process_csv_file(csv_file_path)
            
            if len(df) < 100:
                raise ValueError("Insufficient data for training (minimum 100 samples required)")
            
            # Train models
            training_metrics = await self.model_manager.train_models(df)
            
            return {
                "success": True,
                "processing_report": processing_report,
                "training_metrics": {
                    name: {
                        "accuracy": metrics.accuracy,
                        "f1_score": metrics.f1_score,
                        "training_time": metrics.training_time,
                        "training_samples": metrics.training_samples
                    }
                    for name, metrics in training_metrics.items()
                },
                "models_trained": len(training_metrics)
            }
            
        except Exception as e:
            logger.error(f"❌ Training from CSV failed: {e}")
            raise
    
    async def predict_disaster(self, sensor_data: SensorData) -> PredictionResult:
        """Predict disaster using trained models"""
        if not self.is_initialized:
            await self.initialize()
        
        return await self.model_manager.predict(sensor_data)
    
    async def get_model_status(self) -> Dict[str, Any]:
        """Get status of all models"""
        return {
            "models_loaded": len(self.model_manager.models),
            "models_available": list(self.model_manager.models.keys()),
            "metrics": {
                name: {
                    "accuracy": metrics.accuracy,
                    "f1_score": metrics.f1_score,
                    "last_trained": metrics.last_trained.isoformat(),
                    "training_samples": metrics.training_samples
                }
                for name, metrics in self.model_manager.metrics.items()
            },
            "ml_libraries_available": ML_AVAILABLE
        }

# Global instance
ai_prediction_engine = AIDisasterPredictionEngine()
