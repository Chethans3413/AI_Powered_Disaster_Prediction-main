"""
Model Health Agent
------------------
Runs daily to monitor trained ML model accuracy drift.
If any model's accuracy drops below the configured threshold,
it automatically triggers a retraining job.
"""

import os
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

ACCURACY_THRESHOLD = float(os.getenv("MODEL_ACCURACY_THRESHOLD", "0.70"))
MODELS_DIR = Path("./ai_models/trained")
REGISTRY_FILE = MODELS_DIR / "model_registry.json"


def _load_registry() -> Dict[str, Any]:
    """Load model registry JSON."""
    if REGISTRY_FILE.exists():
        try:
            with open(REGISTRY_FILE) as f:
                return json.load(f)
        except Exception:
            pass
    return {}


def _save_registry(registry: Dict[str, Any]):
    """Save model registry JSON."""
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    with open(REGISTRY_FILE, "w") as f:
        json.dump(registry, f, indent=2, default=str)


def _get_model_file_sizes() -> Dict[str, int]:
    """Check which model files exist and their sizes (proxy for model quality)."""
    model_files = {
        "flood": "flood_model.joblib",
        "earthquake": "earthquake_model.joblib",
        "hurricane_dt": "hurricane_dt.joblib",
        "fire_rf": "fire_rf.joblib",
    }
    sizes = {}
    for name, filename in model_files.items():
        path = MODELS_DIR / filename
        if path.exists():
            sizes[name] = path.stat().st_size
        else:
            sizes[name] = 0
    return sizes


async def _trigger_retrain(disaster_type: str, reason: str, st) -> bool:
    """Trigger a background retraining job for the given disaster type."""
    try:
        from backend.app.services.ai_training_service import AITrainingService
        service = AITrainingService()

        model_type_map = {
            "flood": "random_forest",
            "earthquake": "random_forest",
            "hurricane": "cnn",
            "fire": "cnn",
        }
        model_type = model_type_map.get(disaster_type, "random_forest")

        # Use BackgroundTasks-compatible call
        result = await service.start_training(
            disaster_type=disaster_type,
            model_type=model_type,
            dataset_path=None,   # Will use existing dataset
            epochs=50,
            batch_size=32,
            learning_rate=0.001,
            validation_split=0.2,
            use_augmentation=True,
            hyperparameters={},
            started_by="ModelHealthAgent",
            background_tasks=None,
        )
        st.log(f"🔄 Retrain triggered for {disaster_type}: job_id={result.get('job_id')} | reason: {reason}")
        return True
    except Exception as exc:
        st.log(f"Failed to trigger retrain for {disaster_type}: {exc}")
        return False


async def run(st) -> None:
    """Main entry called by orchestrator daily."""
    st.log("Checking ML model health…")

    registry = _load_registry()
    file_sizes = _get_model_file_sizes()

    models_checked = 0
    retrains_triggered = 0

    for model_name, size in file_sizes.items():
        models_checked += 1
        model_info = registry.get(model_name, {})
        last_accuracy = model_info.get("accuracy", 1.0)
        last_trained = model_info.get("trained_at", "never")

        # Update file size in registry
        registry.setdefault(model_name, {})
        registry[model_name]["file_size_bytes"] = size
        registry[model_name]["checked_at"] = datetime.utcnow().isoformat()

        if size == 0:
            st.log(f"⚠️  Model '{model_name}' not found — scheduling initial training")
            disaster_type = model_name.replace("_dt", "").replace("_rf", "")
            triggered = await _trigger_retrain(disaster_type, "model file missing", st)
            if triggered:
                retrains_triggered += 1
            continue

        if last_accuracy < ACCURACY_THRESHOLD:
            st.log(
                f"⚠️  Model '{model_name}' accuracy ({last_accuracy:.1%}) below threshold "
                f"({ACCURACY_THRESHOLD:.1%}) — triggering retrain"
            )
            disaster_type = model_name.replace("_dt", "").replace("_rf", "")
            triggered = await _trigger_retrain(disaster_type, f"accuracy {last_accuracy:.1%} < threshold", st)
            if triggered:
                retrains_triggered += 1
        else:
            st.log(f"✅ Model '{model_name}' healthy — accuracy: {last_accuracy:.1%}, trained: {last_trained}")

    _save_registry(registry)
    st.log(f"Health check complete: {models_checked} models checked, {retrains_triggered} retrains triggered")
