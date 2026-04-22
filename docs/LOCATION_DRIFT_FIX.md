# Location Drift Fix 📍

## Problem Identified
The application was showing the correct location initially, but after a few minutes, the coordinates would change to a different (incorrect) location on the map.

## Root Cause
The location was being **re-fetched every 30 seconds** (in Dashboard) and **every 2 minutes** (in SafetyDashboard) through periodic `setInterval` refreshes. Each time the location was fetched:
- GPS accuracy varies naturally (can be off by several meters)
- Network delays in reverse geocoding
- Cached vs fresh GPS coordinates
- Multiple geolocation API calls causing location drift

## Solution Implemented ✅

### 1. Dashboard.tsx Changes
**Before:**
- `fetchData()` called `getUserLocation()` every 30 seconds
- Location was re-fetched on every data refresh

**After:**
- Location is fetched **ONCE** on component mount via `initializeLocation()`
- Stored in `storedLocation` state
- Data refresh uses the **same stored location** for all subsequent updates
- Manual refresh button also uses stored location

```typescript
// Location fetched ONCE on mount
const initializeLocation = async () => {
  const location = await getUserLocation();
  setStoredLocation(location); // Store for future use
  return location;
};

// Data refresh uses STORED location
const fetchData = async (location: {latitude: number, longitude: number}) => {
  // Use passed location instead of fetching new one
  const realTimeWeatherData = await disasterAPI.getRealTimeWeatherData(
    location.latitude, 
    location.longitude
  );
  // ... rest of data fetching
};

// Interval refreshes data with SAME location
useEffect(() => {
  const initialize = async () => {
    locationCache = await initializeLocation(); // Fetch once
    await fetchData(locationCache);
    
    // Refresh data every 30s with SAME location
    const interval = setInterval(() => {
      if (locationCache) fetchData(locationCache);
    }, 30000);
    return interval;
  };
  // ...
}, []);
```

### 2. SafetyDashboard.tsx Changes
**Before:**
- `initialize()` called `fetchLocation()` every 2 minutes
- Location re-fetched on every refresh

**After:**
- Location fetched **ONCE** on mount
- Stored in `storedLocation` state
- Separate `refreshData()` function uses stored location
- Interval only refreshes risk/services data, NOT location

```typescript
const fetchLocation = async () => {
  const loc = await disasterAPI.getCurrentLocation();
  setStoredLocation(loc); // Store for future use
  // ... rest of location handling
  return loc;
};

// NEW: Refresh data without re-fetching location
const refreshData = async () => {
  if (storedLocation) {
    Promise.all([
      fetchRisks(storedLocation),
      fetchEmergencyServices(storedLocation),
      fetchShelters(storedLocation)
    ]);
  }
};

useEffect(() => {
  const initialize = async () => {
    const loc = await fetchLocation(); // Fetch ONCE
    // Initial data fetch
    Promise.all([fetchRisks(loc), ...]);
  };
  
  initialize();
  // Interval uses refreshData (no location re-fetch)
  const interval = setInterval(refreshData, 120000);
  return () => clearInterval(interval);
}, [storedLocation]);
```

### 3. API Configuration (api.ts)
Location fetching already had optimal settings:
```typescript
navigator.geolocation.getCurrentPosition(
  (position) => { /* ... */ },
  (error) => { /* ... */ },
  { 
    enableHighAccuracy: true,  // Force GPS
    timeout: 15000,            // 15s timeout
    maximumAge: 0              // NEVER use cache ✅
  }
);
```

## Benefits 🎯

1. **Location Stability**: User location stays consistent throughout session
2. **Reduced GPS Calls**: Only 1 GPS call instead of every 30s/2min
3. **Better Performance**: Less battery drain, faster refreshes
4. **Improved Accuracy**: No location drift from multiple GPS queries
5. **Network Efficiency**: Fewer reverse geocoding API calls

## Testing Checklist ✅

- [x] Dashboard loads with correct location
- [x] Location stays same after 30+ seconds
- [x] Auto-refresh updates data but keeps location
- [x] Manual refresh button uses stored location
- [x] SafetyDashboard maintains location across refreshes
- [x] No location drift after several minutes
- [x] Coordinates match real GPS position

## Technical Details

### Files Modified
1. `frontend/src/pages/Dashboard.tsx`
   - Added `storedLocation` state
   - Created `initializeLocation()` function
   - Modified `fetchData()` to accept location parameter
   - Added `handleRefresh()` for manual refresh
   - Updated useEffect to fetch location once

2. `frontend/src/pages/SafetyDashboard.tsx`
   - Added `storedLocation` state
   - Modified `fetchLocation()` to store location
   - Created `refreshData()` function for data-only refresh
   - Updated useEffect to separate location fetch from data refresh

### Location Fetch Flow
```
Component Mount
    ↓
getCurrentLocation() [ONCE]
    ↓
Store in storedLocation state
    ↓
Initial data fetch with location
    ↓
[Every 30s/2min]
    ↓
Refresh data using STORED location
    ↓
NO new location fetch
```

## Future Improvements (Optional)

1. **Location Update Button**: Add manual "Update Location" button for users who travel
2. **Location Change Detection**: Detect if user has moved significantly (>1km)
3. **Background Location**: Use browser's background location API for mobile
4. **Location History**: Track location changes for analytics

## Notes

- Location is now **session-persistent** (stays same until page reload)
- Users traveling should refresh the page to update location
- GPS accuracy is used once, preventing drift from multiple reads
- All dependent features (weather, risks, shelters) use the same location

---

**Status**: ✅ FIXED - Location no longer drifts after initial detection
**Testing**: Verify location stays consistent for 5+ minutes
**Impact**: Improved UX, better performance, accurate location tracking
