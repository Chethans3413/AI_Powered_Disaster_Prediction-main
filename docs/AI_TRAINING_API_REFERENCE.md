# AI Training API - Quick Reference Card

Base URL: http://localhost:8000/api/v1/ai-training
Authentication: Bearer Token (Admin JWT)

## Upload & Preprocessing

POST /datasets/upload-clean
Upload CSV with automatic preprocessing

Form Data:
- file: CSV File
- disaster_type: cyclone, flood, wildfire, earthquake
- apply_lemmatization: true/false
- remove_outliers: true/false
- outlier_method: iqr or zscore
- normalize_method: none, minmax, zscore

Response includes:
- dataset_id (save this!)
- preprocessing_report
- data_quality_score (0-100)
- ready_for_training (boolean)

## Quick Training

POST /train/quick-start
Start training with one click

Form Data:
- dataset_id: from upload
- disaster_type: cyclone, flood, wildfire, earthquake
- model_type: cnn, lstm, random_forest, xgboost, svm
- epochs: 50 (default)
- batch_size: 32 (default)

Response includes:
- job_id (save this!)
- status_url
- estimated_duration

## Monitor Training

GET /jobs/{job_id}
Check training progress

Response includes:
- status: pending, in_progress, completed, failed
- progress: 0-100%
- current_epoch / total_epochs
- metrics: accuracy, loss, val_accuracy, val_loss

## Validate Dataset

GET /preprocessing/validate
Validate CSV structure before uploading

Form Data:
- file: CSV File
- disaster_type: cyclone, flood, wildfire, earthquake

Response includes:
- is_valid (boolean)
- issues (array of problems)
- recommendations
- column_analysis

## List Datasets

GET /datasets?disaster_type=flood
List all uploaded datasets

## List Training Jobs

GET /jobs?status=in_progress
List training jobs with optional status filter

## Deploy Model

POST /models/{model_id}/deploy
Deploy trained model to production

## Example Workflow

1. Validate: GET /preprocessing/validate
2. Upload & Clean: POST /datasets/upload-clean
   - Get dataset_id from response
3. Quick Train: POST /train/quick-start
   - Get job_id from response
4. Monitor: GET /jobs/{job_id}
   - Poll every 5-10 seconds
5. Deploy: POST /models/{model_id}/deploy

## Admin Authentication

POST /api/v1/auth/login
Body: {"username": "admin", "password": "Admin@123"}
Response: {"access_token": "...", "token_type": "bearer"}

Use token in headers:
Authorization: Bearer YOUR_ACCESS_TOKEN
