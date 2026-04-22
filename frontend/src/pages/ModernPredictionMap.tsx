/**
 * Modern Prediction Map - Google Navigation Style
 * Features:
 * - Google Navigation-style location pin (blue arrow/dot)
 * - Clean sidebar UI with all controls
 * - Live natural disasters with color-coded danger levels
 * - Modern, professional interface
 */

import React, { useState, useEffect, useCallback, useRef } from 'react';
import {
  Container,
  Typography,
  Paper,
  Box,
  Card,
  CardContent,
  Grid,
  Chip,
  IconButton,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  Alert,
  CircularProgress,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Switch,
  FormControlLabel,
  Slider,
  Fab,
  Tooltip,
  Badge,
  Avatar,
  List,
  ListItem,
  ListItemText,
  ListItemAvatar,
  Divider,
  Drawer,
  AppBar,
  useTheme,
  useMediaQuery,
  Collapse,
  TextField,
  InputAdornment,
  Tabs,
  Tab,
} from '@mui/material';
import {
  MyLocation as MyLocationIcon,
  Refresh as RefreshIcon,
  Warning as WarningIcon,
  Info as InfoIcon,
  Settings as SettingsIcon,
  Layers as LayersIcon,
  Satellite as SatelliteIcon,
  Map as MapIcon,
  Navigation as NavigationIcon,
  LocalHospital as HospitalIcon,
  Security as ShelterIcon,
  Notifications as NotificationsIcon,
  FilterList as FilterIcon,
  Fullscreen as FullscreenIcon,
  FullscreenExit as FullscreenExitIcon,
  Close as CloseIcon,
  Menu as MenuIcon,
  Search as SearchIcon,
  ExpandMore as ExpandMoreIcon,
  ExpandLess as ExpandLessIcon,
  LocationOn as LocationOnIcon,
  ZoomIn as ZoomInIcon,
  ZoomOut as ZoomOutIcon,
} from '@mui/icons-material';
import { GoogleMap, Marker, Circle, InfoWindow, HeatmapLayer } from '@react-google-maps/api';
import { disasterAPI, CombinedPredictionResult } from '../services/api';
import { useGoogleMaps } from '../contexts/GoogleMapsContext';

// Enhanced interfaces
interface LiveDisaster {
  id: string;
  type: 'earthquake' | 'flood' | 'wildfire' | 'hurricane' | 'tornado' | 'tsunami' | 'volcanic' | 'landslide';
  severity: 'low' | 'moderate' | 'high' | 'critical';
  location: {
    lat: number;
    lng: number;
    name: string;
    country: string;
  };
  magnitude?: number;
  depth?: number;
  radius: number;
  timestamp: string;
  description: string;
  source: string;
  alertLevel: 'green' | 'yellow' | 'orange' | 'red';
  affectedPopulation?: number;
}

interface UserLocation {
  lat: number;
  lng: number;
  accuracy: number;
  address: string;
  city: string;
  country: string;
  timestamp: Date;
  heading?: number; // For navigation arrow
}

// Color coding
const ALERT_COLORS = {
  green: '#4CAF50',
  yellow: '#FFEB3B',
  orange: '#FF9800',
  red: '#F44336',
};

const GOOGLE_MAPS_LIBRARIES: ("places" | "geometry" | "drawing" | "visualization")[] = [
  "places", "geometry", "drawing", "visualization"
];

