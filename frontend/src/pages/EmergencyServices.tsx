import React, { useState, useEffect } from 'react';
import {
  Container,
  Typography,
  Paper,
  Box,
  Grid,
  Card,
  CardContent,
  CardHeader,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  Button,
  Chip,
  Alert,
  CircularProgress,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  Tabs,
  Tab,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  IconButton,
  Divider,
  Avatar,
  Badge,
} from '@mui/material';
import {
  LocalHospital as HospitalIcon,
  Security as ShelterIcon,
  Phone as PhoneIcon,
  LocationOn as LocationIcon,
  Route as RouteIcon,
  Warning as WarningIcon,
  ExpandMore as ExpandMoreIcon,
  Navigation as NavigationIcon,
  Wifi as WifiIcon,
  Restaurant as FoodIcon,
  Pets as PetsIcon,
  Shower as ShowerIcon,
  ChildCare as ChildCareIcon,
  Refresh as RefreshIcon,
} from '@mui/icons-material';
import { disasterAPI, adminAPI, EmergencyShelter, SafeRoute, AdminContact } from '../services/api';

interface TabPanelProps {
  children?: React.ReactNode;
  index: number;
  value: number;
}

const TabPanel: React.FC<TabPanelProps> = ({ children, value, index }) => (
  <div hidden={value !== index}>
    {value === index && <Box sx={{ pt: 3 }}>{children}</Box>}
  </div>
);

