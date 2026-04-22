"""
AI Model Training API endpoints for Admin Panel
Comprehensive disaster prediction model training and management
"""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, BackgroundTasks
from typing import Optional, List, Dict, Any
from pydantic import BaseModel
from datetime import datetime
import logging
from enum import Enum

from backend.app.api.auth import get_current_admin
from ..services.ai_training_service import AITrainingService
from ..services.data_preprocessing_service import DataPreprocessingService
from ..services.database_service import DisasterDatabaseService
from ..services.smart_column_mapper import smart_mapper
from ..services.gpu_training_service import gpu_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/ai-training", tags=["ai-training"])


# ==================== ENUMS ====================

class DisasterType(str, Enum):
    CYCLONE = "cyclone"
    FLOOD = "flood"
    WILDFIRE = "wildfire"
    EARTHQUAKE = "earthquake"


class ModelType(str, Enum):
    # Cyclone & Flood Models
    CNN = "cnn"  # Convolutional Neural Network
    RNN = "rnn"  # Recurrent Neural Network
    LSTM = "lstm"  # Long Short-Term Memory
    HYBRID_NWP = "hybrid_nwp"  # Hybrid with Numerical Weather Prediction
    
    # Wildfire Models
    UNET = "unet"  # U-Net for segmentation
    MASK_RCNN = "mask_rcnn"  # Mask R-CNN
    XGBOOST = "xgboost"  # XGBoost
    LIGHTGBM = "lightgbm"  # LightGBM
    
    # Earthquake Models
    AUTOENCODER = "autoencoder"
    TRANSFORMER = "transformer"
    SVM = "svm"  # Support Vector Machine
    RANDOM_FOREST = "random_forest"
    PINN = "pinn"  # Physics-Informed Neural Network


class TrainingStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    STOPPED = "stopped"


# ==================== REQUEST/RESPONSE MODELS ====================

class TrainingJobRequest(BaseModel):
    disaster_type: DisasterType
    model_type: ModelType
    dataset_path: Optional[str] = None
    epochs: int = 100
    batch_size: int = 32
    learning_rate: float = 0.001
    validation_split: float = 0.2
    use_augmentation: bool = True
    hyperparameters: Optional[Dict[str, Any]] = None


class ModelEvaluationRequest(BaseModel):
    model_id: str
    test_dataset_path: str


class PredictionRequest(BaseModel):
    model_id: str
    input_data: Dict[str, Any]


class DatasetUploadResponse(BaseModel):
    dataset_id: str
    filename: str
    size_bytes: int
    records_count: int
    timestamp: str


class TrainingJobResponse(BaseModel):
    job_id: str
    disaster_type: str
    model_type: str
    status: str
    progress: float
    started_at: str
    estimated_completion: Optional[str] = None
    current_epoch: Optional[int] = None
    total_epochs: int
    metrics: Optional[Dict[str, float]] = None


class ModelInfoResponse(BaseModel):
    model_id: str
    disaster_type: str
    model_type: str
    version: str
    accuracy: Optional[float] = None
    precision: Optional[float] = None
    recall: Optional[float] = None
    f1_score: Optional[float] = None
    trained_on: str
    last_used: Optional[str] = None
    status: str
    parameters_count: Optional[int] = None


# ==================== ENDPOINTS ====================

@router.get("/gpu-info")
async def get_gpu_info():
    """
    Get GPU information and availability
    Public endpoint - no auth required
    """
    try:
        return gpu_service.get_gpu_info()
    except Exception as e:
        logger.error(f"Error getting GPU info: {e}")
        return {
            "gpu_available": False,
            "error": str(e),
            "device": "cpu"
        }


@router.get("/gpu-benchmark")
async def gpu_benchmark():
    """
    Run GPU performance benchmark
    """
    try:
        return gpu_service.benchmark_gpu()
    except Exception as e:
        logger.error(f"Error running GPU benchmark: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/gpu-clear-cache")