const ModernPredictionMap: React.FC = () => {
  const theme = useTheme();
  const isMobile = useMediaQuery(theme.breakpoints.down('md'));
  
  // Core state
  const [userLocation, setUserLocation] = useState<UserLocation | null>(null);
  const [predictions, setPredictions] = useState<CombinedPredictionResult | null>(null);
  const [liveDisasters, setLiveDisasters] = useState<LiveDisaster[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  
  // Map state
  const [mapCenter, setMapCenter] = useState({ lat: 0, lng: 0 });
  const [mapZoom, setMapZoom] = useState(10);
  const [mapType, setMapType] = useState<'roadmap' | 'satellite' | 'hybrid' | 'terrain'>('roadmap');
  const [selectedDisaster, setSelectedDisaster] = useState<LiveDisaster | null>(null);
  
  // UI state
  const [sidebarOpen, setSidebarOpen] = useState(!isMobile); // Open on desktop, closed on mobile
  const [showHeatmap, setShowHeatmap] = useState(true);
  const [autoRefresh, setAutoRefresh] = useState(true);
  const [refreshInterval, setRefreshInterval] = useState(30);
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedSeverity, setSelectedSeverity] = useState<string>('all');
  const [selectedDisasterType, setSelectedDisasterType] = useState<string>('all');
  const [expandedSections, setExpandedSections] = useState({
    location: true,
    disasters: true,
    filters: false,
    settings: false
  });

  // Use shared Google Maps context (prevents re-loading when switching tabs)
  const { isLoaded: isGoogleMapsLoaded } = useGoogleMaps();
  const mapRef = useRef<google.maps.Map | null>(null);

  // Fetch disaster predictions for location
  const fetchPredictions = useCallback(async (lat: number, lng: number) => {
    try {
      const sensorData = await disasterAPI.getRealTimeWeatherData(lat, lng);
      const predictionResult = await disasterAPI.getAllPredictions(sensorData);
      setPredictions(predictionResult);
    } catch (err: any) {
      console.error('Prediction error:', err);
    }
  }, []);

  // Get user's location with navigation heading
  const getUserLocation = useCallback(async () => {
    if (!navigator.geolocation) {
      console.error('Geolocation is not supported by this browser');
      setError('Location services are required for this feature');
      return;
    }

    // Use cached location
    const cachedLocation = localStorage.getItem('userLocation');
    if (cachedLocation) {
      try {
        const cached = JSON.parse(cachedLocation);
        const age = Date.now() - new Date(cached.timestamp).getTime();
        if (age < 300000) {
          setUserLocation(cached);
          setMapCenter({ lat: cached.lat, lng: cached.lng });
          setMapZoom(14);
          return;
        }
      } catch (e) {}
    }

    try {
      // Watch position for heading (like Google Navigation)
      const watchId = navigator.geolocation.watchPosition(
        (position) => {
          const { latitude, longitude, accuracy, heading } = position.coords;
          
          setMapCenter({ lat: latitude, lng: longitude });
          setMapZoom(17); // Navigation zoom level
          
          fetch(`https://api.bigdatacloud.net/data/reverse-geocode-client?latitude=${latitude}&longitude=${longitude}&localityLanguage=en`)
            .then(response => response.json())
            .then(data => {
              const location: UserLocation = {
                lat: latitude,
                lng: longitude,
                accuracy: accuracy || 100,
                address: data.display_name || `${latitude.toFixed(4)}, ${longitude.toFixed(4)}`,
                city: data.city || data.locality || 'Unknown city',
                country: data.countryName || 'Unknown country',
                timestamp: new Date(),
                heading: heading || undefined
              };
              
              setUserLocation(location);
              localStorage.setItem('userLocation', JSON.stringify(location));
            })
            .catch(() => {
              const location: UserLocation = {
                lat: latitude,
                lng: longitude,
                accuracy: accuracy || 100,
                address: `${latitude.toFixed(4)}, ${longitude.toFixed(4)}`,
                city: 'Loading...',
                country: 'Loading...',
                timestamp: new Date(),
                heading: heading || undefined
              };
              setUserLocation(location);
            });
        },
        (error) => console.warn('Location error:', error),
        {
          enableHighAccuracy: true,
          timeout: 5000,
          maximumAge: 0
        }
      );

      // Stop watching after first successful position
      setTimeout(() => {
        navigator.geolocation.clearWatch(watchId);
      }, 10000);

    } catch (error: any) {
      console.error('Location fetch failed:', error);
      setError('Unable to get your location. Please enable location services.');
    }
  }, []);

  // Fetch live disasters
  const fetchLiveDisasters = useCallback(async () => {
    try {
      const earthquakeData: LiveDisaster[] = [];
      
      try {
        const usgsResponse = await fetch('https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_day.geojson');
        const usgsData = await usgsResponse.json();
        
        usgsData.features.slice(0, 50).forEach((feature: any) => {
          const props = feature.properties;
          const coords = feature.geometry.coordinates;
          
          if (props.mag >= 3.5) {
            let severity: 'low' | 'moderate' | 'high' | 'critical' = 'low';
            let alertLevel: 'green' | 'yellow' | 'orange' | 'red' = 'green';
            
            if (props.mag >= 7.0) {
              severity = 'critical';
              alertLevel = 'red';
            } else if (props.mag >= 6.0) {
              severity = 'high';
              alertLevel = 'orange';
            } else if (props.mag >= 4.5) {
              severity = 'moderate';
              alertLevel = 'yellow';
            }
            
            earthquakeData.push({
              id: feature.id,
              type: 'earthquake',
              severity,
              location: {
                lat: coords[1],
                lng: coords[0],
                name: props.place || 'Unknown location',
                country: props.place?.split(',').pop()?.trim() || 'Unknown'
              },
              magnitude: props.mag,
              depth: coords[2],
              radius: Math.max(10, props.mag * 15),
              timestamp: new Date(props.time).toISOString(),
              description: `Magnitude ${props.mag} earthquake - ${props.place}`,
              source: 'USGS',
              alertLevel,
              affectedPopulation: props.mag >= 6.0 ? Math.round(props.mag * 100000) : undefined
            });
          }
        });
      } catch (usgsError) {
        console.error('USGS API failed:', usgsError);
      }

      // Use only real earthquake data - no fake disasters
      setLiveDisasters(earthquakeData);
      
    } catch (error) {
      console.error('Error fetching disasters:', error);
      setLiveDisasters([]);
    }
  }, []);

  // Auto-refresh
  useEffect(() => {
    if (autoRefresh && refreshInterval > 0) {
      const interval = setInterval(() => {
        fetchLiveDisasters();
        if (userLocation) {
          fetchPredictions(userLocation.lat, userLocation.lng);
        }
      }, refreshInterval * 1000);
      return () => clearInterval(interval);
    }
  }, [autoRefresh, refreshInterval, userLocation, fetchLiveDisasters, fetchPredictions]);

  // Initial load - Get real location
  useEffect(() => {
    // Don't set default location, get real location instead
    fetchLiveDisasters();
    
    // Get real location immediately in background (no delay)
    getUserLocation();
  }, [getUserLocation, fetchLiveDisasters]);

  // Toggle section expansion
  const toggleSection = (section: keyof typeof expandedSections) => {
    setExpandedSections(prev => ({
      ...prev,
      [section]: !prev[section]
    }));
  };

  // Filter disasters
  const filteredDisasters = liveDisasters.filter(disaster => {
    const matchesSearch = searchTerm === '' || 
      disaster.description.toLowerCase().includes(searchTerm.toLowerCase()) ||
      disaster.location.name.toLowerCase().includes(searchTerm.toLowerCase());
    
    const matchesSeverity = selectedSeverity === 'all' || disaster.severity === selectedSeverity;
    const matchesType = selectedDisasterType === 'all' || disaster.type === selectedDisasterType;
    
    return matchesSearch && matchesSeverity && matchesType;
  });

  // Calculate distance between two points in meters
  const calculateDistance = (lat1: number, lng1: number, lat2: number, lng2: number): number => {
    if (!isGoogleMapsLoaded || typeof window === 'undefined' || !window.google || !window.google.maps) {
      return 0;
    }
    
    const origin = new window.google.maps.LatLng(lat1, lng1);
    const destination = new window.google.maps.LatLng(lat2, lng2);
    return window.google.maps.geometry.spherical.computeDistanceBetween(origin, destination);
  };

  // Format distance for display
  const formatDistance = (distanceInMeters: number): string => {
    if (distanceInMeters < 1000) {
      return `${Math.round(distanceInMeters)}m`;
    } else if (distanceInMeters < 10000) {
      return `${(distanceInMeters / 1000).toFixed(2)}km`;
    } else {
      return `${Math.round(distanceInMeters / 1000)}km`;
    }
  };

  // Get disaster info window HTML with colors
  const getDisasterInfoWindowContent = (disaster: LiveDisaster): string => {
    const color = ALERT_COLORS[disaster.alertLevel];
    const severityText = disaster.severity.toUpperCase();
    const typeText = disaster.type.toUpperCase();
    
    // Calculate distance from user if available
    let distanceText = '';
    if (userLocation) {
      const distance = calculateDistance(
        userLocation.lat,
        userLocation.lng,
        disaster.location.lat,
        disaster.location.lng
      );
      if (distance > 0) {
        distanceText = `<div style="margin-top: 8px; padding: 8px; background: #f5f5f5; border-radius: 4px;">
          <strong style="color: #1976d2;">📍 ${formatDistance(distance)} from your location</strong>
        </div>`;
      }
    }
    
    return `
      <div style="padding: 12px; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; max-width: 320px;">
        <div style="border-left: 4px solid ${color}; padding-left: 12px; margin-bottom: 12px;">
          <h3 style="margin: 0 0 8px 0; font-size: 18px; font-weight: bold; color: #333;">
            ${typeText} ALERT
          </h3>
          <span style="
            display: inline-block;
            padding: 4px 12px;
            background: ${color};
            color: white;
            border-radius: 12px;
            font-size: 11px;
            font-weight: bold;
            text-transform: uppercase;
          ">${severityText}</span>
        </div>
        
        <p style="margin: 0 0 12px 0; font-size: 14px; color: #555; line-height: 1.5;">
          ${disaster.description}
        </p>
        
        <div style="font-size: 12px; color: #777; line-height: 1.8;">
          <div><strong>📍 Location:</strong> ${disaster.location.name}</div>
          <div><strong>🕐 Time:</strong> ${new Date(disaster.timestamp).toLocaleString()}</div>
          ${disaster.magnitude ? `<div><strong>📊 Magnitude:</strong> ${disaster.magnitude}</div>` : ''}
          ${disaster.affectedPopulation ? `<div><strong>👥 Affected:</strong> ~${disaster.affectedPopulation.toLocaleString()} people</div>` : ''}
          <div><strong>📡 Source:</strong> ${disaster.source}</div>
        </div>
        
        ${distanceText}
        
        <button onclick="
          window.open('https://www.google.com/maps/dir/?api=1&destination=${disaster.location.lat},${disaster.location.lng}', '_blank');
        " style="
          margin-top: 12px;
          width: 100%;
          padding: 10px;
          background: ${color};
          color: white;
          border: none;
          border-radius: 6px;
          font-size: 14px;
          font-weight: bold;
          cursor: pointer;
          transition: opacity 0.2s;
        " onmouseover="this.style.opacity='0.8'" onmouseout="this.style.opacity='1'">
          🧭 Get Directions
        </button>
      </div>
    `;
  };

  // Get navigation-style location icon (Google Maps blue arrow)
  const getNavigationIcon = () => {
    if (!isGoogleMapsLoaded || typeof window === 'undefined' || !window.google || !window.google.maps) {
      return undefined;
    }

    const heading = userLocation?.heading || 0;
    
    // Create Google Navigation-style arrow icon
    return {
      path: window.google.maps.SymbolPath.FORWARD_CLOSED_ARROW,
      fillColor: '#4285F4', // Google Maps blue
      fillOpacity: 1,
      strokeColor: '#ffffff',
      strokeWeight: 3,
      scale: 6,
      rotation: heading,
      anchor: new window.google.maps.Point(0, 0),
    };
  };

  // Get precise location pin (not circle) - Google Maps blue dot style
  const getLocationPinIcon = () => {
    if (!isGoogleMapsLoaded || typeof window === 'undefined' || !window.google || !window.google.maps) {
      return undefined;
    }

    // Create Google Maps-style precise location pin
    // Using a filled circle with white border (exact location indicator)
    return {
      path: window.google.maps.SymbolPath.CIRCLE,
      fillColor: '#4285F4', // Google Maps blue
      fillOpacity: 1,
      strokeColor: '#ffffff', // White border
      strokeWeight: 5, // Thicker border for visibility
      scale: 14, // Larger, more precise pin
      anchor: new window.google.maps.Point(0, 0),
    };
  };

  // Get disaster marker icon
  const getDisasterMarkerIcon = (disaster: LiveDisaster) => {
    if (!isGoogleMapsLoaded || typeof window === 'undefined' || !window.google || !window.google.maps) {
      return undefined;
    }

    const color = ALERT_COLORS[disaster.alertLevel];
    const size = disaster.severity === 'critical' ? 50 : 
                 disaster.severity === 'high' ? 40 : 
                 disaster.severity === 'moderate' ? 30 : 20;

    return {
      path: window.google.maps.SymbolPath.CIRCLE,
      fillColor: color,
      fillOpacity: 0.9,
      strokeColor: '#ffffff',
      strokeWeight: 3,
      scale: size / 2,
    };
  };

  // Map container style
  const mapContainerStyle = {
    width: '100%',
    height: '100%',
    borderRadius: '8px',
  };

  // Map options
  const mapOptions: google.maps.MapOptions = {
    mapTypeId: mapType,
    zoomControl: true,
    mapTypeControl: false, // Disabled - using sidebar
    scaleControl: true,
    streetViewControl: false,
    rotateControl: false,
    fullscreenControl: false,
    styles: mapType === 'roadmap' ? [
      {
        featureType: 'poi',
        elementType: 'labels',
        stylers: [{ visibility: 'off' }],
      },
    ] : undefined,
  };

  const sidebarWidth = isMobile ? '100%' : 420;

  return (
    <Box sx={{ display: 'flex', height: '100vh', overflow: 'hidden' }}>
      {/* Main Map Area - Left Side */}
      <Box sx={{ flex: 1, position: 'relative', display: 'flex', flexDirection: 'column' }}>
        {/* Minimalist Top Bar */}
        <Paper
          elevation={0}
          sx={{
            p: 1.5,
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            borderRadius: 0,
            borderBottom: '1px solid',
            borderColor: 'divider',
            bgcolor: 'background.paper'
          }}
        >
          <Typography variant="h6" fontWeight="bold" sx={{ color: 'primary.main' }}>
            🗺️ Live Disaster Map
          </Typography>

          <Box sx={{ display: 'flex', gap: 1 }}>
            <Tooltip title="Get My Location">
              <IconButton 
                onClick={() => {
                  getUserLocation();
                  if (userLocation) {
                    setMapCenter({ lat: userLocation.lat, lng: userLocation.lng });
                    setMapZoom(17);
                  }
                }}
                size="small"
                sx={{ bgcolor: 'primary.main', color: 'white', '&:hover': { bgcolor: 'primary.dark' } }}
              >
                <MyLocationIcon fontSize="small" />
              </IconButton>
            </Tooltip>
            <Tooltip title="Refresh Data">
              <IconButton 
                onClick={() => {
                  fetchLiveDisasters();
                  if (userLocation) {
                    fetchPredictions(userLocation.lat, userLocation.lng);
                  }
                }}
                size="small"
              >
                <RefreshIcon fontSize="small" />
              </IconButton>
            </Tooltip>
            <Tooltip title={sidebarOpen ? 'Hide Panel' : 'Show Panel'}>
              <IconButton onClick={() => setSidebarOpen(!sidebarOpen)} size="small">
                {sidebarOpen ? <CloseIcon fontSize="small" /> : <MenuIcon fontSize="small" />}
              </IconButton>
            </Tooltip>
          </Box>
        </Paper>

        {/* Google Map - Full Size, Instant Load */}
        <Box sx={{ flex: 1, position: 'relative' }}>
          {!isGoogleMapsLoaded ? (
            <Box
              sx={{
                width: '100%',
                height: '100%',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                bgcolor: '#f5f5f5',
              }}
            >
              <CircularProgress />
            </Box>
          ) : (
            <GoogleMap
                mapContainerStyle={mapContainerStyle}
                center={mapCenter}
                zoom={mapZoom}
                options={mapOptions}
                onLoad={(map) => { mapRef.current = map; }}
              >
                {/* User Location - Precise Pin */}
                {userLocation && isGoogleMapsLoaded && window.google && window.google.maps && (
                  <>
                    <Marker
                      position={{ lat: userLocation.lat, lng: userLocation.lng }}
                      icon={getLocationPinIcon()}
                      title={`Your Location (Accuracy: ±${Math.round(userLocation.accuracy)}m)`}
                      zIndex={1001}
                      animation={window.google.maps.Animation.DROP}
                      optimized={false}
                    />
                    
                    {userLocation.heading !== undefined && (
                      <Marker
                        position={{ lat: userLocation.lat, lng: userLocation.lng }}
                        icon={getNavigationIcon()}
                        title="Your Direction"
                        zIndex={1000}
                        optimized={false}
                      />
                    )}
                  </>
                )}

                {/* Live Disaster Markers */}
                {isGoogleMapsLoaded && window.google && window.google.maps && filteredDisasters.map((disaster) => {
                  const icon = getDisasterMarkerIcon(disaster);
                  if (!icon) return null;
                  
                  return (
                    <Marker
                      key={disaster.id}
                      position={disaster.location}
                      icon={icon}
                      title={`${disaster.type.toUpperCase()} - ${disaster.severity.toUpperCase()}: ${disaster.description}`}
                      onClick={() => {
                        setSelectedDisaster(disaster);
                        setMapCenter(disaster.location);
                        setMapZoom(12);
                      }}
                      zIndex={disaster.severity === 'critical' ? 1000 : 
                              disaster.severity === 'high' ? 900 : 
                              disaster.severity === 'moderate' ? 800 : 700}
                    />
                  );
                })}

                {/* Disaster Affected Areas */}
                {filteredDisasters.map((disaster) => {
                  const color = ALERT_COLORS[disaster.alertLevel];
                  const strokeWeight = disaster.severity === 'critical' ? 4 : 
                                      disaster.severity === 'high' ? 3 : 
                                      disaster.severity === 'moderate' ? 2 : 1;
                  const fillOpacity = disaster.severity === 'critical' ? 0.3 : 
                                     disaster.severity === 'high' ? 0.25 : 
                                     disaster.severity === 'moderate' ? 0.2 : 0.15;
                  
                  return (
                    <Circle
                      key={`circle-${disaster.id}`}
                      center={disaster.location}
                      radius={disaster.radius * 1000}
                      options={{
                        fillColor: color,
                        fillOpacity: fillOpacity,
                        strokeColor: color,
                        strokeOpacity: 0.9,
                        strokeWeight: strokeWeight,
                        clickable: true,
                        zIndex: disaster.severity === 'critical' ? 100 : 
                                disaster.severity === 'high' ? 90 : 
                                disaster.severity === 'moderate' ? 80 : 70,
                      }}
                      onClick={() => {
                        setSelectedDisaster(disaster);
                        setMapCenter(disaster.location);
                        setMapZoom(12);
                      }}
                    />
                  );
                })}

                {/* Selected Disaster Info Window */}
                {selectedDisaster && isGoogleMapsLoaded && window.google && window.google.maps && (
                  <InfoWindow
                    position={selectedDisaster.location}
                    onCloseClick={() => setSelectedDisaster(null)}
                    options={{
                      pixelOffset: new window.google.maps.Size(0, -10),
                      maxWidth: 350,
                    }}
                  >
                    <Box sx={{ maxWidth: 320, p: 1.5 }}>
                      <Box sx={{
                        borderLeft: `4px solid ${ALERT_COLORS[selectedDisaster.alertLevel]}`,
                        paddingLeft: 1.5,
                        mb: 1.5
                      }}>
                        <Typography variant="h6" fontWeight="bold" gutterBottom>
                          {selectedDisaster.type.toUpperCase()} ALERT
                        </Typography>
                        
                        <Chip
                          label={selectedDisaster.severity.toUpperCase()}
                          size="small"
                          sx={{
                            bgcolor: ALERT_COLORS[selectedDisaster.alertLevel],
                            color: 'white',
                            fontSize: '11px',
                            fontWeight: 'bold',
                            height: '24px'
                          }}
                        />
                      </Box>
                      
                      <Typography variant="body2" sx={{ mb: 1.5, color: '#555' }}>
                        {selectedDisaster.description}
                      </Typography>
                      
                      <Box sx={{ fontSize: '12px', color: '#777', mb: 1 }}>
                        <Box><strong>📍 Location:</strong> {selectedDisaster.location.name}</Box>
                        <Box><strong>🕐 Time:</strong> {new Date(selectedDisaster.timestamp).toLocaleString()}</Box>
                        {selectedDisaster.magnitude && (
                          <Box><strong>📊 Magnitude:</strong> {selectedDisaster.magnitude}</Box>
                        )}
                        {selectedDisaster.affectedPopulation && (
                          <Box><strong>👥 Affected:</strong> ~{selectedDisaster.affectedPopulation.toLocaleString()} people</Box>
                        )}
                        <Box><strong>📡 Source:</strong> {selectedDisaster.source}</Box>
                      </Box>
                      
                      {userLocation && (() => {
                        const distance = calculateDistance(
                          userLocation.lat,
                          userLocation.lng,
                          selectedDisaster.location.lat,
                          selectedDisaster.location.lng
                        );
                        return distance > 0 ? (
                          <Box sx={{
                            mt: 1,
                            p: 1,
                            bgcolor: '#f5f5f5',
                            borderRadius: 1,
                            mb: 1
                          }}>
                            <Typography variant="body2" sx={{ color: '#1976d2', fontWeight: 'bold' }}>
                              📍 {formatDistance(distance)} from your location
                            </Typography>
                          </Box>
                        ) : null;
                      })()}
                      
                      <Button
                        variant="contained"
                        fullWidth
                        startIcon={<NavigationIcon />}
                        onClick={() => {
                          const url = `https://www.google.com/maps/dir/?api=1&destination=${selectedDisaster.location.lat},${selectedDisaster.location.lng}`;
                          window.open(url, '_blank');
                        }}
                        sx={{
                          mt: 1,
                          bgcolor: ALERT_COLORS[selectedDisaster.alertLevel],
                          color: 'white',
                          '&:hover': {
                            bgcolor: ALERT_COLORS[selectedDisaster.alertLevel],
                            opacity: 0.9
                          }
                        }}
                      >
                        Get Directions
                      </Button>
                    </Box>
                  </InfoWindow>
                )}
              </GoogleMap>
          )}
        </Box>
      </Box>

      {/* Right Sidebar - Clean, No Tabs */}
      <Drawer
        variant={isMobile ? 'temporary' : 'persistent'}
        anchor="right"
        open={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
        sx={{
          width: sidebarWidth,
          flexShrink: 0,
          '& .MuiDrawer-paper': {
            width: sidebarWidth,
            boxSizing: 'border-box',
            borderLeft: '1px solid',
            borderColor: 'divider',
            top: 0,
            height: '100vh',
          },
        }}
      >
        <Box sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
          {/* Clean Header */}
          <AppBar position="static" color="default" elevation={0} sx={{ borderBottom: '1px solid', borderColor: 'divider' }}>
            <Box sx={{ px: 2, py: 1.5, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <Typography variant="h6" fontWeight="bold">
                Control Panel
              </Typography>
              {isMobile && (
                <IconButton size="small" onClick={() => setSidebarOpen(false)}>
                  <CloseIcon />
                </IconButton>
              )}
            </Box>
          </AppBar>

          {/* Single Scrollable Content - No Tabs */}
          <Box sx={{ flex: 1, overflow: 'auto', p: 2 }}>
            {/* Location Section */}
            <Box sx={{ mb: 2 }}>
              <Box 
                onClick={() => toggleSection('location')} 
                sx={{ 
                  display: 'flex', 
                  justifyContent: 'space-between', 
                  alignItems: 'center', 
                  cursor: 'pointer',
                  mb: 1,
                  p: 1,
                  borderRadius: 1,
                  '&:hover': { bgcolor: 'action.hover' }
                }}
              >
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                  <LocationOnIcon color="primary" />
                  <Typography variant="subtitle1" fontWeight="bold">
                    Your Location
                  </Typography>
                </Box>
                {expandedSections.location ? <ExpandLessIcon /> : <ExpandMoreIcon />}
              </Box>
              
              <Collapse in={expandedSections.location}>
                <Card variant="outlined">
                  <CardContent sx={{ p: 2, '&:last-child': { pb: 2 } }}>
                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 2 }}>
                      <Avatar sx={{ bgcolor: '#4285F4' }}>
                        <MyLocationIcon />
                      </Avatar>
                      <Box sx={{ flex: 1 }}>
                        <Typography variant="subtitle1" fontWeight="bold">
                          Your Location
                        </Typography>
                        {userLocation && (
                          <Typography variant="body2" color="text.secondary">
                            {userLocation.city}, {userLocation.country}
                          </Typography>
                        )}
                      </Box>
                    </Box>

                    {userLocation ? (
                      <>
                        <Typography variant="body2" color="text.secondary" gutterBottom>
                          {userLocation.address}
                        </Typography>
                        <Box sx={{ display: 'flex', gap: 2, mt: 2 }}>
                          <Chip 
                            label={`±${Math.round(userLocation.accuracy)}m`}
                            size="small"
                            color="info"
                          />
                          {userLocation.heading !== undefined && (
                            <Chip 
                              label={`Heading: ${Math.round(userLocation.heading)}°`}
                              size="small"
                              color="info"
                            />
                          )}
                        </Box>

                        <Button
                          fullWidth
                          variant="outlined"
                          startIcon={<MyLocationIcon />}
                          onClick={getUserLocation}
                          sx={{ mt: 2 }}
                        >
                          Update Location
                        </Button>
                      </>
                    ) : (
                      <Button
                        fullWidth
                        variant="contained"
                        startIcon={loading ? <CircularProgress size={16} /> : <MyLocationIcon />}
                        onClick={getUserLocation}
                        disabled={loading}
                      >
                        Get My Location
                      </Button>
                    )}
                  </CardContent>
                </Card>
              </Collapse>
            </Box>

            {/* Map Controls Section */}
            <Box sx={{ mb: 2 }}>
              <Typography variant="subtitle2" fontWeight="bold" gutterBottom sx={{ px: 1, mb: 1 }}>
                Map Controls
              </Typography>
              <Card variant="outlined">
                <CardContent sx={{ p: 2 }}>
                  <FormControl fullWidth size="small" sx={{ mb: 1.5 }}>
                    <InputLabel>Map Type</InputLabel>
                    <Select
                      value={mapType}
                      label="Map Type"
                      onChange={(e) => setMapType(e.target.value as any)}
                    >
                      <MenuItem value="roadmap">🗺️ Road Map</MenuItem>
                      <MenuItem value="satellite">🛰️ Satellite</MenuItem>
                      <MenuItem value="hybrid">🗺️ Hybrid</MenuItem>
                      <MenuItem value="terrain">⛰️ Terrain</MenuItem>
                    </Select>
                  </FormControl>

                  <Box sx={{ display: 'flex', gap: 1 }}>
                    <Button
                      fullWidth
                      variant="outlined"
                      size="small"
                      startIcon={<ZoomInIcon />}
                      onClick={() => setMapZoom(prev => Math.min(prev + 1, 20))}
                    >
                      Zoom In
                    </Button>
                    <Button
                      fullWidth
                      variant="outlined"
                      size="small"
                      startIcon={<ZoomOutIcon />}
                      onClick={() => setMapZoom(prev => Math.max(prev - 1, 1))}
                    >
                      Zoom Out
                    </Button>
                  </Box>
                </CardContent>
              </Card>
            </Box>

            {/* Disasters Section */}
            <Box sx={{ mb: 2 }}>
              <Box 
                onClick={() => toggleSection('disasters')} 
                sx={{ 
                  display: 'flex', 
                  justifyContent: 'space-between', 
                  alignItems: 'center', 
                  cursor: 'pointer',
                  mb: 1,
                  p: 1,
                  borderRadius: 1,
                  '&:hover': { bgcolor: 'action.hover' }
                }}
              >
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                  <WarningIcon color="error" />
                  <Typography variant="subtitle1" fontWeight="bold">
                    Active Disasters ({filteredDisasters.length})
                  </Typography>
                </Box>
                {expandedSections.disasters ? <ExpandLessIcon /> : <ExpandMoreIcon />}
              </Box>
              
              <Collapse in={expandedSections.disasters}>
                {/* Search Bar */}
                <TextField
                  fullWidth
                  size="small"
                  placeholder="Search disasters..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  InputProps={{
                    startAdornment: (
                      <InputAdornment position="start">
                        <SearchIcon />
                      </InputAdornment>
                    ),
                  }}
                  sx={{ mb: 2 }}
                />

                {/* Filters Collapsible */}
                <Box sx={{ mb: 2 }}>
                  <Box 
                    onClick={() => toggleSection('filters')} 
                    sx={{ 
                      display: 'flex', 
                      justifyContent: 'space-between', 
                      alignItems: 'center', 
                      cursor: 'pointer',
                      mb: 1,
                      p: 0.5,
                      borderRadius: 1,
                      '&:hover': { bgcolor: 'action.hover' }
                    }}
                  >
                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                      <FilterIcon fontSize="small" />
                      <Typography variant="caption" fontWeight="600">
                        Advanced Filters
                      </Typography>
                    </Box>
                    {expandedSections.filters ? <ExpandLessIcon fontSize="small" /> : <ExpandMoreIcon fontSize="small" />}
                  </Box>
                  
                  <Collapse in={expandedSections.filters}>
                    <Card variant="outlined">
                      <CardContent sx={{ p: 2 }}>
                        <FormControl fullWidth size="small" sx={{ mb: 1.5 }}>
                          <InputLabel>Severity</InputLabel>
                          <Select
                            value={selectedSeverity}
                            label="Severity"
                            onChange={(e) => setSelectedSeverity(e.target.value)}
                          >
                            <MenuItem value="all">All Severities</MenuItem>
                            <MenuItem value="critical">🔴 Critical</MenuItem>
                            <MenuItem value="high">🟠 High</MenuItem>
                            <MenuItem value="moderate">🟡 Moderate</MenuItem>
                            <MenuItem value="low">🟢 Low</MenuItem>
                          </Select>
                        </FormControl>

                        <FormControl fullWidth size="small">
                          <InputLabel>Disaster Type</InputLabel>
                          <Select
                            value={selectedDisasterType}
                            label="Disaster Type"
                            onChange={(e) => setSelectedDisasterType(e.target.value)}
                          >
                            <MenuItem value="all">All Types</MenuItem>
                            <MenuItem value="earthquake">🌎 Earthquake</MenuItem>
                            <MenuItem value="wildfire">🔥 Wildfire</MenuItem>
                            <MenuItem value="flood">🌊 Flood</MenuItem>
                            <MenuItem value="hurricane">🌀 Hurricane</MenuItem>
                            <MenuItem value="tornado">🌪️ Tornado</MenuItem>
                            <MenuItem value="volcanic">🌋 Volcanic</MenuItem>
                            <MenuItem value="landslide">⛰️ Landslide</MenuItem>
                            <MenuItem value="tsunami">🌊 Tsunami</MenuItem>
                          </Select>
                        </FormControl>
                      </CardContent>
                    </Card>
                  </Collapse>
                </Box>

                {/* Statistics */}
                <Card variant="outlined" sx={{ mb: 2 }}>
                  <CardContent sx={{ p: 1.5 }}>
                    <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.75 }}>
                      <Chip
                        label={`Total: ${filteredDisasters.length}`}
                        color="primary"
                        size="small"
                      />
                      <Chip
                        label={`${filteredDisasters.filter(d => d.alertLevel === 'red').length}`}
                        sx={{ bgcolor: ALERT_COLORS.red, color: 'white' }}
                        size="small"
                      />
                      <Chip
                        label={`${filteredDisasters.filter(d => d.alertLevel === 'orange').length}`}
                        sx={{ bgcolor: ALERT_COLORS.orange, color: 'white' }}
                        size="small"
                      />
                      <Chip
                        label={`${filteredDisasters.filter(d => d.alertLevel === 'yellow').length}`}
                        sx={{ bgcolor: ALERT_COLORS.yellow, color: 'black' }}
                        size="small"
                      />
                    </Box>
                  </CardContent>
                </Card>

                {/* Disasters List */}
                <List sx={{ maxHeight: 400, overflow: 'auto' }}>
                  {filteredDisasters.map((disaster, index) => (
                    <React.Fragment key={disaster.id}>
                      <ListItem
                        button
                        onClick={() => {
                          setSelectedDisaster(disaster);
                          setMapCenter(disaster.location);
                          setMapZoom(12);
                        }}
                        sx={{
                          bgcolor: selectedDisaster?.id === disaster.id ? 'action.selected' : 'transparent',
                          borderRadius: 1,
                          mb: 0.5
                        }}
                      >
                        <ListItemAvatar>
                          <Avatar
                            sx={{
                              bgcolor: ALERT_COLORS[disaster.alertLevel],
                              width: 32,
                              height: 32
                            }}
                          >
                            <WarningIcon fontSize="small" />
                          </Avatar>
                        </ListItemAvatar>
                        <ListItemText
                          primary={
                            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, flexWrap: 'wrap' }}>
                              <Typography variant="body2" fontWeight="bold">
                                {disaster.type.toUpperCase()}
                              </Typography>
                              <Chip
                                label={disaster.severity}
                                size="small"
                                sx={{
                                  bgcolor: ALERT_COLORS[disaster.alertLevel],
                                  color: 'white',
                                  fontSize: '0.65rem',
                                  height: 18
                                }}
                              />
                              {userLocation && (
                                <Chip
                                  label={`📍 ${formatDistance(calculateDistance(
                                    userLocation.lat,
                                    userLocation.lng,
                                    disaster.location.lat,
                                    disaster.location.lng
                                  ))}`}
                                  size="small"
                                  color="info"
                                  sx={{ fontSize: '0.65rem', height: 18 }}
                                />
                              )}
                            </Box>
                          }
                          secondary={
                            <>
                              <Typography variant="caption" display="block">
                                {disaster.description}
                              </Typography>
                              <Typography variant="caption" color="text.secondary" display="block">
                                {disaster.location.name} • {new Date(disaster.timestamp).toLocaleString()}
                              </Typography>
                            </>
                          }
                        />
                      </ListItem>
                      {index < filteredDisasters.length - 1 && <Divider />}
                    </React.Fragment>
                  ))}
                  {filteredDisasters.length === 0 && (
                    <Typography variant="body2" color="text.secondary" align="center" sx={{ py: 4 }}>
                      No disasters found matching your filters
                    </Typography>
                  )}
                </List>
              </Collapse>
            </Box>

            {/* Settings Section */}
            <Box sx={{ mb: 2 }}>
              <Box 
                onClick={() => toggleSection('settings')} 
                sx={{ 
                  display: 'flex', 
                  justifyContent: 'space-between', 
                  alignItems: 'center', 
                  cursor: 'pointer',
                  mb: 1,
                  p: 1,
                  borderRadius: 1,
                  '&:hover': { bgcolor: 'action.hover' }
                }}
              >
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                  <SettingsIcon color="action" />
                  <Typography variant="subtitle1" fontWeight="bold">
                    Settings
                  </Typography>
                </Box>
                {expandedSections.settings ? <ExpandLessIcon /> : <ExpandMoreIcon />}
              </Box>
              
              <Collapse in={expandedSections.settings}>
                <Card variant="outlined">
                  <CardContent sx={{ p: 2 }}>
                    <FormControlLabel
                      control={
                        <Switch
                          checked={autoRefresh}
                          onChange={(e) => setAutoRefresh(e.target.checked)}
                        />
                      }
                      label="Auto Refresh"
                      sx={{ mb: 1.5, display: 'block' }}
                    />
                    
                    {autoRefresh && (
                      <Box sx={{ mb: 2 }}>
                        <Typography variant="caption" color="text.secondary" gutterBottom display="block">
                          Refresh Interval: {refreshInterval}s
                        </Typography>
                        <Slider
                          value={refreshInterval}
                          onChange={(_, value) => setRefreshInterval(value as number)}
                          min={10}
                          max={300}
                          step={10}
                          size="small"
                          marks={[
                            { value: 30, label: '30s' },
                            { value: 60, label: '1m' },
                            { value: 300, label: '5m' }
                          ]}
                        />
                      </Box>
                    )}

                    <Button
                      fullWidth
                      size="small"
                      variant="outlined"
                      startIcon={<RefreshIcon />}
                      onClick={() => {
                        fetchLiveDisasters();
                        if (userLocation) {
                          getUserLocation();
                        }
                      }}
                    >
                      Refresh Data Now
                    </Button>
                  </CardContent>
                </Card>
              </Collapse>
            </Box>
          </Box>
        </Box>
      </Drawer>

      {/* Error Alert */}
      {error && (
        <Alert 
          severity="error" 
          onClose={() => setError(null)}
          sx={{ 
            position: 'fixed', 
            bottom: 16, 
            left: 16, 
            zIndex: 10000,
            maxWidth: 400
          }}
        >
          {error}
        </Alert>
      )}
    </Box>
  );
};

export default ModernPredictionMap;
