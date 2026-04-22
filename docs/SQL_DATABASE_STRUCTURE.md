# 🗄️ SQL Database Structure - Disaster Data Separation

**Database:** SQLite (`disaster_data.db`)  
**Location:** `ai_models/disaster_data.db`  
**Purpose:** Store and separate all disaster datasets by type for AI training

---

## 📊 Database Schema

### **Overview:**
The database uses **separate tables for each disaster type** to optimize data retrieval and model training.

```
disaster_data.db
├── datasets (metadata registry)
├── flood_data (flood-specific features)
├── cyclone_data (cyclone-specific features)
├── earthquake_data (earthquake-specific features)
├── wildfire_data (wildfire-specific features)
├── all_disasters_data (combined training data)
├── trained_models (model registry)
└── training_jobs (job tracking)
```

---

## 🏗️ Table Structures

### **1. datasets (Registry Table)**
Stores metadata about all uploaded datasets

```sql
CREATE TABLE datasets (
    dataset_id TEXT PRIMARY KEY,
    disaster_type TEXT NOT NULL,
    filename TEXT NOT NULL,
    uploaded_by TEXT,
    upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    total_rows INTEGER,
    total_columns INTEGER,
    data_quality_score INTEGER,
    preprocessing_applied TEXT,
    description TEXT,
    status TEXT DEFAULT 'active'
)
```

**Indexes:**
- `idx_datasets_type` ON `disaster_type`

**Example Data:**
| dataset_id | disaster_type | filename | total_rows | data_quality_score |
|------------|---------------|----------|------------|-------------------|
| ds_001 | flood | flood_data_2024.csv | 5000 | 87 |
| ds_002 | cyclone | cyclone_records.csv | 3000 | 92 |
| ds_003 | all | all_disasters.csv | 10000 | 85 |

---

### **2. flood_data (Flood-Specific Table)**
Stores flood disaster features and outcomes

```sql
CREATE TABLE flood_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dataset_id TEXT,
    rainfall REAL,
    water_level REAL,
    river_discharge REAL,
    soil_moisture REAL,
    temperature REAL,
    humidity REAL,
    location TEXT,
    latitude REAL,
    longitude REAL,
    date_recorded TIMESTAMP,
    flood_occurred INTEGER,
    severity_level TEXT,
    FOREIGN KEY (dataset_id) REFERENCES datasets(dataset_id)
)
```

**Features:**
- `rainfall` - Precipitation amount (mm)
- `water_level` - River/stream water level (m)
- `river_discharge` - Flow rate (m³/s)
- `soil_moisture` - Soil saturation (%)
- `temperature` - Air temperature (°C)
- `humidity` - Relative humidity (%)
- `flood_occurred` - Binary (0/1)
- `severity_level` - low/medium/high/critical

**Used For:**
- Flood prediction models
- Risk assessment algorithms
- Early warning systems

---

### **3. cyclone_data (Cyclone-Specific Table)**
Stores tropical cyclone/hurricane features

```sql
CREATE TABLE cyclone_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dataset_id TEXT,
    wind_speed REAL,
    pressure REAL,
    temperature REAL,
    humidity REAL,
    sea_surface_temp REAL,
    location TEXT,
    latitude REAL,
    longitude REAL,
    date_recorded TIMESTAMP,
    cyclone_occurred INTEGER,
    category TEXT,
    FOREIGN KEY (dataset_id) REFERENCES datasets(dataset_id)
)
```

**Features:**
- `wind_speed` - Maximum sustained winds (km/h)
- `pressure` - Central pressure (mb)
- `sea_surface_temp` - Ocean temperature (°C)
- `category` - Saffir-Simpson scale (1-5)

**Used For:**
- Cyclone intensity prediction
- Track forecasting
- Impact assessment

---

### **4. earthquake_data (Earthquake-Specific Table)**
Stores seismic activity data

```sql
CREATE TABLE earthquake_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dataset_id TEXT,
    magnitude REAL,
    depth REAL,
    latitude REAL,
    longitude REAL,
    location TEXT,
    date_recorded TIMESTAMP,
    earthquake_occurred INTEGER,
    damage_level TEXT,
    FOREIGN KEY (dataset_id) REFERENCES datasets(dataset_id)
)
```

