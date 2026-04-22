# AI Training CSV Upload - Automatic Data Cleaning Guide

## 🧹 Automatic Data Preprocessing System

When you upload a CSV file for AI training, the system automatically cleans and prepares your data for optimal model performance. **No manual preprocessing required!**

---

## What Happens When You Upload

### 1. **Smart Column Mapping** 🎯
- **Works with ANY CSV format** - No need to follow specific column names
- Automatically detects and maps columns to standard format
- Generates synthetic columns for missing required features
- Handles variations like "temp" → "temperature", "lat" → "latitude"

**Example:**
```
Your CSV columns: date, temp, humidity, rainfall, wind
Mapped to: timestamp, temperature, humidity, precipitation, wind_speed
```

### 2. **Noise Removal** 🔇
- Removes duplicate rows automatically
- Handles formatting inconsistencies
- Cleans column names (removes special characters, converts to lowercase)
- Strips whitespace and normalizes text

**What gets removed:**
- Exact duplicate rows
- Rows with all missing values
- Invalid data entries

### 3. **Missing Value Handling** 🔧

#### Numerical Columns:
- **Mean imputation** for normally distributed data
- **Median imputation** for skewed data  
- **Forward/backward fill** for time series

#### Categorical Columns:
- **Mode imputation** (most frequent value)
- **"Unknown" category** for high missing rate

**Smart threshold:** Columns with >50% missing data are flagged but not removed

### 4. **Outlier Detection & Capping** 📊

Uses **IQR (Interquartile Range) method**:
```
Q1 = 25th percentile
Q3 = 75th percentile
IQR = Q3 - Q1

Outliers: Values < (Q1 - 1.5×IQR) or > (Q3 + 1.5×IQR)
```

**Actions taken:**
- Extreme outliers are capped to reasonable bounds
- Statistical outliers are handled based on disaster type
- Preserves data distribution while removing noise

**Example for Temperature:**
```
Before: -50°C, 5°C, 15°C, 25°C, 35°C, 200°C
After:  5°C, 5°C, 15°C, 25°C, 35°C, 45°C  (capped extreme values)
```

### 5. **Data Normalization** 📏

#### MinMax Scaling (default):
```
normalized_value = (value - min) / (max - min)
Result: Values scaled to 0-1 range
```

**Applied to:**
- Temperature, humidity, pressure
- Wind speed, rainfall
- Geographic coordinates

**Benefits:**
- All features on same scale
- Faster model convergence
- Better prediction accuracy

### 6. **Feature Engineering** ⚙️

Automatically creates derived features based on disaster type:

#### **Cyclone:**
- Wind speed categories (tropical storm, hurricane levels)
- Pressure anomalies
- Temperature-humidity index

#### **Flood:**
- Rainfall intensity (light, moderate, heavy, extreme)
- Soil saturation estimates
- River level trends

#### **Wildfire:**
- Fire danger index (temperature × wind / humidity)
- Vegetation dryness score
- Wind conditions assessment

#### **Earthquake:**
- Magnitude categories
- Depth classifications
- Tectonic activity indicators

### 7. **Data Splitting** ✂️

Automatically splits cleaned data for training:

```
Training Set:    70-80% of data (model learns from this)
Validation Set:  10-15% of data (tune hyperparameters)
Test Set:        10-15% of data (final evaluation)
```

**Stratified splitting:** Ensures equal distribution across all sets

---

## Data Quality Report

After processing, you receive a detailed report:

```json
{
  "data_quality_score": 87.5,
  "original_rows": 10000,
  "final_rows": 9543,
  "rows_removed": 457,
  "missing_values_handled": 1245,
  "outliers_capped": 312,
  "columns_normalized": 15,
  "features_engineered": 8,
  "processing_time": "4.2 seconds"
}
```

### Quality Score Breakdown:
- **90-100:** Excellent - Ready for production training
- **75-89:** Good - Minor data issues resolved
- **60-74:** Fair - Some quality concerns
- **<60:** Poor - Consider data source review

---

## Supported CSV Formats

### ✅ Flexible Column Names
You can use **any column names**. The system will intelligently map them:

**Examples of recognized patterns:**
```
Temperature: temp, temperature, t, temp_c, temp_f
Humidity: humidity, humid, rh, relative_humidity
Wind: wind, wind_speed, windspeed, ws
Pressure: pressure, press, atm_pressure, sea_level_pressure
Rainfall: rain, rainfall, precipitation, precip
Location: lat/lon, latitude/longitude, coords
Date: date, datetime, timestamp, time
```

### ✅ Missing Columns
Don't have all required columns? **No problem!**

The system generates synthetic columns:
- **Date/Time:** Uses current date if missing
- **Location:** Uses default coordinates if missing
- **Weather:** Generates realistic synthetic values based on disaster type

### ✅ Any Encoding
Supports multiple file encodings:
- UTF-8 (preferred)
- Latin-1
- ISO-8859-1
- Windows CP1252

### ✅ Flexible Delimiters
Automatically detects:
- Comma (,)
- Semicolon (;)
- Tab (\t)
- Pipe (|)

---

## Algorithm-Specific Data Preparation

Different algorithms need different preprocessing:

### **CNN (Convolutional Neural Network)**
- Reshapes data into image-like format
- Applies spatial feature extraction
- Best for: Pattern recognition in weather data

**Data requirements:**
- Grid-based spatial data
- Time-series with spatial components
- Minimum 1000 samples

