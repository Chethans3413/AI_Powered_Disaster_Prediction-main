# 🚀 AI Training System - Power Upgrade Guide

**Version:** 2.0  
**Last Updated:** November 2024  
**Status:** Production Ready ✅

---

## 📋 Table of Contents

1. [Overview](#overview)
2. [What's New](#whats-new)
3. [Setup & Installation](#setup--installation)
4. [API Endpoints](#api-endpoints)
5. [Admin Panel Integration](#admin-panel-integration)
6. [Local Deployment](#local-deployment)
7. [Usage Examples](#usage-examples)
8. [Database Configuration](#database-configuration)

---

## 🎯 Overview

This upgrade transforms your disaster prediction system into a **powerful, self-training AI platform** with:

✅ **Automated Data Cleaning** - Lemmatization, noise filtering, outlier removal  
✅ **Quick Training Triggers** - One-click training from admin panel  
✅ **Real-time Progress Tracking** - Monitor training jobs live  
✅ **Local Deployment** - No third-party platforms required  
✅ **Production-Ready** - Secure, scalable, and performant  

---

## ✨ What's New

### 1. **Data Preprocessing Service**

**Location:** `backend/app/services/data_preprocessing_service.py`

**Features:**
- **Lemmatization** using spaCy or NLTK
- **Noise Filtering** - Remove outliers using IQR or Z-score
- **Missing Value Imputation** - Smart imputation strategies
- **Duplicate Removal** - Automatic deduplication
- **Feature Engineering** - Disaster-specific features
- **Data Normalization** - MinMax or Z-score normalization
- **Quality Scoring** - 0-100 quality score for datasets

**Processing Pipeline:**
```
Raw CSV → Validation → Missing Values → Duplicates → 
Outliers → Text Lemmatization → Feature Engineering → 
Normalization → Cleaned Dataset
```

### 2. **Enhanced API Endpoints**

#### **POST `/api/v1/ai-training/datasets/upload-clean`**
Upload CSV with automatic preprocessing

**Parameters:**
- `file` - CSV file
- `disaster_type` - cyclone, flood, wildfire, earthquake
- `apply_lemmatization` - true/false
- `remove_outliers` - true/false
- `outlier_method` - "iqr" or "zscore"
- `normalize_method` - "none", "minmax", "zscore"

**Response:**
```json
{
  "success": true,
  "dataset_info": {
    "dataset_id": "dataset_flood_abc123",
    "records_count": 850
  },
  "preprocessing_report": {
    "original_shape": [1000, 15],
    "final_shape": [850, 18],
    "rows_removed": 150,
    "outliers_removed": 85,
    "text_columns_processed": 3,
    "data_quality_score": 87.5
  },
  "ready_for_training": true
}
```

#### **POST `/api/v1/ai-training/train/quick-start`**
Start training with one click

**Parameters:**
- `dataset_id` - ID from upload
- `disaster_type` - cyclone, flood, wildfire, earthquake
- `model_type` - cnn, lstm, random_forest, xgboost, etc.
- `epochs` - 50 (default)
- `batch_size` - 32 (default)

**Response:**
```json
{
  "success": true,
  "job_id": "job_abc123def456",
  "disaster_type": "flood",
  "model_type": "random_forest",
  "estimated_duration": "2-3 hours",
  "status_url": "/api/v1/ai-training/jobs/job_abc123def456"
}
```

#### **GET `/api/v1/ai-training/preprocessing/validate`**
Validate dataset before uploading

### 3. **Local Database Setup**

Your system already uses **SQLite** for local storage:

**Configuration in `.env`:**
```env
# Local SQLite Database (default)
DATABASE_URL=sqlite:///./disaster_data.db

# Or PostgreSQL for production
DATABASE_URL=postgresql://username:password@localhost:5432/disaster_db
```

**Database Location:**
```
DISASTER 2.0/
├── disaster_data.db      # SQLite database
├── ai_models/
│   ├── datasets/         # Uploaded datasets
│   ├── trained/          # Trained models
│   ├── training_jobs.json
│   └── models_registry.json
```

---

## 🔧 Setup & Installation

### Step 1: Install NLP Libraries

```bash
# Activate virtual environment
venv\Scripts\activate  # Windows

# Install updated requirements
pip install -r requirements.txt

# Download spaCy language model
python -m spacy download en_core_web_sm
```

### Step 2: Initialize Directories

```bash
# Backend will create these automatically, but you can pre-create:
mkdir -p ai_models/datasets
mkdir -p ai_models/trained
```

### Step 3: Test Preprocessing Service

```python
# Test script: test_preprocessing.py
from backend.app.services.data_preprocessing_service import data_preprocessing_service
import pandas as pd

# Create sample data
df = pd.DataFrame({
    'latitude': [40.7 + i*0.1 for i in range(100)],
    'longitude': [-74.0 + i*0.1 for i in range(100)],
    'temperature': [25 + i for i in range(100)],
    'humidity': [60 + i*0.5 for i in range(100)]
})

# Preprocess
cleaned_df, report = data_preprocessing_service.preprocess_dataframe(
    df, 
    disaster_type="flood",
    config={"outlier_method": "iqr"}
)

print(f"Quality Score: {report['data_quality_score']}")
```

---

## 🔌 API Endpoints

### Complete Workflow

```
1. VALIDATE → 2. UPLOAD & CLEAN → 3. QUICK START → 4. MONITOR → 5. DEPLOY
```

### 1. **Validate Dataset**

```bash
curl -X POST "http://localhost:8000/api/v1/ai-training/preprocessing/validate" \
  -H "Authorization: Bearer YOUR_ADMIN_TOKEN" \
  -F "file=@flood_data.csv" \
  -F "disaster_type=flood"
```

### 2. **Upload & Clean**

```bash
curl -X POST "http://localhost:8000/api/v1/ai-training/datasets/upload-clean" \
  -H "Authorization: Bearer YOUR_ADMIN_TOKEN" \
  -F "file=@flood_data.csv" \
  -F "disaster_type=flood" \
  -F "apply_lemmatization=true" \
  -F "remove_outliers=true" \
  -F "outlier_method=iqr"
```

**Response includes `dataset_id`** - save this!

### 3. **Quick Start Training**

```bash
curl -X POST "http://localhost:8000/api/v1/ai-training/train/quick-start" \
  -H "Authorization: Bearer YOUR_ADMIN_TOKEN" \
  -F "dataset_id=dataset_flood_abc123" \
  -F "disaster_type=flood" \
  -F "model_type=random_forest" \
  -F "epochs=50"
```

**Response includes `job_id`** - use to monitor progress!

### 4. **Monitor Training**

```bash
curl "http://localhost:8000/api/v1/ai-training/jobs/job_abc123def456" \
  -H "Authorization: Bearer YOUR_ADMIN_TOKEN"
```

### 5. **Deploy Model**

```bash
curl -X POST "http://localhost:8000/api/v1/ai-training/models/model_flood_xyz789/deploy" \
  -H "Authorization: Bearer YOUR_ADMIN_TOKEN"
```

---

## 🖥️ Admin Panel Integration

### React/TypeScript Integration

**1. Upload & Clean Component:**

```typescript
// AITrainingPanel.tsx
const uploadAndClean = async (file: File, disasterType: string) => {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('disaster_type', disasterType);
  formData.append('apply_lemmatization', 'true');
  formData.append('remove_outliers', 'true');
  
  const response = await fetch('/api/v1/ai-training/datasets/upload-clean', {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${adminToken}`
    },
    body: formData
  });
  
  const result = await response.json();
  console.log('Quality Score:', result.data_quality_score);
  console.log('Dataset ID:', result.dataset_info.dataset_id);
  
  return result;
};
```

**2. Quick Train Button:**

```typescript
const quickTrain = async (datasetId: string, disasterType: string, modelType: string) => {
  const formData = new FormData();
  formData.append('dataset_id', datasetId);
  formData.append('disaster_type', disasterType);
  formData.append('model_type', modelType);
  
  const response = await fetch('/api/v1/ai-training/train/quick-start', {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${adminToken}`
    },
    body: formData
  });
  
  const result = await response.json();
  console.log('Training started:', result.job_id);
  
  // Start polling for progress
  pollTrainingProgress(result.job_id);
  
  return result;
};
```

**3. Training Progress Monitor:**

```typescript
const pollTrainingProgress = async (jobId: string) => {
  const interval = setInterval(async () => {
    const response = await fetch(`/api/v1/ai-training/jobs/${jobId}`, {
      headers: { 'Authorization': `Bearer ${adminToken}` }
    });
    
    const job = await response.json();
    
    console.log(`Progress: ${job.progress}%`);
    console.log(`Epoch: ${job.current_epoch}/${job.total_epochs}`);
    console.log(`Accuracy: ${job.metrics.accuracy}`);
    
    if (job.status === 'completed') {
      clearInterval(interval);
      alert(`Training complete! Model ID: ${job.model_id}`);
    }
  }, 5000); // Poll every 5 seconds
};
```

---

## 🌐 Local Deployment (No Third-Party Platforms)

### Option A: Local Development Server

**1. Start Backend:**
```bash
cd "DISASTER 2.0"
venv\Scripts\activate
python backend\main.py
# Server runs on http://0.0.0.0:8000
```

**2. Start Frontend:**
```bash
cd frontend
npm run dev
# Frontend runs on http://localhost:5173
```

**3. Access from Other Devices:**
- Get your local IP: `ipconfig` (Windows) or `ifconfig` (Mac/Linux)
- Access from phone/tablet: `http://192.168.X.X:5173`

### Option B: Self-Hosted VPS (Production)

**1. Install Dependencies on Ubuntu Server:**

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python 3.11
sudo apt install python3.11 python3.11-venv python3-pip -y

# Install Node.js 20
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt install -y nodejs

# Install Nginx
sudo apt install nginx -y

# Install PostgreSQL (optional)
sudo apt install postgresql postgresql-contrib -y
```

**2. Deploy Backend:**

```bash
# Clone project
git clone <your-repo> disaster-system
cd disaster-system

# Setup Python environment
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Download spaCy model
python -m spacy download en_core_web_sm

# Install Gunicorn for production
pip install gunicorn

# Start backend with Gunicorn
gunicorn backend.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --timeout 120
```

**3. Build & Deploy Frontend:**

```bash
cd frontend
npm install
npm run build

# Build output in frontend/dist
```

**4. Configure Nginx:**

```nginx
# /etc/nginx/sites-available/disaster-system
server {
    listen 80;
    server_name your-domain.com;  # Or your server IP

    # Frontend (React)
    location / {
        root /path/to/disaster-system/frontend/dist;
        try_files $uri $uri/ /index.html;
    }

    # Backend API
    location /api/ {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # For file uploads
        client_max_body_size 100M;
    }
}
```

**Enable site:**
```bash
sudo ln -s /etc/nginx/sites-available/disaster-system /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

**5. Setup Systemd Service (Auto-start on reboot):**

```bash
# /etc/systemd/system/disaster-backend.service
[Unit]
Description=Disaster Prediction Backend
After=network.target

[Service]
Type=notify
User=your-user
WorkingDirectory=/path/to/disaster-system
Environment="PATH=/path/to/disaster-system/venv/bin"
ExecStart=/path/to/disaster-system/venv/bin/gunicorn \
  backend.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000
Restart=always

[Install]
WantedBy=multi-user.target
```

**Start service:**
```bash
sudo systemctl daemon-reload
sudo systemctl enable disaster-backend
sudo systemctl start disaster-backend
sudo systemctl status disaster-backend
```

**6. SSL Certificate (Let's Encrypt):**

```bash
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d your-domain.com
```

### Option C: Docker Deployment

**Dockerfile (Backend):**
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN python -m spacy download en_core_web_sm

COPY backend/ backend/
COPY ai_models/ ai_models/

EXPOSE 8000

CMD ["gunicorn", "backend.main:app", "--workers", "4", "--worker-class", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:8000"]
```

**docker-compose.yml:**
```yaml
version: '3.8'

services:
  backend:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - ./ai_models:/app/ai_models
      - ./disaster_data.db:/app/disaster_data.db
    environment:
      - DATABASE_URL=sqlite:///./disaster_data.db
  
  frontend:
    image: node:20
    working_dir: /app
    volumes:
      - ./frontend:/app
    ports:
      - "5173:5173"
    command: sh -c "npm install && npm run dev -- --host"
```

**Run:**
```bash
docker-compose up -d
```

---

## 🗄️ Database Configuration

### SQLite (Default - Local Development)

**Advantages:**
- ✅ No setup required
- ✅ Single file database
- ✅ Fast for development
- ✅ Easy backups (copy file)

**Location:** `disaster_data.db` in project root

**Configuration:**
```env
DATABASE_URL=sqlite:///./disaster_data.db
```

### PostgreSQL (Production Recommended)

**Advantages:**
- ✅ Better for concurrent access
- ✅ Advanced queries and indexing
- ✅ Scalable
- ✅ ACID compliant

**Setup:**

```bash
# Install PostgreSQL
sudo apt install postgresql postgresql-contrib

# Create database and user
sudo -u postgres psql
CREATE DATABASE disaster_db;
CREATE USER disaster_user WITH PASSWORD 'secure_password';
GRANT ALL PRIVILEGES ON DATABASE disaster_db TO disaster_user;
\q
```

**Configuration:**
```env
DATABASE_URL=postgresql://disaster_user:secure_password@localhost:5432/disaster_db
```

**Install Python driver:**
```bash
pip install psycopg2-binary asyncpg
```

### Backup Strategy

**SQLite Backup:**
```bash
# Manual backup
cp disaster_data.db disaster_data_backup_$(date +%Y%m%d).db

# Automated backup script
#!/bin/bash
BACKUP_DIR="/backups/disaster-system"
DATE=$(date +%Y%m%d_%H%M%S)
mkdir -p $BACKUP_DIR
cp disaster_data.db $BACKUP_DIR/disaster_data_$DATE.db
# Keep only last 7 days
find $BACKUP_DIR -name "disaster_data_*.db" -mtime +7 -delete
```

**PostgreSQL Backup:**
```bash
# Manual backup
pg_dump disaster_db > disaster_db_backup_$(date +%Y%m%d).sql

# Automated with cron
0 2 * * * pg_dump disaster_db | gzip > /backups/disaster_db_$(date +\%Y\%m\%d).sql.gz
```

---

## 🎯 Usage Examples

### Complete Training Workflow

**1. Upload Dataset:**
```python
import requests

url = "http://localhost:8000/api/v1/ai-training/datasets/upload-clean"
files = {'file': open('flood_training_data.csv', 'rb')}
data = {
    'disaster_type': 'flood',
    'apply_lemmatization': True,
    'remove_outliers': True
}
headers = {'Authorization': f'Bearer {admin_token}'}

response = requests.post(url, files=files, data=data, headers=headers)
result = response.json()

dataset_id = result['dataset_info']['dataset_id']
quality_score = result['data_quality_score']

print(f"Dataset uploaded: {dataset_id}")
print(f"Quality score: {quality_score}/100")
```

**2. Start Training:**
```python
url = "http://localhost:8000/api/v1/ai-training/train/quick-start"
data = {
    'dataset_id': dataset_id,
    'disaster_type': 'flood',
    'model_type': 'random_forest',
    'epochs': 100
}

response = requests.post(url, data=data, headers=headers)
result = response.json()

job_id = result['job_id']
print(f"Training started: {job_id}")
```

**3. Monitor Progress:**
```python
import time

while True:
    url = f"http://localhost:8000/api/v1/ai-training/jobs/{job_id}"
    response = requests.get(url, headers=headers)
    job = response.json()
    
    print(f"Progress: {job['progress']:.1f}%")
    print(f"Epoch: {job['current_epoch']}/{job['total_epochs']}")
    print(f"Accuracy: {job['metrics']['accuracy']:.4f}")
    
    if job['status'] == 'completed':
        print(f"Training complete! Model: {job['model_id']}")
        break
    
    time.sleep(10)
```

**4. Deploy Model:**
```python
model_id = job['model_id']
url = f"http://localhost:8000/api/v1/ai-training/models/{model_id}/deploy"

response = requests.post(url, headers=headers)
print("Model deployed to production!")
```

---

## 🔐 Security Best Practices

### 1. **Admin Authentication**

All training endpoints require admin JWT token:

```python
# Login as admin
response = requests.post(
    "http://localhost:8000/api/v1/auth/login",
    json={"username": "admin", "password": "Admin@123"}
)
admin_token = response.json()['access_token']
```

### 2. **File Upload Validation**

- Only CSV files accepted
- Max size: 100MB (configurable in Nginx)
- Automatic virus scanning (recommended for production)

### 3. **Environment Variables**

```env
# .env file
SECRET_KEY=your-super-secret-key-change-this
DATABASE_URL=sqlite:///./disaster_data.db
ADMIN_USERNAME=admin
ADMIN_PASSWORD=secure-password-here
MAX_UPLOAD_SIZE=104857600  # 100MB in bytes
```

### 4. **Rate Limiting**

Add to Nginx config:
```nginx
limit_req_zone $binary_remote_addr zone=api:10m rate=10r/s;

location /api/ {
    limit_req zone=api burst=20;
    # ... rest of config
}
```

---

## 📊 Performance Optimization

### 1. **Training Speed**

- Use GPU if available: `torch.cuda.is_available()`
- Optimal batch sizes: 32-128 depending on model
- Enable mixed precision training
- Use data augmentation wisely

### 2. **API Response Time**

- Enable gzip compression
- Use async/await for I/O operations
- Cache frequently accessed data
- Database indexing

### 3. **Resource Management**

```python
# Limit concurrent training jobs
MAX_CONCURRENT_JOBS = 2

# Set memory limits for TensorFlow
import tensorflow as tf
gpus = tf.config.list_physical_devices('GPU')
if gpus:
    tf.config.set_logical_device_configuration(
        gpus[0],
        [tf.config.LogicalDeviceConfiguration(memory_limit=4096)]
    )
```

---

## 🎉 Summary

You now have a **production-ready, self-hosted AI training platform** with:

✅ Automated data preprocessing with lemmatization and noise filtering  
✅ One-click training from admin panel  
✅ Real-time progress monitoring  
✅ Local database (SQLite or PostgreSQL)  
✅ Complete local deployment without third-party platforms  
✅ Docker support for easy deployment  
✅ SSL-ready with Nginx reverse proxy  
✅ Secure admin authentication  
✅ RESTful API for all operations  

**Your system can now:**
1. Accept CSV uploads from admins
2. Automatically clean and preprocess data
3. Train custom ML models with one click
4. Monitor training progress in real-time
5. Deploy models to production
6. Run completely offline/locally

**Next Steps:**
1. Test the new endpoints with sample data
2. Integrate with your frontend admin panel
3. Deploy to your preferred hosting solution
4. Set up automated backups
5. Monitor system performance

---

**Questions or Issues?**  
Check the API documentation at: `http://localhost:8000/api/docs`

Happy Training! 🚀
