// Google Maps API Configuration with Fallback

export const GOOGLE_MAPS_CONFIG = {
  // Primary API Key
  primaryKey: 'AIzaSyCXMuWvccDLIA4PFfjcxgvloZcQrPDDfL4',
  
  // Fallback API Keys (in order of priority)
  fallbackKeys: [
    'AIzaSyCXMuWvccDLIA4PFfjcxgvloZcQrPDDfL4',
  ],
  
  // Libraries to load
  libraries: ['places', 'geometry', 'drawing', 'visualization'] as any[],
  
  // Default map options
  defaultCenter: { lat: 40.7128, lng: -74.0060 },
  defaultZoom: 12,
  
  // Map style options
  mapOptions: {
    zoomControl: true,
    mapTypeControl: true,
    scaleControl: true,
    streetViewControl: false,
    rotateControl: false,
    fullscreenControl: true,
  },
};

// API Key Manager with automatic fallback
class MapAPIKeyManager {
  private currentKeyIndex = 0;
  private allKeys: string[];

  constructor() {
    this.allKeys = [
      GOOGLE_MAPS_CONFIG.primaryKey,
      ...GOOGLE_MAPS_CONFIG.fallbackKeys,
    ];
  }

  getCurrentKey(): string {
    return this.allKeys[this.currentKeyIndex];
  }

  switchToNextKey(): string | null {
    this.currentKeyIndex++;
    if (this.currentKeyIndex >= this.allKeys.length) {
      console.error('❌ All Google Maps API keys have failed');
      return null;
    }
    console.warn(`🔄 Switching to fallback API key #${this.currentKeyIndex}`);
    return this.allKeys[this.currentKeyIndex];
  }

  reset(): void {
    this.currentKeyIndex = 0;
  }

  getAllKeys(): string[] {
    return this.allKeys;
  }
}

export const mapKeyManager = new MapAPIKeyManager();

// Get current active API key
export const getGoogleMapsApiKey = (): string => {
  return mapKeyManager.getCurrentKey();
};

// Handle API key errors and switch to fallback
export const handleMapApiError = (): string | null => {
  return mapKeyManager.switchToNextKey();
};

// Risk zone styling
export const RISK_ZONE_STYLES = {
  critical: {
    fillColor: '#d32f2f',
    fillOpacity: 0.35,
    strokeColor: '#d32f2f',
    strokeWeight: 2,
    strokeOpacity: 0.8,
  },
  high: {
    fillColor: '#f57c00',
    fillOpacity: 0.3,
    strokeColor: '#f57c00',
    strokeWeight: 2,
    strokeOpacity: 0.7,
  },
  medium: {
    fillColor: '#fbc02d',
    fillOpacity: 0.25,
    strokeColor: '#fbc02d',
    strokeWeight: 1.5,
    strokeOpacity: 0.6,
  },
  low: {
    fillColor: '#388e3c',
    fillOpacity: 0.2,
    strokeColor: '#388e3c',
    strokeWeight: 1,
    strokeOpacity: 0.5,
  },
};

// Marker icons configuration
export const MARKER_ICONS = {
  currentLocation: {
    path: 'M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7zm0 9.5c-1.38 0-2.5-1.12-2.5-2.5s1.12-2.5 2.5-2.5 2.5 1.12 2.5 2.5-1.12 2.5-2.5 2.5z',
    fillColor: '#4285F4',
    fillOpacity: 1,
    strokeColor: '#ffffff',
    strokeWeight: 2,
    scale: 1.5,
  },
  shelter: {
    fillColor: '#388e3c',
    fillOpacity: 1,
    strokeColor: '#ffffff',
    strokeWeight: 2,
    scale: 1.2,
  },
  hospital: {
    fillColor: '#d32f2f',
    fillOpacity: 1,
    strokeColor: '#ffffff',
    strokeWeight: 2,
    scale: 1.2,
  },
  warning: {
    fillColor: '#f57c00',
    fillOpacity: 1,
    strokeColor: '#ffffff',
    strokeWeight: 2,
    scale: 1.3,
  },
};

export default GOOGLE_MAPS_CONFIG;