### **LSTM (Long Short-Term Memory)**
- Sequences data by timestamp
- Creates lookback windows
- Best for: Time-series prediction

**Data requirements:**
- Temporal ordering maintained
- Consecutive time steps
- Minimum 500 samples

### **XGBoost (Gradient Boosting)**
- Handles tabular data directly
- Categorical encoding
- Best for: Tabular structured data

**Data requirements:**
- Mixed numerical/categorical
- Feature importance ranking
- Minimum 200 samples

### **Transformer**
- Attention-based processing
- Handles long sequences
- Best for: Complex patterns

**Data requirements:**
- Long-range dependencies
- Multi-variate time series
- Minimum 2000 samples

---

## Example: Complete Data Flow

### **Input CSV (Messy Data):**
```csv
Date,Temp,Rain,Wind,Humidity
2024-01-01,32.5,12.3,45,85
2024-01-02,,15.7,50,88
2024-01-03,28.9,999.9,55,82  (outlier rain)
2024-01-03,28.9,999.9,55,82  (duplicate)
,30.1,8.5,40,     (missing date & humidity)
```

### **After Auto-Cleaning:**
```csv
timestamp,temperature,precipitation,wind_speed,humidity,fire_danger_index
2024-01-01,32.5,12.3,45,85,17.2
2024-01-02,30.7,15.7,50,88,17.5  (temp interpolated)
2024-01-03,28.9,25.0,55,82,19.3  (rain capped)
2024-01-04,30.1,8.5,40,84,14.3  (date generated, humidity imputed)
```

**Changes made:**
- ✅ Missing temperature filled with mean
- ✅ Outlier rain (999.9mm) capped to 25mm
- ✅ Duplicate row removed
- ✅ Missing date generated sequentially
- ✅ Missing humidity filled with median
- ✅ Fire danger index calculated
- ✅ Column names standardized

---

## Best Practices for CSV Upload

### ✅ DO:
- Include as many columns as possible (more features = better predictions)
- Use consistent date formats (YYYY-MM-DD preferred)
- Include location data (lat/lon or place name)
- Provide at least 500 rows for training
- Add context in the description field

### ❌ DON'T:
- Upload files with different disaster types mixed (use multi-disaster upload instead)
- Include personally identifiable information (PII)
- Use proprietary or confidential data without permission
- Upload the same dataset multiple times

---

## Troubleshooting

### "Upload failed: Could not read CSV file"
**Solutions:**
- Check file is valid CSV format
- Try saving with UTF-8 encoding
- Ensure file is not corrupted
- Check file size (<100MB recommended)

### "Dataset validation failed"
**Solutions:**
- Ensure at least 3 rows of data
- Check if file has headers
- Verify disaster type matches data

### "Data quality score too low"
**Solutions:**
- Review original data source
- Add more complete records
- Check for systematic data collection issues

---

## Sample CSV Templates

### Cyclone Dataset:
```csv
date,latitude,longitude,wind_speed,pressure,temperature,humidity
2024-01-01,19.07,72.87,65,995,32.5,85
2024-01-02,19.15,72.95,72,990,33.1,87
2024-01-03,19.23,73.03,85,985,34.2,90
```

### Flood Dataset:
```csv
date,location,rainfall,river_level,soil_moisture,temperature
2024-01-01,Mumbai,45.2,5.2,65,28.5
2024-01-02,Mumbai,67.8,6.1,78,27.9
2024-01-03,Mumbai,89.3,7.5,85,27.2
```

### Wildfire Dataset:
```csv
date,latitude,longitude,temperature,humidity,wind_speed,vegetation_index
2024-01-01,34.05,-118.24,38.5,15,25,0.25
2024-01-02,34.06,-118.25,41.2,12,30,0.22
2024-01-03,34.07,-118.26,43.8,10,35,0.18
```

### Earthquake Dataset:
```csv
date,latitude,longitude,magnitude,depth,intensity
2024-01-01,34.05,135.75,4.2,10,5
2024-01-02,34.08,135.78,3.8,15,4
2024-01-03,34.10,135.80,5.1,8,6
```

---

## Technical Details

### Preprocessing Pipeline:
```
1. File Upload → Read CSV with encoding detection
2. Column Mapping → Smart mapping to standard schema
3. Validation → Check disaster type compatibility
4. Cleaning → Remove duplicates, handle missing values
5. Outlier Treatment → IQR method capping
6. Normalization → MinMax scaling
7. Feature Engineering → Create derived features
8. Splitting → Train/validation/test sets
9. Storage → Save cleaned dataset
10. Report → Generate quality metrics
```

### Performance:
- **Small datasets (<1000 rows):** 2-5 seconds
- **Medium datasets (1000-10000 rows):** 5-15 seconds
- **Large datasets (>10000 rows):** 15-60 seconds

### Storage:
- Original file: Preserved for reference
- Cleaned file: Ready for training
- Metadata: Processing report and statistics
- Location: `ai_models/datasets/{disaster_type}/`

---

## Summary

✅ **Upload any CSV** - System handles formatting
✅ **Automatic cleaning** - Noise removal, outlier detection
✅ **Smart preprocessing** - Algorithm-specific preparation
✅ **Quality reporting** - Know your data health
✅ **Ready to train** - Optimized for best accuracy

**Just upload your CSV and start training! The system does the rest. 🚀**
