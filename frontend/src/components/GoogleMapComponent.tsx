import React, { useState, useCallback, useRef } from 'react';
import { GoogleMap, Marker, Circle, InfoWindow, HeatmapLayer } from '@react-google-maps/api';
import { Box, Typography, Chip, Button, Paper, CircularProgress } from '@mui/material';
import { Navigation, Phone, Warning } from '@mui/icons-material';
import { GOOGLE_MAPS_CONFIG, handleMapApiError, RISK_ZONE_STYLES, MARKER_ICONS } from '../config/maps.config';
import { useGoogleMaps } from '../contexts/GoogleMapsContext';

interface MapMarker {
  position: { lat: number; lng: number };
  title: string;
  type: 'currentLocation' | 'shelter' | 'hospital' | 'warning' | 'service';
  data?: any;
  riskLevel?: string;
}

interface RiskZone {
  center: { lat: number; lng: number };
  radius: number;
  riskLevel: 'critical' | 'high' | 'medium' | 'low';
  type: string;
}

interface GoogleMapComponentProps {
  center: { lat: number; lng: number };
  zoom?: number;
  markers?: MapMarker[];
  riskZones?: RiskZone[];
  showHeatmap?: boolean;
  heatmapData?: google.maps.LatLng[];
  onMapClick?: (lat: number, lng: number) => void;
  onMarkerClick?: (marker: MapMarker) => void;
  height?: string;
}

