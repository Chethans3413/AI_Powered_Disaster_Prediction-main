# 📊 CSV Dataset Templates for AI Training

## 🎯 Overview
This folder contains **sample CSV templates** for training disaster prediction models. These templates show the exact format your data should follow for successful upload and training.

---

## 📁 Available Templates

### 1. 🌍 **Earthquake Dataset** (`earthquake_sample.csv`)
**Required Columns:**
- `date` - Date of earthquake (YYYY-MM-DD)
- `time` - Time of occurrence (HH:MM:SS)
- `latitude` - Geographic latitude (-90 to 90)
- `longitude` - Geographic longitude (-180 to 180)
- `depth` - Depth in kilometers (positive number)
- `magnitude` - Richter scale magnitude (0-10)
- `location` - Location name (string)
- `intensity` - Modified Mercalli intensity (1-12)
- `casualties` - Number of casualties (integer)
- `damage_cost` - Estimated damage in USD (integer)

**Example Row:**
```
2024-01-15,14:30:00,34.0522,-118.2437,10.5,6.8,Los Angeles,7.5,120,15000000
```

---

### 2. 🌊 **Flood Dataset** (`flood_sample.csv`)
**Required Columns:**
- `date` - Date of flood (YYYY-MM-DD)
- `time` - Time of occurrence (HH:MM:SS)
- `latitude` - Geographic latitude
- `longitude` - Geographic longitude
- `water_level` - Water level in meters (positive number)
- `rainfall` - Rainfall in mm (positive number)
- `duration_hours` - Duration in hours (positive number)
- `affected_area_km2` - Affected area in km² (positive number)
- `casualties` - Number of casualties (integer)
- `damage_cost` - Estimated damage in USD (integer)

**Example Row:**
```
2024-01-10,06:00:00,23.8103,90.4125,8.5,250,48,156,45,8500000
```

---

### 3. 🔥 **Fire Dataset** (`fire_sample.csv`)
**Required Columns:**
- `date` - Date of fire (YYYY-MM-DD)
- `time` - Time of occurrence (HH:MM:SS)
- `latitude` - Geographic latitude
- `longitude` - Geographic longitude
- `temperature` - Temperature in Celsius (positive number)
- `humidity` - Humidity percentage (0-100)
- `wind_speed` - Wind speed in km/h (positive number)
- `burned_area_km2` - Burned area in km² (positive number)
- `casualties` - Number of casualties (integer)
- `damage_cost` - Estimated damage in USD (integer)

**Example Row:**
```
2024-01-12,14:20:00,34.0522,-118.2437,42,15,35,12.5,23,5600000
```

---

### 4. 🌀 **Hurricane Dataset** (`hurricane_sample.csv`)
**Required Columns:**
- `date` - Date of hurricane (YYYY-MM-DD)
- `time` - Time of occurrence (HH:MM:SS)
- `latitude` - Geographic latitude
- `longitude` - Geographic longitude
- `wind_speed` - Wind speed in km/h (positive number)
- `pressure` - Atmospheric pressure in mb (positive number)
- `category` - Hurricane category (1-5)
- `rainfall` - Rainfall in mm (positive number)
- `affected_area_km2` - Affected area in km² (positive number)
- `casualties` - Number of casualties (integer)
- `damage_cost` - Estimated damage in USD (integer)

**Example Row:**
```
2024-01-20,18:00:00,25.7617,-80.1918,185,920,4,450,1250,145,42000000
```

---

## 🚀 How to Use These Templates

### Step 1: Choose Your Disaster Type
Select the appropriate template based on what you want to predict:
- Earthquake prediction → `earthquake_sample.csv`
- Flood prediction → `flood_sample.csv`
- Fire prediction → `fire_sample.csv`
- Hurricane prediction → `hurricane_sample.csv`

### Step 2: Prepare Your Data
1. **Open the template** in Excel, Google Sheets, or any CSV editor
2. **Keep the header row** exactly as shown (column names must match)
3. **Replace sample data** with your real data
4. **Follow the format** strictly (dates, numbers, etc.)
5. **Save as CSV** (UTF-8 encoding recommended)

### Step 3: Upload to AI Training System
1. Open your application → **Admin Dashboard**
2. Navigate to **AI Training** section
3. Click on **Datasets** tab
4. Click **Upload Dataset** button
5. Select your disaster type
6. Choose your CSV file
7. Click **Upload**

### Step 4: Auto-Cleaning Process
The system will automatically:
✅ Validate column names
✅ Remove duplicate rows
✅ Handle missing values
✅ Detect and remove outliers (IQR method)
✅ Normalize numerical features
✅ Engineer additional features
✅ Split data (80% training, 20% validation)

### Step 5: Start Training
1. Go to **Training Jobs** tab
2. Click **Start Training**
3. Select your uploaded dataset
4. Choose an algorithm (CNN, LSTM, XGBoost, Transformer)
5. Configure parameters
6. Start training!

---

## 📋 Data Requirements

### Minimum Requirements
- **At least 25 rows** of data (recommended: 100+)
- **All required columns** must be present
- **No empty rows** at the end
- **Consistent date format** (YYYY-MM-DD)
- **Consistent time format** (HH:MM:SS)

### Data Quality Tips
✅ **More data = better accuracy** (aim for 500+ rows)
✅ **Diverse locations** improve generalization
✅ **Recent data** (last 5 years) is more relevant
✅ **Accurate values** - verify your sources
✅ **Complete records** - minimize missing values

---

## 🔧 Column Name Flexibility

**Good News!** The system uses **smart column mapping**, so these variations work:

### Date Columns
- `date`, `Date`, `DATE`, `event_date`, `occurrence_date`