**Features:**
- `magnitude` - Richter/Moment magnitude
- `depth` - Focal depth (km)
- `damage_level` - Minor/Moderate/Severe/Catastrophic

**Used For:**
- Seismic risk prediction
- Aftershock forecasting
- Damage estimation

---

### **5. wildfire_data (Wildfire-Specific Table)**
Stores wildfire/bushfire features

```sql
CREATE TABLE wildfire_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dataset_id TEXT,
    temperature REAL,
    humidity REAL,
    wind_speed REAL,
    vegetation_index REAL,
    rainfall REAL,
    location TEXT,
    latitude REAL,
    longitude REAL,
    date_recorded TIMESTAMP,
    fire_occurred INTEGER,
    burn_area REAL,
    FOREIGN KEY (dataset_id) REFERENCES datasets(dataset_id)
)
```

**Features:**
- `vegetation_index` - NDVI (0-1)
- `burn_area` - Area affected (km²)
- `wind_speed` - Wind velocity (km/h)

**Used For:**
- Fire risk prediction
- Spread modeling
- Burn severity estimation

---

### **6. all_disasters_data (Combined Table)**
Stores multi-disaster training data

```sql
CREATE TABLE all_disasters_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dataset_id TEXT,
    disaster_type TEXT,
    feature_data TEXT,
    location TEXT,
    latitude REAL,
    longitude REAL,
    date_recorded TIMESTAMP,
    disaster_occurred INTEGER,
    severity TEXT,
    FOREIGN KEY (dataset_id) REFERENCES datasets(dataset_id)
)
```

**Purpose:**
- Train general disaster prediction models
- Cross-disaster pattern recognition
- Multi-hazard risk assessment

**feature_data:**
- JSON-encoded feature dictionary
- Includes all relevant features for any disaster type
- Flexible schema for mixed data

---

### **7. trained_models (Model Registry)**
Tracks all trained AI models

```sql
CREATE TABLE trained_models (
    model_id TEXT PRIMARY KEY,
    model_name TEXT NOT NULL,
    disaster_type TEXT NOT NULL,
    dataset_id TEXT,
    accuracy REAL,
    precision_score REAL,
    recall REAL,
    f1_score REAL,
    training_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    model_path TEXT,
    status TEXT DEFAULT 'deployed',
    version INTEGER DEFAULT 1,
    FOREIGN KEY (dataset_id) REFERENCES datasets(dataset_id)
)
```

**Example:**
| model_id | disaster_type | accuracy | status |
|----------|---------------|----------|--------|
| model_001 | flood | 0.87 | deployed |
| model_002 | cyclone | 0.92 | deployed |
| model_003 | all | 0.85 | deployed |

---

### **8. training_jobs (Job Tracking)**
Tracks training job progress

```sql
CREATE TABLE training_jobs (
    job_id TEXT PRIMARY KEY,
    dataset_id TEXT,
    disaster_type TEXT,
    model_name TEXT,
    status TEXT DEFAULT 'pending',
    progress INTEGER DEFAULT 0,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    error_message TEXT,
    FOREIGN KEY (dataset_id) REFERENCES datasets(dataset_id)
)
```

---

## 🔄 Data Flow

### **Upload → Storage Process:**

```
1. CSV Upload
   ↓
2. Validate Structure
   ↓
3. Clean & Preprocess
   ↓
4. Register in datasets table
   ↓
5. Store in disaster-specific table
   │
   ├─ flood_data (if disaster_type = 'flood')
   ├─ cyclone_data (if disaster_type = 'cyclone')
   ├─ earthquake_data (if disaster_type = 'earthquake')
   ├─ wildfire_data (if disaster_type = 'wildfire')
   └─ all_disasters_data (if disaster_type = 'all')
   ↓
6. Ready for AI Training
```

---

## 📈 Query Examples

### **Get All Flood Datasets:**
```sql
SELECT * FROM datasets 
WHERE disaster_type = 'flood' 
ORDER BY upload_date DESC;
```

