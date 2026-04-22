import React, { useState, useEffect } from 'react';
import {
  Container,
  Grid,
  Card,
  CardContent,
  Typography,
  Box,
  CircularProgress,
  Alert,
  Button,
  Chip,
  LinearProgress,
  IconButton,
  Tooltip,
  Badge,
  Divider,
} from '@mui/material';
import {
  Refresh as RefreshIcon,
  Warning as WarningIcon,
  CheckCircle as CheckCircleIcon,
  Error as ErrorIcon,
  Tsunami as FloodIcon,
  Air as HurricaneIcon,
  LocalFireDepartment as FireIcon,
  Landscape as EarthquakeIcon,
  CrisisAlert as EmergencyIcon,
  LocationOn as LocationIcon,
  NetworkCheck as NetworkIcon,
} from '@mui/icons-material';

import { 
  disasterAPI, 
  type CombinedPredictionResult, 
  type HealthStatus, 
  type SensorData,
  type SystemMetrics,
  type EmergencyStatus 
} from '../services/api';

const Dashboard: React.FC = () => {
  const [loading, setLoading] = useState(true);
  const [healthStatus, setHealthStatus] = useState<HealthStatus | null>(null);
  const [predictions, setPredictions] = useState<CombinedPredictionResult | null>(null);
  const [systemMetrics, setSystemMetrics] = useState<SystemMetrics | null>(null);
  const [emergencyStatus, setEmergencyStatus] = useState<EmergencyStatus | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [lastUpdate, setLastUpdate] = useState<Date>(new Date());
  const [realTimeData, setRealTimeData] = useState<SensorData | null>(null);
  const [currentLocation, setCurrentLocation] = useState<{latitude: number, longitude: number, name: string}>({
    latitude: 0,
    longitude: 0,
    name: "Getting your location..."
  });
  const [storedLocation, setStoredLocation] = useState<{latitude: number, longitude: number} | null>(null);

  // Get user's actual location with city name
  const getUserLocation = async () => {
    try {
      const location = await disasterAPI.getCurrentLocation();
      
      // Get city name from coordinates using reverse geocoding
      const response = await fetch(
        `http://localhost:8000/api/v1/location/reverse-geocode?latitude=${location.latitude}&longitude=${location.longitude}`
      );
      const data = await response.json();
      
      // Extract complete detailed address
      let locationName = `${location.latitude.toFixed(4)}°, ${location.longitude.toFixed(4)}°`;
      if (data.address) {
        const parts = [];
        
        // Add street address if available
        if (data.address.house_number && data.address.road) {
          parts.push(`${data.address.house_number} ${data.address.road}`);
        } else if (data.address.road) {
          parts.push(data.address.road);
        }
        
        // Add neighborhood/suburb
        if (data.address.neighbourhood || data.address.suburb) {
          parts.push(data.address.neighbourhood || data.address.suburb);
        }
        
        // Add city/town/village
        const locality = data.address.city || data.address.town || data.address.village;
        if (locality) {
          parts.push(locality);
        }
        
        // Add state/province
        if (data.address.state || data.address.province) {
          parts.push(data.address.state || data.address.province);
        }
        
        // Add country
        if (data.address.country) {
          parts.push(data.address.country);
        }
        
        // Add postal code if available
        if (data.address.postcode) {
          parts.push(data.address.postcode);
        }
        
        // Join all parts
        locationName = parts.length > 0 
          ? parts.join(', ') 
          : `${location.latitude.toFixed(4)}°, ${location.longitude.toFixed(4)}°`;
      }
      
      setCurrentLocation({
        latitude: location.latitude,
        longitude: location.longitude,
        name: locationName
      });
      
      return location;
    } catch (error) {
      console.error('Location detection failed:', error);
      // Show error state instead of fallback
      setCurrentLocation({
        latitude: 0,
        longitude: 0,
        name: "Location unavailable"
      });
      setError('Location access required. Please enable location services.');
      return null;
    }
  };

  // Fetch location ONCE on mount
  const initializeLocation = async () => {
    const location = await getUserLocation();
    setStoredLocation(location); // Store location for manual refresh
    return location;
  };

  // Manual refresh handler
  const handleRefresh = async () => {
    if (storedLocation) {
      await fetchData(storedLocation);
    }
  };

  const fetchData = async (location: {latitude: number, longitude: number}) => {
    setLoading(true);
    setError(null);

    try {
      // Fetch real-time weather data using the stored location
      const realTimeWeatherData = await disasterAPI.getRealTimeWeatherData(
        location.latitude, 
        location.longitude
      );
      setRealTimeData(realTimeWeatherData);

      // Fetch health status
      const health = await disasterAPI.getHealth();
      setHealthStatus(health);

      // Fetch system metrics
      try {
        const metrics = await disasterAPI.getSystemMetrics();
        setSystemMetrics(metrics);
      } catch (err) {
        console.warn('System metrics unavailable:', err);
      }

      // Fetch emergency status
      try {
        const emergStatus = await disasterAPI.getEmergencyStatus();
        setEmergencyStatus(emergStatus);
      } catch (err) {
        console.warn('Emergency status unavailable:', err);
      }

      // Fetch predictions with real-time data
      const predictionData = await disasterAPI.getAllPredictions(realTimeWeatherData);
      setPredictions(predictionData);
      setLastUpdate(new Date());

    } catch (err) {
      console.error('Dashboard fetch error:', err);
      setError('Failed to fetch system data. Please check if the backend server is running.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    let locationCache: {latitude: number, longitude: number} | null = null;
    
    // Initialize: Get location once, then start periodic data refresh
    const initialize = async () => {
      // Get location ONLY ONCE
      locationCache = await initializeLocation();
      
      // First data fetch only if location is available
      if (locationCache) {
        await fetchData(locationCache);
      }
      
      // Auto-refresh data every 30 seconds using SAME location
      const interval = setInterval(() => {
        if (locationCache) {
          fetchData(locationCache);
        }
      }, 30000);
      
      return interval;
    };
    
    const intervalPromise = initialize();
    
    return () => {
      intervalPromise.then(interval => clearInterval(interval));
    };
  }, []);

  const getRiskColor = (risk: string) => {
    switch (risk) {
      case 'low': return '#4caf50';
      case 'moderate': return '#ff9800';
      case 'high': return '#f44336';
      case 'critical': return '#d32f2f';
      default: return '#757575';
    }
  };

  const getRiskIcon = (type: string) => {
    switch (type) {
      case 'flood': return <FloodIcon />;
      case 'hurricane': return <HurricaneIcon />;
      case 'fire': return <FireIcon />;
      case 'earthquake': return <EarthquakeIcon />;
      default: return <WarningIcon />;
    }
  };

  const getOverallStatusIcon = () => {
    if (!predictions) return <CircularProgress size={24} />;
    
    switch (predictions.overall_risk) {
      case 'low': return <CheckCircleIcon color="success" />;
      case 'moderate': return <WarningIcon color="warning" />;
      case 'high': return <ErrorIcon color="error" />;
      case 'critical': return <EmergencyIcon color="error" />;
      default: return <WarningIcon />;
    }
  };

  if (loading && !predictions) {
    return (
      <Container maxWidth="lg" sx={{ mt: 4, mb: 4, px: { xs: 2, sm: 3, md: 4 }, width: '100%' }}>
        <Box display="flex" justifyContent="center" alignItems="center" minHeight="60vh">
          <Box textAlign="center">
            <CircularProgress size={60} />
            <Typography variant="h6" sx={{ mt: 2 }}>
              Loading AI Disaster Prediction System...
            </Typography>
            <Typography variant="body2" color="text.secondary">
              Analyzing current threat conditions
            </Typography>
          </Box>
        </Box>
      </Container>
    );
  }

  return (
    <Container maxWidth="lg" sx={{ mt: 4, mb: 4, px: { xs: 2, sm: 3, md: 4 }, width: '100%' }}>
      {/* Header */}
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Box>
          <Typography variant="h4" gutterBottom>
            Emergency Dashboard
          </Typography>
          <Box display="flex" alignItems="center" gap={1}>
            <LocationIcon fontSize="small" color="primary" />
            <Typography variant="body2" color="text.secondary">
              {currentLocation.name} • Last updated: {lastUpdate.toLocaleTimeString()}
            </Typography>
          </Box>
        </Box>
        <Tooltip title="Refresh data">
          <IconButton onClick={handleRefresh} disabled={loading}>
            <RefreshIcon />
          </IconButton>
        </Tooltip>
      </Box>

      {/* Error Alert */}
      {error && (
        <Alert severity="error" sx={{ mb: 3 }} action={
          <Button color="inherit" size="small" onClick={handleRefresh}>
            Retry
          </Button>
        }>
          {error}
        </Alert>
      )}

      {/* Loading Bar */}
      {loading && <LinearProgress sx={{ mb: 3 }} />}

      {/* No tabs - just overview for general users */}
      <Grid container spacing={3}>
        {/* Combined Risk & Threats Card - Simplified */}
        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Box display="flex" alignItems="center" justifyContent="space-between" mb={3}>
                <Box display="flex" alignItems="center">
                  {getOverallStatusIcon()}
                  <Typography variant="h6" sx={{ ml: 1 }}>
                    Safety Status
                  </Typography>
                </Box>
                <Typography variant="body2" color="text.secondary">
                  Last updated: {lastUpdate.toLocaleTimeString()}
                </Typography>
              </Box>
              
              {predictions ? (
                <Grid container spacing={3}>
                  {/* Risk Level */}
                  <Grid item xs={12} md={4}>
                    <Box textAlign="center" p={2} borderRadius={2} bgcolor={`${getRiskColor(predictions.overall_risk)}15`}>
                      <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                        Risk Level
                      </Typography>
                      <Chip
                        label={predictions.overall_risk.toUpperCase()}
                        sx={{
                          bgcolor: getRiskColor(predictions.overall_risk),
                          color: 'white',
                          fontWeight: 'bold',
                          fontSize: '1rem',
                          px: 2,
                          py: 2.5,
                        }}
                      />
                    </Box>
                  </Grid>

                  {/* Active Threats */}
                  <Grid item xs={12} md={8}>
                    <Box p={2} borderRadius={2} bgcolor="background.default">
                      <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                        {Array.isArray((predictions as any).active_threats) && (predictions as any).active_threats.length > 0 ? 'Active Threats in Your Area' : 'Safety Status'}
                      </Typography>
                      {Array.isArray((predictions as any).active_threats) && (predictions as any).active_threats.length > 0 ? (
                        <Box display="flex" flexWrap="wrap" gap={1} mt={1}>
                          {((predictions as any).active_threats || []).map((threat: string) => (
                            <Chip
                              key={threat}
                              icon={getRiskIcon(threat)}
                              label={threat.charAt(0).toUpperCase() + threat.slice(1)}
                              variant="outlined"
                              color="error"
                              sx={{ fontWeight: 600 }}
                            />
                          ))}
                        </Box>
                      ) : (
                        <Box display="flex" alignItems="center" gap={1} mt={1}>
                          <CheckCircleIcon color="success" />
                          <Typography variant="body1" color="success.main" fontWeight={600}>
                            No immediate threats detected
                          </Typography>
                        </Box>
                      )}
                    </Box>
                  </Grid>

                  {/* Priority Alert if exists */}
                  {predictions.priority_threat && (
                    <Grid item xs={12}>
                      <Box p={2} bgcolor="error.50" borderRadius={2} border="2px solid" borderColor="error.main">
                        <Box display="flex" alignItems="center" gap={1}>
                          <ErrorIcon color="error" />
                          <Typography variant="subtitle1" color="error.main" fontWeight="bold">
                            Priority Alert: {predictions.priority_threat.toUpperCase()}
                          </Typography>
                        </Box>
                        <Typography variant="body2" color="error.dark" mt={1}>
                          Immediate action may be required. Please check safety recommendations.
                        </Typography>
                      </Box>
                    </Grid>
                  )}

                  {/* Processing Info */}
                  <Grid item xs={12}>
                    <Typography variant="caption" color="text.secondary">
                      Analysis completed in {Number((predictions as any).processing_time_ms ?? 0).toFixed(1)}ms using AI models
                    </Typography>
                  </Grid>
                </Grid>
              ) : (
                <Box textAlign="center" py={4}>
                  <Typography variant="body2" color="text.secondary">
                    No prediction data available
                  </Typography>
                </Box>
              )}
            </CardContent>
          </Card>
        </Grid>

        {/* System Health */}
        <Grid item xs={12} md={6}>
          <Card sx={{ height: '100%' }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                System Health
              </Typography>
              
              {healthStatus ? (
                <Box>
                  <Box display="flex" alignItems="center" gap={1} mb={2}>
                    <Chip
                      label={healthStatus.status.toUpperCase()}
                      color={healthStatus.status === 'healthy' ? 'success' : 'error'}
                      variant="outlined"
                    />
                    <Typography variant="body2" color="text.secondary">
                      Uptime: {healthStatus.uptime}
                    </Typography>
                  </Box>

                  <Box>
                    <Typography variant="subtitle2" gutterBottom>
                      Service Status:
                    </Typography>
                    <Box display="flex" flexDirection="column" gap={1}>
                      <Box display="flex" justifyContent="space-between">
                        <Typography variant="body2">API Server:</Typography>
                        <Chip
                          size="small"
                          label={healthStatus.services.api}
                          color={healthStatus.services.api === 'operational' ? 'success' : 'error'}
                        />
                      </Box>
                      <Box display="flex" justifyContent="space-between">
                        <Typography variant="body2">AI Engine:</Typography>
                        <Chip
                          size="small"
                          label={healthStatus.services.prediction_engine}
                          color={healthStatus.services.prediction_engine === 'ready' ? 'success' : 'error'}
                        />
                      </Box>
                      <Box display="flex" justifyContent="space-between">
                        <Typography variant="body2">Data Pipeline:</Typography>
                        <Chip
                          size="small"
                          label={healthStatus.services.data_ingestion}
                          color={healthStatus.services.data_ingestion === 'active' ? 'success' : 'error'}
                        />
                      </Box>
                    </Box>
                  </Box>
                </Box>
              ) : (
                <Typography variant="body2" color="text.secondary">
                  System status unavailable
                </Typography>
              )}
            </CardContent>
          </Card>
        </Grid>

        {/* Individual Risk Cards */}
        {predictions && Object.entries(predictions.details).map(([type, prediction]) => (
          <Grid item xs={12} sm={6} md={3} key={type}>
            <Card sx={{ height: '100%', position: 'relative' }}>
              <CardContent>
                <Box display="flex" alignItems="center" mb={2}>
                  <Box sx={{ color: getRiskColor(prediction.risk_level), mr: 1 }}>
                    {getRiskIcon(type)}
                  </Box>
                  <Typography variant="h6">
                    {type.charAt(0).toUpperCase() + type.slice(1)}
                  </Typography>
                </Box>

                <Box mb={2}>
                  <Chip
                    label={prediction.risk_level.toUpperCase()}
                    size="small"
                    sx={{
                      bgcolor: getRiskColor(prediction.risk_level),
                      color: 'white',
                    }}
                  />
                </Box>

                <Box mb={2}>
                  <Typography variant="body2" color="text.secondary" gutterBottom>
                    Confidence
                  </Typography>
                  <LinearProgress
                    variant="determinate"
                    value={prediction.confidence * 100}
                    sx={{
                      height: 8,
                      borderRadius: 4,
                      bgcolor: 'grey.200',
                      '& .MuiLinearProgress-bar': {
                        bgcolor: getRiskColor(prediction.risk_level),
                      },
                    }}
                  />
                  <Typography variant="caption" color="text.secondary">
                    {(prediction.confidence * 100).toFixed(1)}%
                  </Typography>
                </Box>

                <Box>
                  <Typography variant="caption" color="text.secondary">
                    Time horizon: {(prediction as any).time_horizon ?? 0}h
                  </Typography>
                </Box>
              </CardContent>
            </Card>
          </Grid>
        ))}

        {/* Real-Time Data Card */}
        {realTimeData && (
          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Box display="flex" alignItems="center" mb={2}>
                  <NetworkIcon color="primary" sx={{ mr: 1 }} />
                  <Typography variant="h6">
                    Real-Time Sensor Data
                  </Typography>
                </Box>
                
                <Grid container spacing={2}>
                  <Grid item xs={6}>
                    <Typography variant="body2" color="text.secondary">Temperature</Typography>
                    <Typography variant="h6">{realTimeData.temperature}°C</Typography>
                  </Grid>
                  <Grid item xs={6}>
                    <Typography variant="body2" color="text.secondary">Humidity</Typography>
                    <Typography variant="h6">{realTimeData.humidity}%</Typography>
                  </Grid>
                  <Grid item xs={6}>
                    <Typography variant="body2" color="text.secondary">Wind Speed</Typography>
                    <Typography variant="h6">{realTimeData.wind_speed} m/s</Typography>
                  </Grid>
                  <Grid item xs={6}>
                    <Typography variant="body2" color="text.secondary">Pressure</Typography>
                    <Typography variant="h6">{realTimeData.pressure} hPa</Typography>
                  </Grid>
                  {realTimeData.precipitation && realTimeData.precipitation > 0 && (
                    <Grid item xs={6}>
                      <Typography variant="body2" color="text.secondary">Precipitation</Typography>
                      <Typography variant="h6">{realTimeData.precipitation} mm/h</Typography>
                    </Grid>
                  )}
                </Grid>
              </CardContent>
            </Card>
          </Grid>
        )}

        {/* Emergency Status Card */}
        {emergencyStatus && (
          <Grid item xs={12}>
            <Card>
              <CardContent>
                <Box display="flex" alignItems="center" mb={2}>
                  <EmergencyIcon color="error" sx={{ mr: 1 }} />
                  <Typography variant="h6">
                    Emergency Status
                  </Typography>
                </Box>
                
                <Grid container spacing={3}>
                  <Grid item xs={12} sm={6} md={3}>
                    <Box textAlign="center">
                      <Typography variant="h4" color="primary">
                        {emergencyStatus.active_incidents}
                      </Typography>
                      <Typography variant="body2" color="text.secondary">
                        Active Incidents
                      </Typography>
                    </Box>
                  </Grid>
                  <Grid item xs={12} sm={6} md={3}>
                    <Box textAlign="center">
                      <Typography variant="h4" color="success.main">
                        {emergencyStatus.shelters_open}
                      </Typography>
                      <Typography variant="body2" color="text.secondary">
                        Shelters Open
                      </Typography>
                    </Box>
                  </Grid>
                  <Grid item xs={12} sm={6} md={3}>
                    <Box textAlign="center">
                      <Chip
                        label={emergencyStatus.emergency_level.toUpperCase()}
                        color={emergencyStatus.emergency_level === 'low' ? 'success' : 'warning'}
                        variant="outlined"
                      />
                      <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                        Alert Level
                      </Typography>
                    </Box>
                  </Grid>
                  <Grid item xs={12} sm={6} md={3}>
                    <Box textAlign="center">
                      <Typography variant="body2" color="text.secondary">
                        Next Update
                      </Typography>
                      <Typography variant="body2">
                        {new Date(emergencyStatus.next_update).toLocaleTimeString()}
                      </Typography>
                    </Box>
                  </Grid>
                </Grid>

                {emergencyStatus.evacuation_zones.length > 0 && (
                  <Box mt={2}>
                    <Typography variant="subtitle2" gutterBottom>
                      Evacuation Zones:
                    </Typography>
                    <Box display="flex" gap={1}>
                      {emergencyStatus.evacuation_zones.map((zone) => (
                        <Chip
                          key={zone}
                          label={zone}
                          color="warning"
                          size="small"
                          variant="outlined"
                        />
                      ))}
                    </Box>
                  </Box>
                )}

                <Box mt={2}>
                  <Typography variant="body2" color="text.secondary">
                    {emergencyStatus.summary}
                  </Typography>
                </Box>
              </CardContent>
            </Card>
          </Grid>
        )}

      </Grid>
    </Container>
  );
};

export default Dashboard;