### Location Columns
- `latitude`, `lat`, `Latitude`, `LAT`
- `longitude`, `lon`, `long`, `Longitude`, `LON`

### Magnitude/Intensity
- `magnitude`, `mag`, `Magnitude`, `richter_scale`
- `intensity`, `Intensity`, `scale`

### Damage Columns
- `damage_cost`, `damage`, `cost`, `economic_loss`
- `casualties`, `deaths`, `fatalities`, `victims`

The AI will automatically map your columns to the correct format! 🎯

---

## ⚠️ Common Issues & Solutions

### Issue 1: "Invalid CSV Format"
**Solution:** 
- Check that first row contains column headers
- Ensure no extra commas at end of lines
- Save as CSV (not Excel .xlsx)

### Issue 2: "Missing Required Columns"
**Solution:**
- Compare your headers with the template
- Column names can vary (smart mapping) but must be recognizable
- Don't delete any columns, even if some values are empty

### Issue 3: "Invalid Date Format"
**Solution:**
- Use YYYY-MM-DD format (e.g., 2024-01-15)
- Not MM/DD/YYYY or DD-MM-YYYY
- The system will try to parse, but standard format is best

### Issue 4: "Too Many Outliers Detected"
**Solution:**
- This is actually good - the system is cleaning your data
- Outliers are automatically removed
- Check the preprocessing report after upload

### Issue 5: "Insufficient Data"
**Solution:**
- You need at least 25 rows (better: 100+)
- Combine multiple sources if needed
- Use the sample templates to add more rows

---

## 📊 Data Sources (Where to Get Real Data)

### Earthquake Data
- **USGS Earthquake Catalog**: https://earthquake.usgs.gov/earthquakes/search/
- **EMSC**: https://www.emsc-csem.org/
- **ISC**: http://www.isc.ac.uk/

### Flood Data
- **Global Flood Database**: https://global-flood-database.cloudtostreet.ai/
- **Dartmouth Flood Observatory**: https://floodobservatory.colorado.edu/
- **NOAA Flood Data**: https://www.weather.gov/

### Fire Data
- **NASA FIRMS**: https://firms.modaps.eosdis.nasa.gov/
- **Global Forest Watch**: https://www.globalforestwatch.org/
- **NIFC**: https://www.nifc.gov/

### Hurricane Data
- **NOAA Hurricane Database**: https://www.nhc.noaa.gov/data/
- **IBTrACS**: https://www.ncdc.noaa.gov/ibtracs/
- **UNISYS Weather**: http://weather.unisys.com/hurricane/

---

## 🎓 Example: Creating Your Own Dataset

Let's say you want to train a **flood prediction model** for Bangladesh:

1. **Download flood data** from Global Flood Database
2. **Open** `flood_sample.csv` as reference
3. **Create a new CSV** with these columns:
   ```
   date,time,latitude,longitude,water_level,rainfall,duration_hours,affected_area_km2,casualties,damage_cost
   ```
4. **Add your rows** with Bangladesh flood data
5. **Save as** `bangladesh_floods_2020_2024.csv`
6. **Upload** to AI Training → Datasets
7. **Select** disaster type: "Flood"
8. **Watch** the auto-cleaning process
9. **Start training** with your dataset!

---

## 💡 Pro Tips

### Tip 1: Combine Multiple Sources
Merge data from different sources for better coverage:
```python
import pandas as pd
df1 = pd.read_csv('source1.csv')
df2 = pd.read_csv('source2.csv')
combined = pd.concat([df1, df2], ignore_index=True)
combined.to_csv('combined_dataset.csv', index=False)
```

### Tip 2: Add Contextual Features
The system auto-generates features, but you can add more:
- Population density
- Distance from fault lines (earthquakes)
- Elevation (floods)
- Vegetation density (fires)
- Ocean temperature (hurricanes)

### Tip 3: Regular Updates
- Update datasets quarterly with new events
- Retrain models with updated data
- Track accuracy improvements over time

### Tip 4: Validate Before Upload
Quick checks in Excel/Python:
- No empty cells in critical columns
- Dates are chronological
- Coordinates are valid (lat: -90 to 90, lon: -180 to 180)
- Numbers are positive where required

---

## 📈 Expected Results

After uploading and training with these templates:

| Disaster Type | Expected Accuracy | Training Time | Recommended Algorithm |
|---------------|-------------------|---------------|----------------------|
| Earthquake    | 75-85%           | 10-20 min     | LSTM, Transformer    |
| Flood         | 70-80%           | 8-15 min      | CNN, XGBoost         |
| Fire          | 72-82%           | 10-18 min     | XGBoost, CNN         |
| Hurricane     | 78-88%           | 12-22 min     | LSTM, Transformer    |

*Note: Accuracy depends on data quality and quantity*

---

## 🆘 Need Help?

If you encounter issues:

1. **Check CSV format** - Most issues are formatting problems
2. **Review preprocessing report** - Shows what was cleaned
3. **Try sample templates first** - Verify upload works
4. **Check backend logs** - Look for specific error messages
5. **Ensure backend is running** - Port 8000 should be active

---

## 📝 Quick Checklist

Before uploading your CSV:

- [ ] Header row with correct column names
- [ ] At least 25 rows of data
- [ ] Date format: YYYY-MM-DD
- [ ] Time format: HH:MM:SS
- [ ] Valid coordinates (lat/lon)
- [ ] No empty rows at end
- [ ] Saved as CSV (UTF-8)
- [ ] File size < 100 MB
- [ ] Disaster type selected
- [ ] Backend server running

---

**✨ You're now ready to upload datasets and train disaster prediction models!**

**Location:** `c:\Users\thrin\Desktop\Major Project\DISASTER 2.0\sample_templates\`

**Last Updated:** November 10, 2025