const GoogleMapComponent: React.FC<GoogleMapComponentProps> = ({
  center,
  zoom = 12,
  markers = [],
  riskZones = [],
  showHeatmap = false,
  heatmapData = [],
  onMapClick,
  onMarkerClick,
  height = '600px',
}) => {
  const { isLoaded: mapsReady, loadError: mapsLoadError } = useGoogleMaps();
  const [selectedMarker, setSelectedMarker] = useState<MapMarker | null>(null);
  const mapRef = useRef<google.maps.Map | null>(null);

  const containerStyle = {
    width: '100%',
    height: height,
    borderRadius: '8px',
  };

  const mapOptions: google.maps.MapOptions = {
    ...GOOGLE_MAPS_CONFIG.mapOptions,
    styles: [
      {
        featureType: 'poi',
        elementType: 'labels',
        stylers: [{ visibility: 'off' }],
      },
    ],
  };

  const onLoad = useCallback((map: google.maps.Map) => {
    mapRef.current = map;
  }, []);

  const onUnmount = useCallback(() => {
    mapRef.current = null;
  }, []);

  const handleMapClick = useCallback((e: google.maps.MapMouseEvent) => {
    if (e.latLng && onMapClick) {
      onMapClick(e.latLng.lat(), e.latLng.lng());
    }
  }, [onMapClick]);

  const handleMarkerClick = useCallback((marker: MapMarker) => {
    setSelectedMarker(marker);
    if (onMarkerClick) {
      onMarkerClick(marker);
    }
  }, [onMarkerClick]);

  // Show error if maps failed to load
  const mapLoadError = mapsLoadError !== null;

  const getMarkerIcon = (type: string) => {
    switch (type) {
      case 'currentLocation':
        return 'https://maps.google.com/mapfiles/ms/icons/blue-dot.png';
      case 'shelter':
        return 'https://maps.google.com/mapfiles/ms/icons/green-dot.png';
      case 'hospital':
        return 'https://maps.google.com/mapfiles/ms/icons/red-dot.png';
      case 'warning':
        return 'https://maps.google.com/mapfiles/ms/icons/orange-dot.png';
      default:
        return 'https://maps.google.com/mapfiles/ms/icons/blue-dot.png';
    }
  };

  const getRiskColor = (riskLevel: string) => {
    switch (riskLevel) {
      case 'critical':
        return '#d32f2f';
      case 'high':
        return '#f57c00';
      case 'medium':
        return '#fbc02d';
      case 'low':
        return '#388e3c';
      default:
        return '#9e9e9e';
    }
  };

  if (mapLoadError) {
    return (
      <Box
        sx={{
          width: '100%',
          height: height,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          bgcolor: '#f5f5f5',
          borderRadius: '8px',
          flexDirection: 'column',
          p: 3,
        }}
      >
        <Warning color="error" sx={{ fontSize: 60, mb: 2 }} />
        <Typography variant="h6" color="error" gutterBottom>
          Map Loading Failed
        </Typography>
        <Typography variant="body2" color="text.secondary" textAlign="center">
          Unable to load Google Maps. Please check your internet connection or API key configuration.
        </Typography>
        <Button
          variant="contained"
          onClick={() => window.location.reload()}
          sx={{ mt: 2 }}
        >
          Retry
        </Button>
      </Box>
    );
  }

  // Show loading state while maps are loading
  if (!mapsReady && !mapLoadError) {
    return (
      <Box
        sx={{
          width: '100%',
          height: height,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          bgcolor: '#f5f5f5',
          borderRadius: '8px',
        }}
      >
        <CircularProgress />
      </Box>
    );
  }

  // Show error state
  if (mapLoadError) {
    return (
      <Box
        sx={{
          width: '100%',
          height: height,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          bgcolor: '#f5f5f5',
          borderRadius: '8px',
          flexDirection: 'column',
          p: 3,
        }}
      >
        <Warning color="error" sx={{ fontSize: 60, mb: 2 }} />
        <Typography variant="h6" color="error" gutterBottom>
          Map Loading Failed
        </Typography>
        <Typography variant="body2" color="text.secondary" textAlign="center">
          Unable to load Google Maps. Please check your internet connection or API key configuration.
        </Typography>
        <Button
          variant="contained"
          onClick={() => window.location.reload()}
          sx={{ mt: 2 }}
        >
          Retry
        </Button>
      </Box>
    );
  }

  return (
    <GoogleMap
        mapContainerStyle={containerStyle}
        center={center}
        zoom={zoom}
        options={mapOptions}
        onLoad={onLoad}
        onUnmount={onUnmount}
        onClick={handleMapClick}
      >
        {/* Risk Zones (Circles) */}
        {riskZones.map((zone, index) => (
          <Circle
            key={`zone-${index}`}
            center={zone.center}
            radius={zone.radius}
            options={{
              ...RISK_ZONE_STYLES[zone.riskLevel],
              clickable: true,
            }}
          />
        ))}

        {/* Heatmap Layer */}
        {showHeatmap && heatmapData.length > 0 && (
          <HeatmapLayer
            data={heatmapData}
            options={{
              radius: 50,
              opacity: 0.6,
              gradient: [
                'rgba(0, 255, 255, 0)',
                'rgba(0, 255, 255, 1)',
                'rgba(0, 191, 255, 1)',
                'rgba(0, 127, 255, 1)',
                'rgba(0, 63, 255, 1)',
                'rgba(0, 0, 255, 1)',
                'rgba(0, 0, 223, 1)',
                'rgba(0, 0, 191, 1)',
                'rgba(0, 0, 159, 1)',
                'rgba(0, 0, 127, 1)',
                'rgba(63, 0, 91, 1)',
                'rgba(127, 0, 63, 1)',
                'rgba(191, 0, 31, 1)',
                'rgba(255, 0, 0, 1)',
              ],
            }}
          />
        )}

        {/* Current Location Marker - Always Visible */}
        {center && (
          <Marker
            position={center}
            icon={{
              url: 'https://maps.google.com/mapfiles/ms/icons/blue-dot.png',
              scaledSize: { width: 40, height: 40 } as any,
              anchor: { x: 20, y: 40 } as any,
            }}
            title="Your Current Location"
            label={{
              text: "📍 YOU",
              color: '#1976d2',
              fontWeight: 'bold',
              fontSize: '14px',
            }}
            zIndex={1000}
          />
        )}

        {/* Markers */}
        {markers.map((marker, index) => (
          <Marker
            key={`marker-${index}`}
            position={marker.position}
            title={marker.title}
            icon={getMarkerIcon(marker.type)}
            onClick={() => handleMarkerClick(marker)}
          />
        ))}

        {/* Info Window */}
        {selectedMarker && (
          <InfoWindow
            position={selectedMarker.position}
            onCloseClick={() => setSelectedMarker(null)}
          >
            <Paper sx={{ p: 2, maxWidth: 300 }}>
              <Typography variant="h6" gutterBottom>
                {selectedMarker.title}
              </Typography>
              
              {selectedMarker.riskLevel && (
                <Chip
                  label={selectedMarker.riskLevel.toUpperCase()}
                  size="small"
                  sx={{
                    bgcolor: getRiskColor(selectedMarker.riskLevel),
                    color: 'white',
                    mb: 1,
                  }}
                />
              )}

              {selectedMarker.data && (
                <Box sx={{ mt: 1 }}>
                  {selectedMarker.data.address && (
                    <Typography variant="body2" color="text.secondary" gutterBottom>
                      📍 {selectedMarker.data.address}
                    </Typography>
                  )}
                  
                  {selectedMarker.data.distance && (
                    <Typography variant="body2" color="text.secondary">
                      📏 {selectedMarker.data.distance} km away
                    </Typography>
                  )}

                  {selectedMarker.data.phone && (
                    <Button
                      variant="contained"
                      size="small"
                      fullWidth
                      startIcon={<Phone />}
                      onClick={() => window.open(`tel:${selectedMarker.data.phone}`)}
                      sx={{ mt: 1 }}
                    >
                      Call
                    </Button>
                  )}

                  {selectedMarker.type === 'shelter' && selectedMarker.data.capacity && (
                    <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                      Capacity: {selectedMarker.data.available}/{selectedMarker.data.capacity}
                    </Typography>
                  )}
                </Box>
              )}

              <Button
                variant="outlined"
                size="small"
                fullWidth
                startIcon={<Navigation />}
                onClick={() => {
                  const url = `https://www.google.com/maps/dir/?api=1&destination=${selectedMarker.position.lat},${selectedMarker.position.lng}`;
                  window.open(url, '_blank');
                }}
                sx={{ mt: 1 }}
              >
                Get Directions
              </Button>
            </Paper>
          </InfoWindow>
        )}
      </GoogleMap>
  );
};

export default GoogleMapComponent;