### **Get Flood Training Data:**
```sql
SELECT * FROM flood_data 
WHERE dataset_id = 'ds_001';
```

### **Get Combined Data for Multi-Disaster Model:**
```sql
SELECT * FROM all_disasters_data 
WHERE disaster_occurred = 1;
```

### **Get Model Performance by Disaster Type:**
```sql
SELECT disaster_type, AVG(accuracy) as avg_accuracy, COUNT(*) as model_count
FROM trained_models
GROUP BY disaster_type;
```

### **Get Dataset Statistics:**
```sql
SELECT 
    disaster_type,
    COUNT(*) as dataset_count,
    SUM(total_rows) as total_records,
    AVG(data_quality_score) as avg_quality
FROM datasets
GROUP BY disaster_type;
```

---

## 🎯 AI Training Integration

### **Retrieving Data for Training:**

```python
# Get flood data for training
db_service = DisasterDatabaseService()
flood_df = db_service.get_training_data(
    disaster_type='flood',
    dataset_id='ds_001'  # Optional: specific dataset
)

# Data is now ready for model training
X_train, y_train = prepare_features(flood_df)
model.fit(X_train, y_train)
```

### **Training Workflow:**

```
1. Upload dataset → Stored in flood_data table
   ↓
2. Retrieve from database
   ↓
3. Split train/test (80/20)
   ↓
4. Train model
   ↓
5. Evaluate performance
   ↓
6. Store model info in trained_models table
   ↓
7. Deploy for predictions
```

---

## 💾 Storage Comparison

### **Before (File-Only):**
```
ai_models/datasets/
├── flood_dataset_1.csv
├── flood_dataset_2.csv
├── cyclone_data.csv
└── earthquake_records.csv

Problems:
❌ No structure
❌ Hard to query
❌ No relationships
❌ Slow retrieval
```

### **After (SQL Database):**
```
disaster_data.db
├── Structured tables
├── Fast queries
├── Foreign key relationships
├── Indexed searches
└── Optimized for AI training

Benefits:
✅ Organized by disaster type
✅ Fast data retrieval
✅ Relational integrity
✅ Query optimization
✅ Metadata tracking
```

---

## 📊 Database Statistics API

### **Get Stats:**
```python
db_service = DisasterDatabaseService()
stats = db_service.get_dataset_stats()

# Output:
{
    "total_datasets": 15,
    "total_rows": 50000,
    "by_type": {
        "flood": {"datasets": 5, "total_rows": 15000},
        "cyclone": {"datasets": 4, "total_rows": 12000},
        "earthquake": {"datasets": 3, "total_rows": 8000},
        "wildfire": {"datasets": 2, "total_rows": 10000},
        "all": {"datasets": 1, "total_rows": 5000}
    }
}
```

---

## 🔐 Data Separation Benefits

### **1. Optimized Storage:**
- Each disaster type has its own feature schema
- No wasted columns
- Efficient storage

### **2. Fast Retrieval:**
- Indexed queries
- Type-specific searches
- Quick data loading for training

### **3. Scalability:**
- Easy to add new disaster types
- Independent table growth
- No performance degradation

### **4. Data Integrity:**
- Foreign key constraints
- Referential integrity
- Transaction support

### **5. AI Training:**
- Quick access to relevant data
- Type-specific feature engineering
- Efficient batch loading

---

## 🎯 Summary

**Database Structure:**
- ✅ 8 tables total
- ✅ 5 disaster-specific data tables
- ✅ 1 combined data table
- ✅ 1 dataset registry
- ✅ 1 model registry
- ✅ 1 job tracker

**Data Separation:**
- ✅ Flood data → `flood_data`
- ✅ Cyclone data → `cyclone_data`
- ✅ Earthquake data → `earthquake_data`
- ✅ Wildfire data → `wildfire_data`
- ✅ All disasters → `all_disasters_data`

**AI Training:**
- ✅ Fast data retrieval
- ✅ Type-specific features
- ✅ Optimized queries
- ✅ Automatic data loading
- ✅ Training job tracking

**Your disaster data is now professionally organized in SQL database with separation by type!** 🗄️✨