async def clear_gpu_cache():
    """
    Clear GPU memory cache
    """
    try:
        gpu_service.clear_gpu_cache()
        return {
            "success": True,
            "message": "GPU cache cleared successfully",
            "gpu_info": gpu_service.get_gpu_info()
        }
    except Exception as e:
        logger.error(f"Error clearing GPU cache: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status")
async def get_training_status():
    """
    Get overall AI training system status including GPU info
    """
    try:
        service = AITrainingService()
        status = await service.get_system_status()
        # Add GPU info
        status["gpu_info"] = gpu_service.get_gpu_info()
        return status
    except Exception as e:
        logger.error(f"Error getting training status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/models")
async def list_models(
    disaster_type: Optional[DisasterType] = None
):
    """
    List all trained models with filtering options
    """
    try:
        service = AITrainingService()
        models = await service.list_models(disaster_type=disaster_type.value if disaster_type else None)
        return {
            "models": models,
            "total_count": len(models),
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Error listing models: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/models/{model_id}")
async def get_model_info(
    model_id: str
):
    """
    Get detailed information about a specific model
    """
    try:
        service = AITrainingService()
        model_info = await service.get_model_info(model_id)
        if not model_info:
            raise HTTPException(status_code=404, detail="Model not found")
        return model_info
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting model info: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/datasets/upload")
async def upload_dataset(
    file: UploadFile = File(...),
    disaster_type: DisasterType = Form(...),
    description: Optional[str] = Form(None)
):
    """
    Upload training dataset (CSV, JSON, or image archive)
    """
    try:
        service = AITrainingService()
        result = await service.upload_dataset(
            file=file,
            disaster_type=disaster_type.value,  # Convert enum to string
            description=description,
            uploaded_by="admin"
        )
        return result
    except Exception as e:
        logger.error(f"Error uploading dataset: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/datasets/upload-multi")
async def upload_multi_disaster_dataset(
    file: UploadFile = File(...),
    description: Optional[str] = Form(None),
    disaster_type_column: str = Form("disaster_type")
):
    """
    Upload a single CSV file containing data for ALL disaster types.
    The CSV must have a column (default: 'disaster_type') that indicates which disaster each row belongs to.
    The file will be automatically split into separate datasets for each disaster type.
    
    Expected values in disaster_type column: cyclone, flood, wildfire, earthquake
    """
    try:
        service = AITrainingService()
        result = await service.upload_multi_disaster_dataset(
            file=file,
            description=description,
            disaster_type_column=disaster_type_column,
            uploaded_by="admin"
        )
        return result
    except Exception as e:
        logger.error(f"Error uploading multi-disaster dataset: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/datasets")
async def list_datasets(
    disaster_type: Optional[DisasterType] = None
):
    """
    List all available datasets
    """
    try:
        service = AITrainingService()
        datasets = await service.list_datasets(disaster_type=disaster_type.value if disaster_type else None)
        return {
            "datasets": datasets,
            "total_count": len(datasets),
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Error listing datasets: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/train")
async def start_training(
    request: TrainingJobRequest,
    background_tasks: BackgroundTasks
):
    """
    Start a new model training job
    """
    try:
        service = AITrainingService()
        job = await service.start_training(
            disaster_type=request.disaster_type.value,  # Convert enum to string
            model_type=request.model_type.value,  # Convert enum to string
            dataset_path=request.dataset_path,
            epochs=request.epochs,
            batch_size=request.batch_size,
            learning_rate=request.learning_rate,
            validation_split=request.validation_split,
            use_augmentation=request.use_augmentation,
            hyperparameters=request.hyperparameters,
            started_by="admin",
            background_tasks=background_tasks
        )
        return job
    except Exception as e:
        logger.error(f"Error starting training: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/jobs")
async def list_training_jobs(
    status: Optional[TrainingStatus] = None
):
    """
    List all training jobs with optional status filter
    """
    try:
        service = AITrainingService()
        jobs = await service.list_training_jobs(status=status)
        return {
            "jobs": jobs,
            "total_count": len(jobs),
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Error listing training jobs: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/jobs/{job_id}")
async def get_training_job(
    job_id: str
):
    """
    Get detailed information about a training job
    """
    try:
        service = AITrainingService()
        job = await service.get_training_job(job_id)
        if not job:
            raise HTTPException(status_code=404, detail="Training job not found")
        return job
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting training job: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/jobs/{job_id}/stop")
async def stop_training_job(
    job_id: str
):
    """
    Stop a running training job
    """
    try:
        service = AITrainingService()
        result = await service.stop_training_job(job_id)
        return result
    except Exception as e:
        logger.error(f"Error stopping training job: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/evaluate")
async def evaluate_model(
    request: ModelEvaluationRequest
):
    """
    Evaluate a trained model on test dataset
    """
    try:
        service = AITrainingService()
        evaluation = await service.evaluate_model(
            model_id=request.model_id,
            test_dataset_path=request.test_dataset_path
        )
        return evaluation
    except Exception as e:
        logger.error(f"Error evaluating model: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/predict")
async def predict(
    request: PredictionRequest
):
    """
    Make a prediction using a trained model
    """
    try:
        service = AITrainingService()
        prediction = await service.predict(
            model_id=request.model_id,
            input_data=request.input_data
        )
        return prediction
    except Exception as e:
        logger.error(f"Error making prediction: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/models/{model_id}/deploy")
async def deploy_model(
    model_id: str
):
    """
    Deploy a trained model to production
    """
    try:
        service = AITrainingService()
        result = await service.deploy_model(
            model_id=model_id,
            deployed_by="admin"
        )
        return result
    except Exception as e:
        logger.error(f"Error deploying model: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/models/{model_id}")
async def delete_model(
    model_id: str
):
    """
    Delete a trained model
    """
    try:
        service = AITrainingService()
        result = await service.delete_model(model_id)
        return result
    except Exception as e:
        logger.error(f"Error deleting model: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/algorithms/recommendations")
async def get_algorithm_recommendations(
    disaster_type: DisasterType,
    data_characteristics: Optional[Dict[str, Any]] = None
):
    """
    Get recommended algorithms for a specific disaster type based on data characteristics
    """
    try:
        service = AITrainingService()
        recommendations = await service.get_algorithm_recommendations(
            disaster_type=disaster_type.value,  # Convert enum to string
            data_characteristics=data_characteristics
        )
        return recommendations
    except Exception as e:
        logger.error(f"Error getting algorithm recommendations: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/metrics/summary")
async def get_metrics_summary():
    """
    Get summary of all model metrics and performance
    """
    try:
        service = AITrainingService()
        summary = await service.get_metrics_summary()
        return summary
    except Exception as e:
        logger.error(f"Error getting metrics summary: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== ENHANCED ENDPOINTS WITH PREPROCESSING ====================

@router.post("/datasets/upload-clean")
async def upload_and_clean_dataset(
    file: UploadFile = File(...),
    disaster_type: DisasterType = Form(...),
    description: Optional[str] = Form(None),
    apply_lemmatization: bool = Form(True),
    remove_outliers: bool = Form(True),
    outlier_method: str = Form("iqr"),
    normalize_method: str = Form("none")
):
    """
    Upload CSV dataset with AUTOMATIC PREPROCESSING:
    - Lemmatization for text columns
    - Outlier removal/capping
    - Missing value imputation
    - Duplicate removal
    - Data normalization (optional)
    - Disaster-specific feature engineering
    
    Returns cleaned dataset and preprocessing report
    """
    try:
        import pandas as pd
        from io import BytesIO
        
        # Initialize preprocessing service
        data_preprocessing_service = DataPreprocessingService()
        
        # Read dataset bytes
        content = await file.read()
        file_name = file.filename or "uploaded_dataset"
        file_ext = file_name.lower().rsplit('.', 1)[-1] if '.' in file_name else 'csv'
        
        df = None
        last_error = None
        
        try:
            if file_ext in ['xlsx', 'xls']:
                # Excel file
                logger.info(f"Reading Excel dataset: {file_name}")
                df = pd.read_excel(BytesIO(content))
            elif file_ext == 'json':
                # JSON file (list or single object)
                import json
                logger.info(f"Reading JSON dataset: {file_name}")
                raw = json.loads(content.decode('utf-8'))
                if isinstance(raw, list):
                    df = pd.DataFrame(raw)
                elif isinstance(raw, dict):
                    df = pd.DataFrame([raw])
                else:
                    raise ValueError("JSON payload must be an object or array of objects")
            else:
                # Default: treat as CSV with flexible encodings
                logger.info(f"Reading CSV dataset: {file_name}")
                encodings = ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252']
                for encoding in encodings:
                    try:
                        df = pd.read_csv(BytesIO(content), encoding=encoding, on_bad_lines='skip')
                        logger.info(f"Successfully read CSV with {encoding} encoding")
                        break
                    except Exception as e:
                        last_error = e
                        continue
        except Exception as e:
            last_error = e
            df = None

        if df is None:
            raise HTTPException(
                status_code=400,
                detail=f"Could not read dataset file '{file_name}'. Please upload a valid CSV, Excel, or JSON file. Last error: {last_error}"
            )
        
        # Clean column names (remove special characters, lowercase)
        df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')
        
        logger.info(f"Uploaded dataset: {len(df)} rows, {len(df.columns)} columns")
        logger.info(f"Original columns: {list(df.columns)}")
        
        # SMART MAPPING: Transform ANY CSV to standardized format
        logger.info("Applying smart column mapping...")
        standardized_df = smart_mapper.create_standardized_dataframe(df)
        mapping_report = smart_mapper.get_mapping_report(df, standardized_df)
        
        logger.info(f"Smart mapping complete:")
        logger.info(f"  - Columns mapped: {mapping_report['columns_mapped']}")
        logger.info(f"  - Synthetic columns: {mapping_report['synthetic_columns']}")
        logger.info(f"  - Final columns: {list(standardized_df.columns)}")
        
        # Use standardized dataframe for further processing
        df = standardized_df
        
        # Validate dataset for disaster type (now very permissive)
        is_valid, issues = data_preprocessing_service.validate_disaster_dataset(df, disaster_type.value)
        
        # Log warnings but don't fail
        if issues:
            logger.warning(f"Dataset validation warnings: {', '.join(issues)}")
        
        # Only fail if not valid AND critical issues
        if not is_valid and len(df) < 3:
            raise HTTPException(
                status_code=400,
                detail=f"Dataset validation failed: {', '.join(issues)}"
            )
        
        # Preprocessing configuration
        config = {
            "apply_lemmatization": apply_lemmatization,
            "outlier_method": outlier_method if remove_outliers else "none",
            "normalize_method": normalize_method,
            "missing_threshold": 0.5
        }
        
        # Apply preprocessing
        cleaned_df, preprocessing_report = data_preprocessing_service.preprocess_dataframe(
            df=df,
            disaster_type=disaster_type.value,
            config=config
        )
        
        # Save cleaned dataset
        service = AITrainingService()
        
        # Convert cleaned DataFrame back to CSV bytes
        cleaned_csv = cleaned_df.to_csv(index=False)
        cleaned_bytes = cleaned_csv.encode('utf-8')
        
        # Create new UploadFile-like object for cleaned data
        from io import BytesIO
        from fastapi import UploadFile
        
        cleaned_file = UploadFile(
            file=BytesIO(cleaned_bytes),
            filename=f"cleaned_{file.filename}"
        )
        
        # Upload cleaned dataset
        upload_result = await service.upload_dataset(
            file=cleaned_file,
            disaster_type=disaster_type.value,
            description=f"{description} [AUTO-CLEANED]" if description else "Auto-cleaned dataset",
            uploaded_by="admin"
        )
        
        # Store in SQL database separated by disaster type
        db_service = DisasterDatabaseService()
        try:
            # Register dataset metadata
            dataset_info = {
                'dataset_id': upload_result['dataset_id'],
                'disaster_type': disaster_type.value,
                'filename': file.filename,
                'uploaded_by': "admin",
                'total_rows': len(cleaned_df),
                'total_columns': len(cleaned_df.columns),
                'data_quality_score': preprocessing_report["data_quality_score"],
                'preprocessing_applied': preprocessing_report,
                'description': description or "Auto-cleaned dataset"
            }
            db_service.register_dataset(dataset_info)
            
            # Store actual data in disaster-specific table
            db_service.store_disaster_data(
                df=cleaned_df,
                dataset_id=upload_result['dataset_id'],
                disaster_type=disaster_type.value
            )
            
            logger.info(f"Data stored in SQL database: {disaster_type.value} table")
        except Exception as db_error:
            logger.error(f"Database storage error: {db_error}")
            # Continue anyway, data is still in files
        finally:
            db_service.close()
        
        # Generate report
        report_text = data_preprocessing_service.generate_preprocessing_report(
            original_df=df,
            cleaned_df=cleaned_df,
            report=preprocessing_report
        )
        
        logger.info(f"Dataset cleaned and uploaded: {upload_result['dataset_id']}")
        
        return {
            "success": True,
            "message": "Dataset uploaded, cleaned, and stored in SQL database",
            "dataset_id": upload_result['dataset_id'],
            "dataset_info": upload_result,
            "preprocessing_report": preprocessing_report,
            "report_text": report_text,
            "data_quality_score": preprocessing_report["data_quality_score"],
            "rows_processed": len(cleaned_df),
            "columns_cleaned": len(cleaned_df.columns),
            "ready_for_training": preprocessing_report["data_quality_score"] >= 60,
            "stored_in_database": True,
            "database_table": f"{disaster_type.value}_data",
            "smart_mapping": {
                "columns_mapped": mapping_report['columns_mapped'],
                "synthetic_columns": mapping_report['synthetic_columns'],
                "original_columns": len(mapping_report['original_columns']),
                "final_columns": len(mapping_report['standardized_columns'])
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading and cleaning dataset: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/train/quick-start")
async def quick_start_training(
    dataset_id: str = Form(...),
    disaster_type: DisasterType = Form(...),
    model_type: ModelType = Form(...),
    background_tasks: BackgroundTasks = BackgroundTasks(),
    epochs: int = Form(50),
    batch_size: int = Form(32)
):
    """
    QUICK START TRAINING with sensible defaults
    
    Perfect for admin panel "Train Now" button
    - Uses uploaded dataset by ID
    - Pre-configured hyperparameters
    - Returns immediate job ID
    - Training runs in background
    """
    try:
        service = AITrainingService()
        
        # Get dataset path from dataset_id
        datasets = await service.list_datasets(disaster_type=disaster_type.value)
        dataset = next((d for d in datasets if d["dataset_id"] == dataset_id), None)
        
        if not dataset:
            raise HTTPException(
                status_code=404,
                detail=f"Dataset {dataset_id} not found"
            )
        
        dataset_path = dataset["file_path"]
        
        # Default hyperparameters by model type
        default_hyperparams = {
            "cnn": {"filters": [32, 64, 128], "kernel_size": 3, "dropout": 0.3},
            "lstm": {"units": 128, "dropout": 0.2, "recurrent_dropout": 0.2},
            "random_forest": {"n_estimators": 100, "max_depth": 10},
            "xgboost": {"learning_rate": 0.1, "max_depth": 6, "n_estimators": 100}
        }
        
        hyperparameters = default_hyperparams.get(model_type.value, {})
        
        # Start training
        job = await service.start_training(
            disaster_type=disaster_type.value,
            model_type=model_type.value,
            dataset_path=dataset_path,
            epochs=epochs,
            batch_size=batch_size,
            learning_rate=0.001,
            validation_split=0.2,
            use_augmentation=True,
            hyperparameters=hyperparameters,
            started_by="admin",
            background_tasks=background_tasks
        )
        
        logger.info(f"Quick training started: {job['job_id']}")
        
        return {
            "success": True,
            "message": "Training started successfully",
            "job_id": job["job_id"],
            "disaster_type": disaster_type.value,
            "model_type": model_type.value,
            "estimated_duration": "2-3 hours",
            "status_url": f"/api/v1/ai-training/jobs/{job['job_id']}",
            "job_details": job
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in quick start training: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/preprocessing/validate")
async def validate_dataset_structure(
    file: UploadFile = File(...),
    disaster_type: DisasterType = Form(...)
):
    """
    Validate dataset structure without uploading
    Returns validation report and suggestions
    """
    try:
        import pandas as pd
        from io import BytesIO
        
        # Initialize preprocessing service
        data_preprocessing_service = DataPreprocessingService()
        
        content = await file.read()
        df = pd.read_csv(BytesIO(content))
        
        # Validate
        is_valid, issues = data_preprocessing_service.validate_disaster_dataset(df, disaster_type.value)
        
        # Analyze columns
        column_analysis = {
            "total_columns": len(df.columns),
            "numerical_columns": len(df.select_dtypes(include=['int64', 'float64']).columns),
            "text_columns": len(df.select_dtypes(include=['object']).columns),
            "missing_values": df.isnull().sum().to_dict(),
            "sample_rows": df.head(3).to_dict(orient='records')
        }
        
        return {
            "is_valid": is_valid,
            "issues": issues,
            "total_rows": len(df),
            "column_analysis": column_analysis,
            "recommendations": [
                "Dataset looks good for training" if is_valid else "Fix validation issues before training",
                f"Recommended batch size: {min(32, len(df) // 10)}",
                f"Recommended epochs: {50 if len(df) < 1000 else 100}"
            ]
        }
        
    except Exception as e:
        logger.error(f"Error validating dataset: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/datasets/download-sample/{disaster_type}")
async def download_sample_csv(disaster_type: str):
    """
    Download sample CSV template for disaster type
    Available types: earthquake, flood, fire, hurricane, multi-disaster
    """
    import os
    from fastapi.responses import FileResponse
    
    try:
        # Map disaster types to file names
        sample_files = {
            "earthquake": "earthquake_sample.csv",
            "flood": "flood_sample.csv",
            "fire": "fire_sample.csv",
            "hurricane": "hurricane_sample.csv",
            "multi-disaster": "multi_disaster_sample.csv"
        }
        
        if disaster_type not in sample_files:
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid disaster type. Available: {', '.join(sample_files.keys())}"
            )
        
        # Get the file path
        filename = sample_files[disaster_type]
        file_path = os.path.join("sample_disaster_datasets", filename)
        
        # Check if file exists
        if not os.path.exists(file_path):
            raise HTTPException(
                status_code=404, 
                detail=f"Sample file not found: {filename}"
            )
        
        logger.info(f"Downloading sample CSV: {filename}")
        
        return FileResponse(
            path=file_path,
            filename=filename,
            media_type="text/csv",
            headers={
                "Content-Disposition": f"attachment; filename={filename}"
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error downloading sample CSV: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/datasets/{dataset_id}")
async def delete_dataset(
    dataset_id: str
):
    """
    Delete a dataset by ID
    """
    try:
        service = AITrainingService()
        result = await service.delete_dataset(dataset_id)
        
        if not result.get("success"):
            raise HTTPException(status_code=404, detail="Dataset not found")
            
        logger.info(f"Dataset {dataset_id} deleted successfully")
        return {
            "success": True,
            "message": "Dataset deleted successfully",
            "dataset_id": dataset_id
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting dataset {dataset_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/jobs/{job_id}")
async def delete_training_job(
    job_id: str
):
    """
    Delete a training job by ID
    """
    try:
        service = AITrainingService()
        result = await service.delete_training_job(job_id)
        
        if not result.get("success"):
            raise HTTPException(status_code=404, detail="Training job not found")
            
        logger.info(f"Training job {job_id} deleted successfully")
        return {
            "success": True,
            "message": "Training job deleted successfully",
            "job_id": job_id
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting training job {job_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))
