"""
ai_models/
----------
Root launcher and storage directory for the AI backend.

Structure:
  trained/       - Trained model files (.joblib, .h5)
                   earthquake_model.joblib, fire_rf.joblib,
                   flood_model.joblib, hurricane_dt.joblib
  datasets/      - Uploaded training datasets (.csv)
  run_backend.py - Launcher: sets GPU env, adds project root to sys.path,
                   starts uvicorn on port 8000

The actual ML predictor source code lives in:
  backend/app/models/   (flood, earthquake, hurricane, fire predictors)

The trained binary files are loaded from: ai_models/trained/
"""