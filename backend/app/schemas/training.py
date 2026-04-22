"""
Training Job Schemas
---------------------
Pydantic models for /api/v1/ai-training endpoints.
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


# ── Request Schemas ───────────────────────────────────────────────────────────

class TrainingJobCreate(BaseModel):
    """Start a new model training job."""
    disaster_type: str = Field(..., pattern="^(flood|hurricane|earthquake|fire)$")
    model_type: str = Field(..., description="e.g. RandomForest, XGBoost, LSTM, CNN")
    dataset_filename: str = Field(..., description="Filename of an uploaded dataset in /datasets/")
    hyperparameters: Optional[Dict[str, Any]] = Field(default=None)
    use_gpu: bool = Field(default=True, description="Whether to use GPU training")
    test_split: float = Field(default=0.2, ge=0.05, le=0.5)
    epochs: Optional[int] = Field(default=None, ge=1, le=1000)


class TrainingJobAbortRequest(BaseModel):
    """Abort a running training job."""
    job_id: str
    reason: Optional[str] = None


# ── Response Schemas ──────────────────────────────────────────────────────────

class TrainingMetrics(BaseModel):
    """Training result metrics returned after completion."""
    accuracy: Optional[float] = None
    val_accuracy: Optional[float] = None
    precision: Optional[float] = None
    recall: Optional[float] = None
    f1_score: Optional[float] = None
    loss: Optional[float] = None
    val_loss: Optional[float] = None
    roc_auc: Optional[float] = None
    confusion_matrix: Optional[List[List[int]]] = None


class TrainingJobResponse(BaseModel):
    """Single training job status and results."""
    job_id: str
    disaster_type: str
    model_type: str
    status: str  # pending | running | completed | failed | aborted
    progress: float = Field(default=0.0, ge=0.0, le=100.0)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    duration_seconds: Optional[float] = None
    metrics: Optional[TrainingMetrics] = None
    error_message: Optional[str] = None
    model_saved_path: Optional[str] = None
    dataset_filename: Optional[str] = None
    use_gpu: bool = False


class TrainingJobListResponse(BaseModel):
    """List of all training jobs."""
    jobs: List[TrainingJobResponse]
    total: int
    running: int
    completed: int
    failed: int


class DatasetUploadResponse(BaseModel):
    """Response after uploading a training dataset."""
    success: bool
    filename: str
    file_size_bytes: int
    rows: Optional[int] = None
    columns: Optional[List[str]] = None
    message: str


class ModelInfo(BaseModel):
    """Information about a trained and registered model."""
    model_id: str
    disaster_type: str
    model_type: str
    version: int = 1
    accuracy: Optional[float] = None
    f1_score: Optional[float] = None
    file_path: str
    file_size_bytes: int
    trained_at: Optional[datetime] = None
    deployed: bool = False
    training_job_id: Optional[str] = None


class TrainingStatusResponse(BaseModel):
    """Overall AI training system status."""
    statistics: Dict[str, int]
    gpu_info: Optional[Dict[str, Any]] = None
    active_jobs: List[TrainingJobResponse] = []
