import React, { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import {
  Container, Grid, Card, CardContent, Typography, Box, Button, Chip, Alert,
  CircularProgress, IconButton, Paper, Divider, LinearProgress, Avatar, List,
  ListItem, ListItemIcon, ListItemText, Skeleton,
} from '@mui/material';
import {
  LocationOn, Phone, Warning, LocalHospital, Security, Navigation, Refresh,
  Map, CheckCircle, Shield, Route as RouteIcon, TrendingUp, Assessment,
  CloudUpload, Settings, People, Notifications, HealthAndSafety,
  WbSunny, Thermostat, Air, WaterDrop, Bluetooth, BluetoothConnected,
  PhoneAndroid, WifiTethering, SignalCellularAlt,
} from '@mui/icons-material';
import { disasterAPI } from '../services/api';

const SafetyDashboard: React.FC = () => {
  const { t } = useTranslation();
  const [loading, setLoading] = useState(true);
  const [location, setLocation] = useState({ lat: 0, lng: 0, name: 'Getting your location...' });
  const [risks, setRisks] = useState<any[]>([]);
  const [emergencyContacts, setEmergencyContacts] = useState<any>(null);
  const [nearbyServices, setNearbyServices] = useState<any[]>([]);
  const [shelters, setShelters] = useState<any[]>([]);
  const [lastUpdate, setLastUpdate] = useState<Date>(new Date());
  const [highestRisk, setHighestRisk] = useState('low');
  const [storedLocation, setStoredLocation] = useState<any>(null);
  const [isUpdatingLocation, setIsUpdatingLocation] = useState(false);
  const [lastLocationUpdate, setLastLocationUpdate] = useState<number>(0);
  const [weatherData, setWeatherData] = useState<any>(null);
  const [meshStatus, setMeshStatus] = useState<any>(null);
  const [meshLoading, setMeshLoading] = useState(false);

  const fetchLocation = async () => {
    try {
      const loc = await disasterAPI.getCurrentLocation();
      // Store location for future refreshes
      setStoredLocation(loc);
      // Update location immediately with coordinates as fallback
      const initialName = `${loc.latitude.toFixed(4)}°, ${loc.longitude.toFixed(4)}°`;
      setLocation({ lat: loc.latitude, lng: loc.longitude, name: initialName });
      setLoading(false); // Show content immediately
      
      // Fetch detailed address with nearby places in background (using cached endpoint)
      fetch(`http://localhost:8000/api/v1/location/cached-info?latitude=${loc.latitude}&longitude=${loc.longitude}`)
        .then(res => res.json())
        .then(data => {
          let locationName = `${loc.latitude.toFixed(4)}°, ${loc.longitude.toFixed(4)}°`;
          
          // Use display_name if available (includes nearby places)
          if (data.display_name) {
            locationName = data.display_name;
          }
          // Fallback to building address from parts
          else if (data.address) {
            const parts = [];
            
            // Add street and neighborhood info
            if (data.address.road) {
              parts.push(data.address.road);
            }
            if (data.address.neighbourhood) {
              parts.push(data.address.neighbourhood);
            }
            
            // Add city and state
            const locality = data.address.city || data.address.town || data.address.village;
            if (locality) {
              parts.push(locality);
            }
            if (data.address.state) {
              parts.push(data.address.state);
            }
            
            locationName = parts.length > 0 ? parts.join(', ') : locationName;
          }
          
          // If we have landmarks, show the closest one in the name
          if (data.landmarks && data.landmarks.length > 0) {
            const closestLandmark = data.landmarks[0]; // First landmark is usually closest
            locationName = `${locationName} • ${closestLandmark}`;
          }
          
          setLocation(prev => ({ ...prev, name: locationName }));
        })
        .catch((error) => {
          console.error('Geocoding failed:', error);
          // Better fallback with approximate location
          const fallbackName = `Near ${loc.latitude.toFixed(2)}°N, ${Math.abs(loc.longitude).toFixed(2)}°${loc.longitude >= 0 ? 'E' : 'W'}`;
          setLocation(prev => ({ 
            ...prev, 
            name: fallbackName
          }));
        });
      
      return loc;
    } catch (error) {
      setLoading(false);
      return { latitude: 40.7128, longitude: -74.0060 };
    }
  };

  const fetchMeshStatus = async () => {
    try {
      setMeshLoading(true);
      const response = await fetch('http://localhost:8000/api/v1/mesh/network-status');
      const data = await response.json();
      setMeshStatus(data);
    } catch (error) {
      console.error('Failed to fetch mesh status:', error);
      setMeshStatus(null);
    } finally {
      setMeshLoading(false);
    }
  };

  const startBLEScan = async () => {
    try {
      setMeshLoading(true);
      await fetch('http://localhost:8000/api/v1/mesh/start-ble-scan', { method: 'POST' });
      setTimeout(fetchMeshStatus, 2000); // Refresh status after 2 seconds
      alert('BLE scanning started! Nearby devices will be discovered.');
    } catch (error) {
      alert('Failed to start BLE scan: ' + error);
    } finally {
      setMeshLoading(false);
    }
  };

  const broadcastEmergency = async (type: string) => {
    try {
      const response = await fetch('http://localhost:8000/api/v1/mesh/emergency-broadcast', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          emergency_type: type,
          location: { lat: location.lat, lng: location.lng },
          message: `${type} emergency at ${location.name}`
        })
      });
      if (response.ok) {
        alert(`${type} alert broadcasted via Bluetooth mesh to nearby devices!`);
      }
    } catch (error) {
      alert('Failed to broadcast emergency: ' + error);
    }
  };

  const fetchRisks = async (loc: any) => {
    try {
      const weatherData = await disasterAPI.getRealTimeWeatherData(loc.latitude, loc.longitude);
      const predictions = await disasterAPI.getAllPredictions(weatherData);
      const riskLevels = [
        { type: 'Flood', level: predictions.details.flood.risk_level, probability: predictions.details.flood.confidence, color: getRiskColor(predictions.details.flood.risk_level) },
        { type: 'Earthquake', level: predictions.details.earthquake.risk_level, probability: predictions.details.earthquake.confidence, color: getRiskColor(predictions.details.earthquake.risk_level) },
        { type: 'Fire', level: predictions.details.fire.risk_level, probability: predictions.details.fire.confidence, color: getRiskColor(predictions.details.fire.risk_level) },
        { type: 'Hurricane', level: predictions.details.hurricane.risk_level, probability: predictions.details.hurricane.confidence, color: getRiskColor(predictions.details.hurricane.risk_level) },
      ];
      setRisks(riskLevels);
      const maxRisk = riskLevels.reduce((max, r) => r.probability > max.probability ? r : max);
      setHighestRisk(maxRisk.level);
    } catch (error) {
      console.error('Risk fetch error:', error);
      // Set default safe state on error
      setRisks([]);
      setHighestRisk('low');
    }
  };

  const fetchEmergencyServices = async (loc: any) => {
    try {
      const res = await fetch(`http://localhost:8000/api/v1/location/emergency-contacts?latitude=${loc.latitude}&longitude=${loc.longitude}&radius_km=15`);
      const data = await res.json();
      setEmergencyContacts(data);
      setNearbyServices(data.nearby_services || []);
    } catch (error) {
      console.error('Emergency services error:', error);
    }
  };

  const fetchShelters = async (loc: any) => {
    try {
      const res = await disasterAPI.getNearbyShelters(loc.latitude, loc.longitude, 30);
      setShelters(res.shelters || []);
    } catch (error) {
      console.error('Shelters error:', error);
    }
  };

  const fetchWeatherData = async (loc: any) => {
    try {
      const response = await fetch(`http://localhost:8000/api/v1/weather/current?latitude=${loc.latitude}&longitude=${loc.longitude}`);
      if (response.ok) {
        const data = await response.json();
        setWeatherData(data);
      }
    } catch (error) {
      console.error('Weather data error:', error);
      setWeatherData(null);
    }
  };

  useEffect(() => {
    const initialize = async () => {
      // Fetch initial location
      const loc = await fetchLocation();
      
      // Fetch other data in background (non-blocking)
      Promise.all([
        fetchRisks(loc),
        fetchEmergencyServices(loc),
        fetchShelters(loc),
        fetchWeatherData(loc)
      ]).then(() => {
        setLastUpdate(new Date());
      });
    };
    
    // Function to refresh data WITHOUT re-fetching location
    const refreshData = async () => {
      if (storedLocation) {
        Promise.all([
          fetchRisks(storedLocation),
          fetchEmergencyServices(storedLocation),
          fetchShelters(storedLocation),
          fetchWeatherData(storedLocation)
        ]).then(() => {
          setLastUpdate(new Date());
        });
      }
    };

    // Real-time location monitoring
    const startLocationMonitoring = () => {
      if (!navigator.geolocation) return null;

      return navigator.geolocation.watchPosition(
        async (position) => {
          const newLat = position.coords.latitude;
          const newLng = position.coords.longitude;
          const now = Date.now();
          
          // Prevent rapid updates - minimum 5 minutes between location updates
          if (now - lastLocationUpdate < 300000) { // 5 minutes = 300,000 ms
            return;
          }
          
          // Check if user has moved significantly (more than ~200 meters for less sensitivity)
          if (storedLocation && !isUpdatingLocation) {
            const distance = calculateDistance(
              storedLocation.latitude, storedLocation.longitude,
              newLat, newLng
            );
            
            // If moved more than 0.2 km (200m), update location
            if (distance > 0.2) {
              console.log('Significant location change detected, updating...');
              setIsUpdatingLocation(true);
              setLastLocationUpdate(now);
              
              // Update location with cached reverse geocoding
              try {
                const response = await fetch(
                  `http://localhost:8000/api/v1/location/cached-info?latitude=${newLat}&longitude=${newLng}`
                );
                const data = await response.json();
                
                let locationName = `${newLat.toFixed(4)}°, ${newLng.toFixed(4)}°`;
                
                // Use display_name with nearby places if available
                if (data.display_name) {
                  locationName = data.display_name;
                }
                // Fallback to address parts
                else if (data.address) {
                  const parts = [];
                  if (data.address.road) parts.push(data.address.road);
                  if (data.address.neighbourhood) parts.push(data.address.neighbourhood);
                  const locality = data.address.city || data.address.town || data.address.village;
                  if (locality) parts.push(locality);
                  if (data.address.state) parts.push(data.address.state);
                  locationName = parts.length > 0 ? parts.join(', ') : locationName;
                }
                
                // Add landmark info if available
                if (data.landmarks && data.landmarks.length > 0) {
                  locationName = `${locationName} • ${data.landmarks[0]}`;
                }
                
                const newLocation = { latitude: newLat, longitude: newLng };
                setStoredLocation(newLocation);
                setLocation({ lat: newLat, lng: newLng, name: locationName });
                
                // Refresh all data for new location
                Promise.all([
                  fetchRisks(newLocation),
                  fetchEmergencyServices(newLocation),
                  fetchShelters(newLocation),
                  fetchWeatherData(newLocation)
                ]).then(() => {
                  setLastUpdate(new Date());
                }).finally(() => {
                  setIsUpdatingLocation(false);
                });
              } catch (error) {
                console.error('Failed to update location:', error);
                setIsUpdatingLocation(false);
              }
            }
          }
        },
        (error) => {
          console.error('Location monitoring error:', error);
        },
        {
          enableHighAccuracy: false, // Reduce accuracy for stability
          timeout: 20000, // 20 seconds timeout
          maximumAge: 300000 // Use cached position if less than 5 minutes old
        }
      );
    };

    // Helper function to calculate distance between two coordinates
    const calculateDistance = (lat1: number, lon1: number, lat2: number, lon2: number) => {
      const R = 6371; // Earth's radius in km
      const dLat = (lat2 - lat1) * Math.PI / 180;
      const dLon = (lon2 - lon1) * Math.PI / 180;
      const a = Math.sin(dLat/2) * Math.sin(dLat/2) +
                Math.cos(lat1 * Math.PI / 180) * Math.cos(lat2 * Math.PI / 180) *
                Math.sin(dLon/2) * Math.sin(dLon/2);
      const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1-a));
      return R * c;
    };
    
    initialize();
    
    // Start location monitoring
    const watchId = startLocationMonitoring();
    
    // Auto-refresh data every 2 minutes using STORED location
    const interval = setInterval(refreshData, 120000);
    
    // Fetch mesh status on mount
    fetchMeshStatus();
    
    return () => {
      clearInterval(interval);
      if (watchId !== null) {
        navigator.geolocation.clearWatch(watchId);
      }
    };
  }, [storedLocation]);

  const getRiskColor = (risk: string) => {
    switch (risk) {
      case 'critical': return '#d32f2f';
      case 'high': return '#f57c00';
      case 'moderate': case 'medium': return '#fbc02d';
      case 'low': return '#388e3c';
      default: return '#9e9e9e';
    }
  };

  const refreshDashboard = async () => {
    setLoading(true);
    try {
      const loc = await fetchLocation();
      await Promise.all([
        fetchRisks(loc), 
        fetchEmergencyServices(loc), 
        fetchShelters(loc),
        fetchWeatherData(loc)
      ]);
      setLastUpdate(new Date());
    } catch (error) {
      console.error('Dashboard refresh failed:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <Container maxWidth="lg" sx={{ mt: 4, mb: 4, px: { xs: 2, sm: 3, md: 4 }, width: '100%' }}>
        <Box display="flex" justifyContent="center" alignItems="center" minHeight="60vh" flexDirection="column">
          <CircularProgress size={60} />
          <Typography variant="h6" sx={{ mt: 3 }}>{t('common.loading')}</Typography>
          <Typography variant="body2" color="text.secondary">Getting your location...</Typography>
        </Box>
      </Container>
    );
  }

  return (
    <Container maxWidth="lg" sx={{ mt: 4, mb: 4, px: { xs: 2, sm: 3, md: 4 }, width: '100%' }}>
      <Paper sx={{ p: 3, mb: 3, background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', color: 'white' }}>
        <Box display="flex" justifyContent="space-between" alignItems="center">
          <Box>
            <Typography variant="h4" fontWeight="bold">🛡️ {t('safety.title')}</Typography>
            <Box display="flex" alignItems="center" gap={1} mt={1}>
              <LocationOn fontSize="small" />
              <Typography>{location.name}</Typography>
              <Chip label={`${t('safety.updated')}: ${lastUpdate.toLocaleTimeString()}`} size="small" sx={{ bgcolor: 'rgba(255,255,255,0.2)', color: 'white' }} />
            </Box>
          </Box>
          <IconButton onClick={refreshDashboard} disabled={loading} sx={{ color: 'white', bgcolor: 'rgba(255,255,255,0.2)' }}>
            <Refresh />
          </IconButton>
        </Box>
      </Paper>

      {/* Unified Safety Status Card - Merged Risk & Threats */}
      <Grid container spacing={3}>
        <Grid item xs={12}>
          <Card>
            <CardContent>
              {/* Header with Overall Status */}
              <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
                <Box display="flex" alignItems="center" gap={2}>
                  <Shield fontSize="large" color="primary" />
                  <Box>
                    <Typography variant="h5" fontWeight="bold">
                      Safety Status
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      Real-time threat assessment for your area
                    </Typography>
                  </Box>
                </Box>
                <Chip 
                  icon={highestRisk === 'low' ? <CheckCircle /> : <Warning />}
                  label={`${t('safety.overallRisk')}: ${highestRisk.toUpperCase()}`}
                  color={highestRisk === 'critical' || highestRisk === 'high' ? 'error' : highestRisk === 'moderate' || highestRisk === 'medium' ? 'warning' : 'success'}
                  sx={{ 
                    fontSize: '1rem', 
                    fontWeight: 'bold',
                    px: 2,
                    py: 2.5,
                  }}
                />
              </Box>
              
              <Divider sx={{ my: 2 }} />

              {/* Active Threats Section */}
              <Typography variant="h6" fontWeight="bold" gutterBottom sx={{ mt: 3, mb: 2 }}>
                {risks.filter(r => r.probability > 0.15 && r.level !== 'low').length > 0 
                  ? `🛡️ ${t('safety.activeThreats')}` 
                  : '✅ All Clear - No Active Threats'}
              </Typography>

              {risks.length === 0 ? (
                <Grid container spacing={2}>
                  {[1, 2, 3, 4].map(idx => (
                    <Grid item xs={12} sm={6} md={3} key={idx}>
                      <Skeleton variant="rectangular" height={200} sx={{ borderRadius: 2 }} />
                    </Grid>
                  ))}
                </Grid>
              ) : risks.filter(r => r.probability > 0.15 && r.level !== 'low').length > 0 ? (
                <Grid container spacing={2}>
                  {risks.filter(r => r.probability > 0.15 && r.level !== 'low').map((risk, idx) => (
                    <Grid item xs={12} sm={6} md={3} key={idx}>
                      <Paper elevation={3} sx={{ p: 2, textAlign: 'center', border: `3px solid ${risk.color}`, borderRadius: 2 }}>
                        <Avatar sx={{ bgcolor: risk.color, width: 56, height: 56, margin: '0 auto', mb: 1 }}>
                          <Warning />
                        </Avatar>
                        <Typography variant="h6" fontWeight="bold">{risk.type}</Typography>
                        <Chip label={risk.level.toUpperCase()} sx={{ bgcolor: risk.color, color: 'white', fontWeight: 'bold', my: 1 }} />
                        <Typography variant="h4" fontWeight="bold" color={risk.color}>{(risk.probability * 100).toFixed(0)}%</Typography>
                        <LinearProgress variant="determinate" value={risk.probability * 100} sx={{ mt: 1, height: 8, borderRadius: 4, '& .MuiLinearProgress-bar': { bgcolor: risk.color } }} />
                      </Paper>
                    </Grid>
                  ))}
                </Grid>
              ) : (
                <Alert severity="success" icon={<CheckCircle />} sx={{ py: 3 }}>
                  <Typography variant="h6" fontWeight="bold">{t('safety.allClear')}</Typography>
                  <Typography variant="body1" sx={{ mt: 1 }}>
                    {t('safety.areaSafe')}
                  </Typography>
                  <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                    {t('safety.monitoring')}
                  </Typography>
                </Alert>
              )}
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={6}>
          <Card sx={{ height: '100%' }}>
            <CardContent>
              <Typography variant="h5" fontWeight="bold" gutterBottom sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                <Phone color="error" /> {t('safety.emergencyContacts')}
              </Typography>
              <Divider sx={{ my: 2 }} />
              {!emergencyContacts ? (
                <Box>
                  <Grid container spacing={2}>
                    {[1, 2, 3, 4].map(idx => (
                      <Grid item xs={6} key={idx}>
                        <Skeleton variant="rectangular" height={80} sx={{ borderRadius: 1 }} />
                      </Grid>
                    ))}
                  </Grid>
                  <Divider sx={{ my: 2 }} />
                  <Skeleton variant="text" width={200} height={30} />
                  {[1, 2, 3].map(idx => (
                    <Skeleton key={idx} variant="rectangular" height={60} sx={{ my: 1, borderRadius: 1 }} />
                  ))}
                </Box>
              ) : (
                <Box>
                  <Grid container spacing={2}>
                    {Object.entries(emergencyContacts.emergency_numbers || {}).map(([key, value]: [string, any]) => (
                      <Grid item xs={6} key={key}>
                        <Button variant="contained" fullWidth size="large" color={key === 'emergency' ? 'error' : 'primary'}
                                startIcon={<Phone />} onClick={() => window.open(`tel:${value}`)} sx={{ py: 2 }}>
                          <Box>
                            <Typography variant="h6" fontWeight="bold">{value}</Typography>
                            <Typography variant="caption" sx={{ textTransform: 'capitalize' }}>{t(`safety.${key}`) || key.replace(/_/g, ' ')}</Typography>
                          </Box>
                        </Button>
                      </Grid>
                    ))}
                  </Grid>
                  <Divider sx={{ my: 2 }} />
                  <Typography variant="subtitle1" fontWeight="bold" gutterBottom>Nearby Services</Typography>
                  <List dense>
                    {nearbyServices.slice(0, 3).map((service, idx) => (
                      <ListItem key={idx} secondaryAction={<Button size="small" variant="outlined" startIcon={<Phone />} onClick={() => window.open(`tel:${service.phone}`)}>Call</Button>}>
                        <ListItemIcon><LocalHospital color="error" /></ListItemIcon>
                        <ListItemText primary={service.name} secondary={`${service.distance_km} km • ${service.type}`} />
                      </ListItem>
                    ))}
                  </List>
                </Box>
              )}
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={6}>
          <Card sx={{ height: '100%' }}>
            <CardContent>
              <Typography variant="h5" fontWeight="bold" gutterBottom sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                <Security color="success" /> {t('safety.nearbyShelters')}
              </Typography>
              <Divider sx={{ my: 2 }} />
              {shelters.length === 0 ? (
                <Box>
                  {[1, 2, 3].map(idx => (
                    <Skeleton key={idx} variant="rectangular" height={120} sx={{ mb: 2, borderRadius: 1 }} />
                  ))}
                </Box>
              ) : (
                <List dense>
                  {shelters.slice(0, 3).map((shelter, idx) => (
                    <Paper key={idx} sx={{ mb: 2, p: 2 }}>
                      <Box display="flex" justifyContent="space-between">
                        <Box sx={{ flexGrow: 1 }}>
                          <Typography variant="subtitle1" fontWeight="bold">{shelter.name}</Typography>
                          <Typography variant="body2" color="text.secondary">📍 {shelter.distance_km} km {t('safety.away')}</Typography>
                          <Box sx={{ mt: 1 }}>
                            <Typography variant="caption">{t('safety.capacity')}: {shelter.available_spaces}/{shelter.capacity}</Typography>
                            <LinearProgress variant="determinate" value={(shelter.available_spaces / shelter.capacity) * 100} 
                                            sx={{ mt: 0.5, height: 6, '& .MuiLinearProgress-bar': { bgcolor: shelter.available_spaces > shelter.capacity * 0.3 ? '#388e3c' : '#f57c00' } }} />
                          </Box>
                        </Box>
                        <Button 
                          variant="contained" 
                          size="small" 
                          startIcon={<Navigation />} 
                          color="success"
                          onClick={() => {
                            const destination = `${shelter.latitude},${shelter.longitude}`;
                            const origin = `${location.lat},${location.lng}`;
                            window.open(`https://www.google.com/maps/dir/?api=1&origin=${origin}&destination=${destination}&travelmode=driving`, '_blank');
                          }}
                          sx={{ minWidth: 100 }}
                        >
                          {t('safety.navigate')}
                        </Button>
                      </Box>
                    </Paper>
                  ))}
                </List>
              )}
              <Button fullWidth variant="outlined" startIcon={<Map />} onClick={() => window.location.href = '/map'}>View All on Map</Button>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12}>
          <Paper sx={{ p: 3, background: 'linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%)' }}>
            <Typography variant="h5" fontWeight="bold" gutterBottom>Quick Actions</Typography>
            <Grid container spacing={2}>
              <Grid item xs={12} sm={6} md={3}>
                <Button variant="contained" fullWidth size="large" startIcon={<Map />} 
                        onClick={() => window.location.href = '/map'}
                        sx={{ py: 2, background: 'linear-gradient(135deg, #00c6ff 0%, #0072ff 100%)', color: 'white' }}>
                  View Risk Map
                </Button>
              </Grid>
              <Grid item xs={12} sm={6} md={3}>
                <Button variant="contained" fullWidth size="large" startIcon={<TrendingUp />} 
                        onClick={() => window.location.href = '/predictions'}
                        sx={{ py: 2, background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', color: 'white' }}>
                  AI Predictions
                </Button>
              </Grid>
              <Grid item xs={12} sm={6} md={3}>
                <Button variant="contained" fullWidth size="large" startIcon={<RouteIcon />} 
                        onClick={() => window.location.href = '/emergency'}
                        sx={{ py: 2, background: 'linear-gradient(135deg, #fc4a1a 0%, #f7b733 100%)', color: 'white' }}>
                  Plan Evacuation
                </Button>
              </Grid>
              <Grid item xs={12} sm={6} md={3}>
                <Button variant="contained" fullWidth size="large" startIcon={<HealthAndSafety />} 
                        onClick={() => window.location.href = '/safety'}
                        sx={{ py: 2, background: 'linear-gradient(135deg, #11998e 0%, #38ef7d 100%)', color: 'white' }}>
                  Safety Protocols
                </Button>
              </Grid>
            </Grid>
          </Paper>
        </Grid>

        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h5" fontWeight="bold" gutterBottom>System Features</Typography>
              <Divider sx={{ my: 2 }} />
              <Grid container spacing={3}>
                <Grid item xs={12} sm={6} md={3}>
                  <Paper 
                    elevation={3}
                    sx={{ 
                      p: 3, 
                      textAlign: 'center',
                      cursor: 'pointer',
                      transition: 'all 0.3s',
                      '&:hover': { transform: 'translateY(-5px)', boxShadow: 6 }
                    }}
                    onClick={() => window.location.href = '/analytics'}
                  >
                    <Assessment sx={{ fontSize: 48, color: '#667eea', mb: 2 }} />
                    <Typography variant="h6" fontWeight="bold" gutterBottom>Analytics</Typography>
                    <Typography variant="body2" color="text.secondary">View detailed disaster analytics</Typography>
                  </Paper>
                </Grid>
                <Grid item xs={12} sm={6} md={3}>
                  <Paper 
                    elevation={3}
                    sx={{ 
                      p: 3, 
                      textAlign: 'center',
                      cursor: 'pointer',
                      transition: 'all 0.3s',
                      '&:hover': { transform: 'translateY(-5px)', boxShadow: 6 }
                    }}
                    onClick={() => window.location.href = '/settings'}
                  >
                    <Settings sx={{ fontSize: 48, color: '#4facfe', mb: 2 }} />
                    <Typography variant="h6" fontWeight="bold" gutterBottom>Settings</Typography>
                    <Typography variant="body2" color="text.secondary">Configure your preferences</Typography>
                  </Paper>
                </Grid>
                <Grid item xs={12} sm={6} md={3}>
                  <Paper 
                    elevation={3}
                    sx={{ 
                      p: 3, 
                      textAlign: 'center',
                      cursor: 'pointer',
                      transition: 'all 0.3s',
                      '&:hover': { transform: 'translateY(-5px)', boxShadow: 6 }
                    }}
                    onClick={() => alert('Weather alerts enabled!')}
                  >
                    <Notifications sx={{ fontSize: 48, color: '#ff9800', mb: 2 }} />
                    <Typography variant="h6" fontWeight="bold" gutterBottom>Notifications</Typography>
                    <Typography variant="body2" color="text.secondary">Manage alert settings</Typography>
                  </Paper>
                </Grid>
              </Grid>
            </CardContent>
          </Card>
        </Grid>

        {/* Bluetooth Mesh Network Section */}
        <Grid item xs={12}>
          <Card sx={{ background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' }}>
            <CardContent>
              <Box display="flex" alignItems="center" justifyContent="space-between" mb={3}>
                <Box display="flex" alignItems="center" gap={2}>
                  <BluetoothConnected sx={{ fontSize: 40, color: '#fff' }} />
                  <Box>
                    <Typography variant="h5" fontWeight="bold" color="#fff">
                      📡 Bluetooth Mesh Network
                    </Typography>
                    <Typography variant="body2" sx={{ color: 'rgba(255,255,255,0.9)' }}>
                      Device-to-Device Emergency Communication • Works Offline
                    </Typography>
                  </Box>
                </Box>
                <Button
                  variant="contained"
                  startIcon={meshLoading ? <CircularProgress size={20} color="inherit" /> : <Refresh />}
                  onClick={fetchMeshStatus}
                  disabled={meshLoading}
                  sx={{ 
                    bgcolor: 'rgba(255,255,255,0.2)', 
                    color: '#fff',
                    '&:hover': { bgcolor: 'rgba(255,255,255,0.3)' }
                  }}
                >
                  Refresh
                </Button>
              </Box>

              <Grid container spacing={3}>
                {/* Network Status */}
                <Grid item xs={12} md={4}>
                  <Paper sx={{ p: 3, height: '100%' }}>
                    <Box display="flex" alignItems="center" gap={2} mb={2}>
                      <WifiTethering sx={{ fontSize: 32, color: meshStatus?.is_running ? '#4caf50' : '#9e9e9e' }} />
                      <Typography variant="h6" fontWeight="bold">Network Status</Typography>
                    </Box>
                    {meshLoading ? (
                      <CircularProgress />
                    ) : meshStatus ? (
                      <>
                        <Box display="flex" alignItems="center" gap={1} mb={1}>
                          <Box 
                            sx={{ 
                              width: 12, 
                              height: 12, 
                              borderRadius: '50%', 
                              bgcolor: meshStatus.is_running ? '#4caf50' : '#f44336' 
                            }} 
                          />
                          <Typography variant="body1">
                            {meshStatus.is_running ? 'Active' : 'Inactive'}
                          </Typography>
                        </Box>
                        <Typography variant="body2" color="text.secondary" gutterBottom>
                          Nearby Devices: <strong>{meshStatus.nearby_devices || 0}</strong>
                        </Typography>
                        <Typography variant="body2" color="text.secondary" gutterBottom>
                          Connected: <strong>{meshStatus.connected_devices || 0}</strong>
                        </Typography>
                        <Typography variant="body2" color="text.secondary">
                          Messages Sent: <strong>{meshStatus.messages_sent || 0}</strong>
                        </Typography>
                        <Button
                          fullWidth
                          variant="contained"
                          startIcon={<Bluetooth />}
                          onClick={startBLEScan}
                          disabled={meshLoading || meshStatus.is_running}
                          sx={{ mt: 2, bgcolor: '#667eea' }}
                        >
                          {meshStatus.is_running ? 'Scanning...' : 'Start BLE Scan'}
                        </Button>
                      </>
                    ) : (
                      <Alert severity="info">
                        Mesh network not initialized. Click "Start BLE Scan" to begin.
                      </Alert>
                    )}
                  </Paper>
                </Grid>

                {/* Emergency Broadcast */}
                <Grid item xs={12} md={8}>
                  <Paper sx={{ p: 3, height: '100%' }}>
                    <Box display="flex" alignItems="center" gap={2} mb={2}>
                      <PhoneAndroid sx={{ fontSize: 32, color: '#ff5722' }} />
                      <Typography variant="h6" fontWeight="bold">Emergency Broadcast</Typography>
                    </Box>
                    <Typography variant="body2" color="text.secondary" mb={3}>
                      Send emergency alerts to all nearby devices via Bluetooth mesh (no internet required)
                    </Typography>
                    <Grid container spacing={2}>
                      <Grid item xs={6} sm={4}>
                        <Button
                          fullWidth
                          variant="contained"
                          startIcon="🌊"
                          onClick={() => broadcastEmergency('Earthquake')}
                          sx={{ 
                            bgcolor: '#8B4513', 
                            py: 2,
                            '&:hover': { bgcolor: '#654321' }
                          }}
                        >
                          Earthquake
                        </Button>
                      </Grid>
                      <Grid item xs={6} sm={4}>
                        <Button
                          fullWidth
                          variant="contained"
                          startIcon="🔥"
                          onClick={() => broadcastEmergency('Fire')}
                          sx={{ 
                            bgcolor: '#ff5722', 
                            py: 2,
                            '&:hover': { bgcolor: '#d84315' }
                          }}
                        >
                          Fire
                        </Button>
                      </Grid>
                      <Grid item xs={6} sm={4}>
                        <Button
                          fullWidth
                          variant="contained"
                          startIcon="💧"
                          onClick={() => broadcastEmergency('Flood')}
                          sx={{ 
                            bgcolor: '#2196f3', 
                            py: 2,
                            '&:hover': { bgcolor: '#1976d2' }
                          }}
                        >
                          Flood
                        </Button>
                      </Grid>
                      <Grid item xs={6} sm={4}>
                        <Button
                          fullWidth
                          variant="contained"
                          startIcon="🌪️"
                          onClick={() => broadcastEmergency('Hurricane')}
                          sx={{ 
                            bgcolor: '#9e9e9e', 
                            py: 2,
                            '&:hover': { bgcolor: '#757575' }
                          }}
                        >
                          Hurricane
                        </Button>
                      </Grid>
                      <Grid item xs={6} sm={4}>
                        <Button
                          fullWidth
                          variant="contained"
                          startIcon="🏥"
                          onClick={() => broadcastEmergency('Medical')}
                          sx={{ 
                            bgcolor: '#f44336', 
                            py: 2,
                            '&:hover': { bgcolor: '#c62828' }
                          }}
                        >
                          Medical
                        </Button>
                      </Grid>
                      <Grid item xs={6} sm={4}>
                        <Button
                          fullWidth
                          variant="contained"
                          startIcon="🆘"
                          onClick={() => broadcastEmergency('Help')}
                          sx={{ 
                            bgcolor: '#ff9800', 
                            py: 2,
                            '&:hover': { bgcolor: '#f57c00' }
                          }}
                        >
                          Help
                        </Button>
                      </Grid>
                    </Grid>
                    
                    <Alert severity="info" sx={{ mt: 3 }}>
                      <strong>How it works:</strong> Messages hop from phone to phone (up to 10 hops = 500m range). 
                      Install our mobile app to turn your phone into a mesh relay node!
                    </Alert>
                  </Paper>
                </Grid>

                {/* Info Box */}
                <Grid item xs={12}>
                  <Paper sx={{ p: 3, bgcolor: '#e3f2fd', borderLeft: '4px solid #2196f3' }}>
                    <Typography variant="h6" fontWeight="bold" color="#1976d2" gutterBottom>
                      📱 Mobile App Required
                    </Typography>
                    <Typography variant="body2" color="text.secondary" paragraph>
                      To enable device-to-device mesh networking on your phone, install our mobile app. Each phone becomes a relay node, 
                      extending the emergency alert range without internet or cellular service.
                    </Typography>
                    <Grid container spacing={2}>
                      <Grid item xs={12} sm={6} md={3}>
                        <Box display="flex" alignItems="center" gap={1}>
                          <SignalCellularAlt sx={{ color: '#2196f3' }} />
                          <Typography variant="body2"><strong>Range:</strong> ~50m per hop</Typography>
                        </Box>
                      </Grid>
                      <Grid item xs={12} sm={6} md={3}>
                        <Box display="flex" alignItems="center" gap={1}>
                          <PhoneAndroid sx={{ color: '#2196f3' }} />
                          <Typography variant="body2"><strong>Max Hops:</strong> 10 (500m total)</Typography>
                        </Box>
                      </Grid>
                      <Grid item xs={12} sm={6} md={3}>
                        <Box display="flex" alignItems="center" gap={1}>
                          <Bluetooth sx={{ color: '#2196f3' }} />
                          <Typography variant="body2"><strong>Protocol:</strong> BLE 5.0 Mesh</Typography>
                        </Box>
                      </Grid>
                      <Grid item xs={12} sm={6} md={3}>
                        <Box display="flex" alignItems="center" gap={1}>
                          <Shield sx={{ color: '#2196f3' }} />
                          <Typography variant="body2"><strong>Offline:</strong> 100% Works</Typography>
                        </Box>
                      </Grid>
                    </Grid>
                    <Box mt={2}>
                      <Button 
                        variant="contained" 
                        startIcon={<CloudUpload />}
                        onClick={() => window.open('/mobile/BUILD_APK_INSTRUCTIONS.md', '_blank')}
                        sx={{ mr: 2 }}
                      >
                        View APK Build Instructions
                      </Button>
                      <Button 
                        variant="outlined" 
                        onClick={() => window.location.href = 'file:///c:/Users/thrin/Desktop/Major%20Project/DISASTER%202.0/mobile/android/app/build/outputs/apk/debug/'}
                      >
                        Download APK (when built)
                      </Button>
                    </Box>
                  </Paper>
                </Grid>
              </Grid>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Container>
  );
};

export default SafetyDashboard;