const EmergencyServices: React.FC = () => {
  const [tabValue, setTabValue] = useState(0);
  const [currentLocation, setCurrentLocation] = useState<{ lat: number; lng: number; name: string }>({
    lat: 0, lng: 0, name: "Getting your location..."
  });
  const [shelters, setShelters] = useState<EmergencyShelter[]>([]);
  const [adminContacts, setAdminContacts] = useState<AdminContact[]>([]);
  const [contactsLoaded, setContactsLoaded] = useState(false);
  const [primaryPhone, setPrimaryPhone] = useState<string | null>(null);
  const [userSettings, setUserSettings] = useState<any>(null);
  const [route, setRoute] = useState<SafeRoute | null>(null);
  const [loading, setLoading] = useState<{ [key: string]: boolean }>({});
  const [error, setError] = useState<string | null>(null);
  const [routeDialogOpen, setRouteDialogOpen] = useState(false);
  const [destinationLat, setDestinationLat] = useState('');
  const [destinationLng, setDestinationLng] = useState('');
  const [lastUpdate, setLastUpdate] = useState<Date>(new Date());
  const [searchRadius, setSearchRadius] = useState(50); // Default 50km radius

  const handleTabChange = (event: React.SyntheticEvent, newValue: number) => {
    setTabValue(newValue);
  };

  const setLoadingState = (key: string, value: boolean) => {
    setLoading(prev => ({ ...prev, [key]: value }));
  };

  const fetchCurrentLocation = async () => {
    try {
      const location = await disasterAPI.getCurrentLocation();
      
      // Set location immediately with coordinates
      const tempLocation = { 
        lat: location.latitude, 
        lng: location.longitude,
        name: "Locating..."
      };
      setCurrentLocation(tempLocation);
      
      // Get city name from reverse geocoding
      try {
        const response = await fetch(
          `http://localhost:8000/api/v1/location/reverse-geocode?latitude=${location.latitude}&longitude=${location.longitude}`
        );
        const data = await response.json();
        
        // Extract complete detailed address
        let cityName = `${location.latitude.toFixed(4)}°, ${location.longitude.toFixed(4)}°`;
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
          
          // Join all parts
          cityName = parts.length > 0 
            ? parts.join(', ') 
            : `${location.latitude.toFixed(4)}°, ${location.longitude.toFixed(4)}°`;
        }
        
        const convertedLocation = { 
          lat: location.latitude, 
          lng: location.longitude,
          name: cityName
        };
        setCurrentLocation(convertedLocation);
        setLastUpdate(new Date());
        return convertedLocation;
      } catch (geocodeErr) {
        console.error('Reverse geocoding failed:', geocodeErr);
        // Use coordinates as fallback
        const coordLocation = {
          lat: location.latitude,
          lng: location.longitude,
          name: `${location.latitude.toFixed(4)}°, ${location.longitude.toFixed(4)}°`
        };
        setCurrentLocation(coordLocation);
        setLastUpdate(new Date());
        return coordLocation;
      }
    } catch (err: any) {
      setError('Could not get current location. Please enable location services.');
      throw new Error('Location access required');
    }
  };

  const fetchShelters = async (location: { lat: number; lng: number }) => {
    setLoadingState('shelters', true);
    try {
      const [locationsRes, campsRes] = await Promise.all([
        adminAPI.getLocations(),
        adminAPI.getCamps(),
      ]);

      const locMap = new Map<string, { lat: number; lng: number; name: string }>();
      locationsRes.forEach(l => locMap.set(l.id, { lat: l.latitude, lng: l.longitude, name: l.name }));

      const toRad = (v: number) => (v * Math.PI) / 180;
      const haversineKm = (lat1: number, lon1: number, lat2: number, lon2: number) => {
        const R = 6371;
        const dLat = toRad(lat2 - lat1);
        const dLon = toRad(lon2 - lon1);
        const a = Math.sin(dLat / 2) ** 2 + Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLon / 2) ** 2;
        const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
        return R * c;
      };

      const mapped: EmergencyShelter[] = campsRes
        .map(c => {
          const loc = locMap.get(c.location_id);
          if (!loc) return null;
          const distance_km = haversineKm(location.lat, location.lng, loc.lat, loc.lng);
          const available_spaces = Math.max(0, (c.capacity || 0) - (c.current_occupancy || 0));
          return {
            id: c.id,
            name: c.name,
            address: c.address,
            latitude: loc.lat,
            longitude: loc.lng,
            capacity: c.capacity,
            available_spaces,
            contact: c.contact_phone,
            distance_km: Math.round(distance_km * 100) / 100,
            facilities: Array.isArray(c.facilities) ? c.facilities : [],
            shelter_type: 'Relief Camp',
            status: available_spaces > 0 && c.status !== 'closed' ? 'Open' : 'Full',
          } as EmergencyShelter;
        })
        .filter(Boolean) as EmergencyShelter[];

      const nearby = mapped.filter(s => s.distance_km <= searchRadius);

      setShelters(nearby.sort((a, b) => a.distance_km - b.distance_km));
    } catch (err: any) {
      setError(err.message || 'Failed to fetch shelters');
    } finally {
      setLoadingState('shelters', false);
    }
  };

  const fetchContacts = async () => {
    setLoadingState('contacts', true);
    try {
      const list = await adminAPI.getContacts();
      setAdminContacts(list);
      // choose primary contact by priority (lowest number) or type 'emergency' if present
      const sorted = [...list].sort((a, b) => (a.priority ?? 999) - (b.priority ?? 999));
      const preferred = sorted.find(c => (c.type || '').toLowerCase().includes('emergency')) || sorted[0];
      setPrimaryPhone(preferred ? preferred.phone : null);
      setContactsLoaded(true);
    } catch (err: any) {
      setError(err.message || 'Failed to fetch emergency contacts');
    } finally {
      setLoadingState('contacts', false);
    }
  };

  const refreshLocation = async () => {
    const location = await fetchCurrentLocation();
    await Promise.all([
      fetchShelters(location),
      fetchContacts(),
    ]);
  };

  const calculateRoute = async () => {
    if (!currentLocation || !destinationLat || !destinationLng) return;

    setLoadingState('route', true);
    try {
      const response = await disasterAPI.getSafeRoute(
        currentLocation.lat,
        currentLocation.lng,
        parseFloat(destinationLat),
        parseFloat(destinationLng),
        true
      );
      setRoute(response.route);
      setRouteDialogOpen(false);
    } catch (err: any) {
      setError(err.message || 'Failed to calculate route');
    } finally {
      setLoadingState('route', false);
    }
  };

  useEffect(() => {
    const initializeData = async () => {
      // Load admin user page settings first
      let settingsObj: any = null;
      try {
        const resp = await adminAPI.getSettings('user_page');
        settingsObj = resp?.settings || null;
        setUserSettings(settingsObj);
      } catch {}

      const location = await fetchCurrentLocation();
      await Promise.all([
        fetchShelters(location),
        fetchContacts(),
      ]);
    };

    initializeData();
    
    // Use watchPosition for real-time location updates
    const watchId = navigator.geolocation.watchPosition(
      async (position) => {
        const newLocation = {
          lat: position.coords.latitude,
          lng: position.coords.longitude,
          name: currentLocation?.name || 'Updating...'
        };
        
        // Only update if location changed significantly (more than ~100 meters)
        if (!currentLocation || 
            Math.abs(currentLocation.lat - newLocation.lat) > 0.001 ||
            Math.abs(currentLocation.lng - newLocation.lng) > 0.001) {
          
          setCurrentLocation(newLocation);
          setLastUpdate(new Date());
          
          // Fetch updated location name
          try {
            const response = await fetch(
              `http://localhost:8000/api/v1/location/reverse-geocode?latitude=${newLocation.lat}&longitude=${newLocation.lng}`
            );
            const data = await response.json();
            
            let cityName = `${position.coords.latitude.toFixed(4)}°, ${position.coords.longitude.toFixed(4)}°`;
            if (data.city || data.display_name) {
              const parts = [];
              if (data.city) parts.push(data.city);
              if (data.state) parts.push(data.state);
              if (data.country) parts.push(data.country);
              cityName = parts.length > 0 ? parts.join(', ') : data.display_name;
            }
            
            const updatedLocation = { ...newLocation, name: cityName };
            setCurrentLocation(updatedLocation);
            
            // Refresh shelters for updated location (admin contacts are static)
            await fetchShelters(updatedLocation);
          } catch (err) {
            console.error('Failed to update location details:', err);
          }
        }
      },
      (error) => console.error('Location watch error:', error),
      {
        enableHighAccuracy: true,
        maximumAge: 10000,
        timeout: 5000
      }
    );
    return () => {
      navigator.geolocation.clearWatch(watchId);
    };
  }, []);

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'critical': return 'error';
      case 'high': return 'warning';
      case 'medium': return 'info';
      case 'low': return 'success';
      default: return 'default';
    }
  };

  const getEmergencyLevelColor = (level: string) => {
    switch (level) {
      case 'critical': return '#d32f2f';
      case 'high': return '#f57c00';
      case 'moderate': return '#fbc02d';
      case 'low': return '#388e3c';
      default: return '#9e9e9e';
    }
  };

  const getFacilityIcon = (facility: string) => {
    const facilityLower = facility.toLowerCase();
    if (facilityLower.includes('medical')) return <HospitalIcon />;
    if (facilityLower.includes('food')) return <FoodIcon />;
    if (facilityLower.includes('pet')) return <PetsIcon />;
    if (facilityLower.includes('wifi')) return <WifiIcon />;
    if (facilityLower.includes('shower')) return <ShowerIcon />;
    if (facilityLower.includes('child')) return <ChildCareIcon />;
    return <ShelterIcon />;
  };

  if (userSettings && userSettings.enableEmergencyServices === false) {
    return (
      <Container maxWidth="lg" sx={{ mt: 4, mb: 4, px: { xs: 2, sm: 3, md: 4 }, width: '100%' }}>
        <Paper sx={{ p: 3 }}>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
            <Box>
              <Typography variant="h4" gutterBottom>
                Emergency Services
              </Typography>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                <LocationIcon fontSize="small" color="primary" />
                <Typography variant="body2" color="text.secondary">
                  {currentLocation.name} • Updated: {lastUpdate.toLocaleTimeString()}
                </Typography>
              </Box>
            </Box>
          </Box>
          <Alert severity="warning">Emergency Services are disabled by your administrator.</Alert>
        </Paper>
      </Container>
    );
  }

  return (
    <Container maxWidth="lg" sx={{ mt: 4, mb: 4, px: { xs: 2, sm: 3, md: 4 }, width: '100%' }}>
      <Paper sx={{ p: 3 }}>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
          <Box>
            <Typography variant="h4" gutterBottom>
              Emergency Services
            </Typography>
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 2 }}>
              <LocationIcon fontSize="small" color="primary" />
              <Typography variant="body2" color="text.secondary">
                {currentLocation.name} • Updated: {lastUpdate.toLocaleTimeString()}
              </Typography>
              <IconButton size="small" onClick={refreshLocation} disabled={!!(loading.shelters || loading.contacts)}>
                {loading.shelters || loading.contacts ? <CircularProgress size={16} /> : <NavigationIcon fontSize="small" />}
              </IconButton>
            </Box>
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
              <Typography variant="body2" color="text.secondary">
                Search radius:
              </Typography>
              <TextField
                size="small"
                type="number"
                value={searchRadius}
                onChange={(e) => {
                  const newRadius = parseInt(e.target.value) || 50;
                  setSearchRadius(newRadius);
                  if (currentLocation) {
                    fetchShelters(currentLocation);
                  }
                }}
                inputProps={{ min: 5, max: 200, step: 5 }}
                sx={{ width: 80 }}
              />
              <Typography variant="body2" color="text.secondary">
                km
              </Typography>
            </Box>
          </Box>
          <Box>
            <Button
              variant="contained"
              color="error"
              startIcon={<PhoneIcon />}
              onClick={() => primaryPhone && window.open(`tel:${primaryPhone}`)}
              disabled={!primaryPhone || !contactsLoaded}
            >
              Call {primaryPhone ? primaryPhone : 'Emergency'}
            </Button>
          </Box>
        </Box>

        {error && (
          <Alert severity="error" sx={{ mb: 2 }} onClose={() => setError(null)}>
            {error}
          </Alert>
        )}


        {/* Emergency status section removed: only admin-managed data is shown */}

        <Tabs value={tabValue} onChange={handleTabChange} sx={{ borderBottom: 1, borderColor: 'divider' }}>
          <Tab label="Emergency Shelters" icon={<ShelterIcon />} />
          <Tab label="Emergency Contacts" icon={<PhoneIcon />} />
          <Tab label="Safe Routes" icon={<RouteIcon />} />
        </Tabs>

        {/* Emergency Shelters Tab */}
        <TabPanel value={tabValue} index={0}>
          <Box sx={{ mb: 2 }}>
            <Box display="flex" justifyContent="space-between" alignItems="center">
              <Box>
                <Typography variant="h6" gutterBottom>
                  Nearby Emergency Shelters
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  📍 {shelters.length} shelters found within 50km of {currentLocation.name}
                </Typography>
              </Box>
              <IconButton onClick={refreshLocation} disabled={loading.shelters} size="small">
                {loading.shelters ? <CircularProgress size={20} /> : <RefreshIcon />}
              </IconButton>
            </Box>
          </Box>

          {loading.shelters ? (
            <Box sx={{ display: 'flex', justifyContent: 'center', py: 4 }}>
              <CircularProgress />
            </Box>
          ) : (
            <Grid container spacing={2}>
              {shelters.map((shelter) => (
                <Grid item xs={12} md={6} key={shelter.id}>
                  <Card sx={{ height: '100%' }}>
                    <CardHeader
                      avatar={
                        <Badge
                          badgeContent={shelter.status === 'Open' ? '✓' : '✗'}
                          color={shelter.status === 'Open' ? 'success' : 'error'}
                        >
                          <Avatar sx={{ bgcolor: shelter.status === 'Open' ? 'success.main' : 'error.main' }}>
                            <ShelterIcon />
                          </Avatar>
                        </Badge>
                      }
                      title={shelter.name}
                      subheader={
                        <Box>
                          <Typography variant="body2" color="text.secondary">
                            {shelter.address} • {shelter.distance_km}km away
                          </Typography>
                          <Chip 
                            label={shelter.shelter_type} 
                            size="small" 
                            sx={{ mt: 0.5 }}
                          />
                        </Box>
                      }
                    />
                    <CardContent>
                      <Box sx={{ mb: 2 }}>
                        <Typography variant="body2" color="text.secondary">
                          Capacity: {shelter.available_spaces}/{shelter.capacity} available
                        </Typography>
                        <Box 
                          sx={{ 
                            width: '100%', 
                            height: 8, 
                            bgcolor: 'grey.200', 
                            borderRadius: 1, 
                            mt: 0.5 
                          }}
                        >
                          <Box
                            sx={{
                              width: `${(shelter.available_spaces / shelter.capacity) * 100}%`,
                              height: '100%',
                              bgcolor: shelter.available_spaces > shelter.capacity * 0.3 ? 'success.main' : 'warning.main',
                              borderRadius: 1,
                            }}
                          />
                        </Box>
                      </Box>

                      <Box sx={{ mb: 2 }}>
                        <Typography variant="subtitle2" gutterBottom>
                          Facilities
                        </Typography>
                        <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5 }}>
                          {shelter.facilities.map((facility, index) => (
                            <Chip
                              key={index}
                              label={facility}
                              size="small"
                              icon={getFacilityIcon(facility)}
                              variant="outlined"
                            />
                          ))}
                        </Box>
                      </Box>

                      <Box sx={{ display: 'flex', justifyContent: 'space-between', mt: 2 }}>
                        <Button
                          size="small"
                          startIcon={<PhoneIcon />}
                          onClick={() => window.open(`tel:${shelter.contact}`)}
                        >
                          Call
                        </Button>
                        <Button
                          size="small"
                          startIcon={<NavigationIcon />}
                          onClick={() => {
                            // Open Google Maps with directions to the shelter
                            const mapsUrl = `https://www.google.com/maps/dir/?api=1&destination=${shelter.latitude},${shelter.longitude}`;
                            window.open(mapsUrl, '_blank');
                          }}
                        >
                          Get Directions
                        </Button>
                      </Box>
                    </CardContent>
                  </Card>
                </Grid>
              ))}
            </Grid>
          )}
        </TabPanel>

        {/* Emergency Contacts Tab */}
        <TabPanel value={tabValue} index={1}>
          <Box sx={{ mb: 2 }}>
            <Box display="flex" justifyContent="space-between" alignItems="center">
              <Box>
                <Typography variant="h6" gutterBottom>Emergency Contacts</Typography>
                <Typography variant="body2" color="text.secondary">Configured by administrator</Typography>
              </Box>
              <IconButton onClick={fetchContacts} disabled={!!loading.contacts} size="small">
                {loading.contacts ? <CircularProgress size={20} /> : <RefreshIcon />}
              </IconButton>
            </Box>
          </Box>

          {loading.contacts ? (
            <Box sx={{ display: 'flex', justifyContent: 'center', py: 4 }}>
              <CircularProgress />
            </Box>
          ) : adminContacts.length === 0 ? (
            <Alert severity="info">No admin emergency contacts configured yet.</Alert>
          ) : (
            <Grid container spacing={2}>
              {adminContacts.map((c) => (
                <Grid item xs={12} md={6} key={c.id}>
                  <Card>
                    <CardContent>
                      <Typography variant="h6">{c.name}</Typography>
                      <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1 }}>
                        {c.type && <Chip label={c.type} size="small" />}
                        {typeof c.priority === 'number' && <Chip label={`Priority ${c.priority}`} size="small" />}
                        {!c.is_active && <Chip label="Inactive" size="small" color="default" />}
                      </Box>
                      {c.description && (
                        <Typography variant="body2" color="text.secondary" sx={{ mb: 1 }}>
                          {c.description}
                        </Typography>
                      )}
                      <Box sx={{ display: 'flex', gap: 1 }}>
                        <Button variant="contained" startIcon={<PhoneIcon />} onClick={() => window.open(`tel:${c.phone}`)}>
                          Call {c.phone}
                        </Button>
                      </Box>
                    </CardContent>
                  </Card>
                </Grid>
              ))}
            </Grid>
          )}
        </TabPanel>

        {/* Safe Routes Tab */}
        <TabPanel value={tabValue} index={2}>
          <Grid container spacing={2}>
            <Grid item xs={12} md={6}>
              <Card>
                <CardHeader title="Calculate Safe Route" />
                <CardContent>
                  <TextField
                    label="Destination Latitude"
                    fullWidth
                    value={destinationLat}
                    onChange={(e) => setDestinationLat(e.target.value)}
                    sx={{ mb: 2 }}
                  />
                  <TextField
                    label="Destination Longitude"
                    fullWidth
                    value={destinationLng}
                    onChange={(e) => setDestinationLng(e.target.value)}
                    sx={{ mb: 2 }}
                  />
                  <Button variant="contained" startIcon={<RouteIcon />} onClick={calculateRoute} disabled={loading.route}>
                    {loading.route ? 'Calculating...' : 'Get Route'}
                  </Button>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} md={6}>
              {route ? (
                <Card>
                  <CardHeader title={`Route ${route.route_id}`} />
                  <CardContent>
                    <Typography variant="body2">Distance: {route.distance_km} km</Typography>
                    <Typography variant="body2">Estimated Time: {route.estimated_time_minutes} minutes</Typography>
                    <Typography variant="body2">Safety Score: {(route.safety_score * 100).toFixed(0)}%</Typography>
                    {route.hazards && route.hazards.length > 0 && (
                      <Box sx={{ mt: 2 }}>
                        <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                          Potential Hazards
                        </Typography>
                        <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5 }}>
                          {route.hazards.map((hazard, index) => (
                            <Chip key={index} label={hazard} size="small" color="warning" icon={<WarningIcon />} />
                          ))}
                        </Box>
                      </Box>
                    )}
                    <Box sx={{ mt: 2 }}>
                      <Typography variant="subtitle2">Instructions</Typography>
                      <List dense>
                        {route.instructions.map((instruction, i) => (
                          <ListItem key={i}>
                            <ListItemText primary={instruction} />
                          </ListItem>
                        ))}
                      </List>
                    </Box>
                  </CardContent>
                </Card>
              ) : (
                <Alert severity="info">Enter a destination and click Get Route to see details.</Alert>
              )}
            </Grid>
          </Grid>
        </TabPanel>

        {/* Route Planning Dialog */}
        <Dialog open={routeDialogOpen} onClose={() => setRouteDialogOpen(false)} maxWidth="sm" fullWidth>
          <DialogTitle>Plan Safe Route</DialogTitle>
          <DialogContent>
            <Box sx={{ pt: 1 }}>
              <TextField
                fullWidth
                label="Destination Latitude"
                value={destinationLat}
                onChange={(e) => setDestinationLat(e.target.value)}
                type="number"
                sx={{ mb: 2 }}
              />
              <TextField
                fullWidth
                label="Destination Longitude"
                value={destinationLng}
                onChange={(e) => setDestinationLng(e.target.value)}
                type="number"
                sx={{ mb: 2 }}
              />
              <Alert severity="info" sx={{ mt: 2 }}>
                The route will automatically avoid known hazard areas and provide the safest path.
              </Alert>
            </Box>
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setRouteDialogOpen(false)}>Cancel</Button>
            <Button 
              onClick={calculateRoute} 
              variant="contained"
              disabled={!destinationLat || !destinationLng || loading.route}
            >
              {loading.route ? <CircularProgress size={24} /> : 'Calculate Route'}
            </Button>
          </DialogActions>
        </Dialog>
      </Paper>
    </Container>
  );
};

export default EmergencyServices;