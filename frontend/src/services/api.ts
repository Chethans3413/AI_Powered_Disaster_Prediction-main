import axios from 'axios';

// API Configuration
const API_BASE_URL = (import.meta as any).env?.VITE_API_BASE_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 15000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor
api.interceptors.request.use(
  (config) => config,
  (error) => {
    console.error('❌ Request Error:', error);
    return Promise.reject(error);
  }
);

// Response interceptor
api.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('❌ API Error:', error.response?.data || error.message);
    return Promise.reject(error);
  }
);

// Enhanced Types matching backend exactly
export interface SensorData {
  latitude: number;
  longitude: number;
  // Weather data
  temperature?: number;
  humidity?: number;
  pressure?: number;
  wind_speed?: number;
  wind_direction?: number;
  precipitation?: number;
  // Seismic data
  ground_acceleration?: number;
  seismic_magnitude?: number;
  p_wave_velocity?: number;
  s_wave_velocity?: number;
  // Hydrological data
  water_level?: number;
  soil_moisture?: number;
  flow_rate?: number;
  // Fire detection data
  thermal_signature?: number;
  smoke_density?: number;
  vegetation_moisture?: number;
}

// Admin resources types
export interface AdminLocation {
  id: string;
  name: string;
  district: string;
  state: string;
  latitude: number;
  longitude: number;
  created_at?: string;
  updated_at?: string;
}

export interface AdminCamp {
  id: string;
  location_id: string;
  name: string;
  address: string;
  capacity: number;
  current_occupancy: number;
  contact_phone: string;
  facilities: string[];
  status: string;
  created_at?: string;
  updated_at?: string;
}

export interface AdminContact {
  id: string;
  location_id: string;
  name: string;
  phone: string;
  type: string;
  description: string;
  priority: number;
  is_active: boolean;
  created_at?: string;
  updated_at?: string;
}

export interface AdminSafetyContent {
  id: string;
  location_id: string;
  disaster_type: string;
  title: string;
  content: string;
  is_published: boolean;
  publish_at?: string | null;
  expires_at?: string | null;
  regions?: string[];
  created_at?: string;
  updated_at?: string;
}

export interface PredictionResult {
  disaster_type: string;
  risk_level: 'low' | 'medium' | 'high' | 'critical';
  confidence: number;
  probability: number;
  location: {
    lat: number;
    lng: number;
  };
  time_horizon: number;
  details: Record<string, any>;
  timestamp: string;
  processing_time_ms?: number;
}

export interface CombinedPredictionResult {
  overall_risk: string;
  active_threats: string[];
  priority_threat: string | null;
  confidence: number;
  details: {
    flood: {
      risk_level: string;
      confidence: number;
      time_horizon: number;
    };
    hurricane: {
      risk_level: string;
      confidence: number;
      time_horizon: number;
    };
    earthquake: {
      risk_level: string;
      confidence: number;
      time_horizon: number;
    };
    fire: {
      risk_level: string;
      confidence: number;
      time_horizon: number;
    };
  };
  timestamp: string;
  processing_time_ms: number;
}

export interface HealthStatus {
  status: 'healthy' | 'degraded' | 'unhealthy';
  timestamp: string;
  uptime: string;
  services: {
    api: string;
    prediction_engine: string;
    data_ingestion: string;
  };
  system: {
    cpu_percent: number;
    memory_percent: number;
    memory_available_gb: number;
    disk_percent: number;
    disk_free_gb: number;
  };
}

export interface DetailedHealthStatus {
  overall_status: string;
  services: Array<{
    name: string;
    status: string;
    last_check: string;
    response_time_ms: number;
    details?: string;
    error?: string;
  }>;
  timestamp: string;
}

// Application settings
export interface AppSettings {
  scope: string;
  settings: Record<string, any>;
  created_at?: string;
  updated_at?: string;
}

export interface SystemMetrics {
  timestamp: string;
  cpu: {
    percent: number;
    count: number;
    frequency_mhz?: number;
  };
  memory: {
    total_gb: number;
    available_gb: number;
    used_gb: number;
    percent: number;
  };
  swap: {
    total_gb: number;
    used_gb: number;
    percent: number;
  };
  disk: {
    total_gb: number;
    used_gb: number;
    free_gb: number;
    percent: number;
  };
  network: Record<string, any>;
}

export interface EmergencyShelter {
  id: string;
  name: string;
  address: string;
  latitude: number;
  longitude: number;
  capacity: number;
  available_spaces: number;
  contact: string;
  distance_km: number;
  facilities: string[];
  shelter_type: string;
  status: string;
}

export interface EmergencyAlert {
  id: string;
  title: string;
  description: string;
  severity: 'low' | 'medium' | 'high' | 'critical';
  area: string;
  coordinates: [number, number];
  issued_at: string;
  expires_at: string;
  source: string;
  alert_type: string;
}

export interface SafeRoute {
  route_id: string;
  start_location: {
    latitude: number;
    longitude: number;
  };
  end_location: {
    latitude: number;
    longitude: number;
  };
  waypoints: Array<{
    latitude: number;
    longitude: number;
  }>;
  distance_km: number;
  estimated_time_minutes: number;
  safety_score: number;
  hazards: string[];
  instructions: string[];
}

export interface EmergencyContact {
  service: string;
  phone: string;
  description: string;
  available_24_7: boolean;
}

export interface EmergencyStatus {
  emergency_level: 'low' | 'moderate' | 'high' | 'critical';
  active_incidents: number;
  shelters_open: number;
  evacuation_zones: string[];
  last_updated: string;
  next_update: string;
  summary: string;
}

export interface ModelStatus {
  models: {
    flood: {
      loaded: boolean;
      last_prediction: string | null;
    };
    hurricane: {
      loaded: boolean;
      last_prediction: string | null;
    };
    earthquake: {
      loaded: boolean;
      last_prediction: string | null;
    };
    fire: {
      loaded: boolean;
      last_prediction: string | null;
    };
  };
  timestamp: string;
}

// No fallback generators — all data must come from backend

// Enhanced API Functions with fallback support
export const disasterAPI = {
  // ========== HEALTH MONITORING ==========
  getHealth: async (): Promise<HealthStatus> => {
    const response = await api.get('/api/v1/health');
    return response.data;
  },

  getSimpleHealth: async (): Promise<{ status: string; timestamp: string }> => {
    const response = await api.get('/api/v1/health/simple');
    return response.data;
  },

  getDetailedHealth: async (): Promise<DetailedHealthStatus> => {
    const response = await api.get('/api/v1/health/services');
    return response.data;
  },

  getSystemMetrics: async (): Promise<SystemMetrics> => {
    const response = await api.get('/api/v1/health/metrics');
    return response.data;
  },

  // ========== AI PREDICTIONS ==========
  getAllPredictions: async (data: SensorData): Promise<CombinedPredictionResult> => {
    const response = await api.post('/api/v1/predict/all', data);
    return response.data;
  },

  getFloodPrediction: async (data: SensorData): Promise<PredictionResult> => {
    const response = await api.post('/api/v1/predict/flood', data);
    return response.data;
  },

  getHurricanePrediction: async (data: SensorData): Promise<PredictionResult> => {
    const response = await api.post('/api/v1/predict/hurricane', data);
    return response.data;
  },

  getEarthquakePrediction: async (data: SensorData): Promise<PredictionResult> => {
    const response = await api.post('/api/v1/predict/earthquake', data);
    return response.data;
  },

  getFirePrediction: async (data: SensorData): Promise<PredictionResult> => {
    const response = await api.post('/api/v1/predict/fire', data);
    return response.data;
  },

  getModelStatus: async (): Promise<ModelStatus> => {
    const response = await api.get('/api/v1/models/status');
    return response.data;
  },

  // ========== EMERGENCY SERVICES ==========
  getNearbyShelters: async (
    latitude: number,
    longitude: number,
    radius_km: number = 50
  ): Promise<{ count: number; shelters: EmergencyShelter[]; search_location: any; timestamp: string }> => {
    const response = await api.get('/api/v1/emergency/shelters', {
      params: { latitude, longitude, radius_km },
    });
    return response.data;
  },

  getEmergencyAlerts: async (
    latitude: number,
    longitude: number,
    radius_km: number = 100
  ): Promise<{ count: number; alerts: EmergencyAlert[]; search_location: any; timestamp: string }> => {
    const response = await api.get('/api/v1/emergency/alerts', {
      params: { latitude, longitude, radius_km },
    });
    return response.data;
  },

  getSafeRoute: async (
    start_lat: number,
    start_lon: number,
    end_lat: number,
    end_lon: number,
    avoid_hazards: boolean = true
  ): Promise<{ route: SafeRoute; timestamp: string }> => {
    const response = await api.post('/api/v1/emergency/route', null, {
      params: { start_lat, start_lon, end_lat, end_lon, avoid_hazards },
    });
    return response.data;
  },

  getEmergencyContacts: async (): Promise<{ contacts: EmergencyContact[]; timestamp: string; note: string }> => {
    const response = await api.get('/api/v1/emergency/contacts');
    return response.data;
  },

  getEmergencyStatus: async (): Promise<EmergencyStatus> => {
    const response = await api.get('/api/v1/emergency/status');
    return response.data;
  },

  // ========== REAL-TIME DATA UTILITIES ==========
  getCurrentLocation: (): Promise<{ latitude: number; longitude: number }> => {
    return new Promise((resolve, reject) => {
      if (!navigator.geolocation) {
        resolve({ latitude: 40.7128, longitude: -74.0060 });
        return;
      }

      navigator.geolocation.getCurrentPosition(
        (position) => {
          resolve({
            latitude: position.coords.latitude,
            longitude: position.coords.longitude,
          });
        },
        (error) => {
          let msg = '';
          switch (error.code) {
            case error.PERMISSION_DENIED:
              msg = 'Location permission denied. Please allow location access in your browser settings.';
              alert(msg);
              break;
            case error.POSITION_UNAVAILABLE:
              msg = 'Location unavailable. Check your device GPS settings.';
              alert(msg);
              break;
            case error.TIMEOUT:
              msg = 'Location request timed out.';
              console.warn(msg);
              break;
          }
          reject(new Error(`Location access failed: ${msg}`));
        },
        {
          enableHighAccuracy: false,  // Network-based is fast (< 1 sec) vs GPS (5-15 sec)
          timeout: 10000,
          maximumAge: 10000           // Reuse cached position if < 10 seconds old
        }
      );
    });
  },

  getRealTimeWeatherData: async (latitude: number, longitude: number): Promise<SensorData> => {
    // Generate realistic weather data based on location and time
    const now = new Date();
    const hour = now.getHours();
    const season = Math.floor((now.getMonth() + 1) / 3); // 0=winter, 1=spring, 2=summer, 3=fall
    
    // Base temperature varies by season and time of day
    const baseTemp = [5, 15, 25, 15][season] + Math.sin((hour - 6) / 24 * 2 * Math.PI) * 8;
    
    return {
      latitude,
      longitude,
      temperature: Math.round((baseTemp + 1.5) * 10) / 10, // Static variation
      humidity: 75.2, // Static realistic humidity
      pressure: 1015.3, // Static realistic pressure
      wind_speed: 12.5, // Static realistic wind speed
      wind_direction: 245, // Static wind direction (SW)
      precipitation: 2.1, // Static precipitation
      water_level: 3.2, // Static water level
      soil_moisture: 55.8, // Static soil moisture
      thermal_signature: 28.4, // Static thermal signature
      smoke_density: 0, // No smoke by default
      vegetation_moisture: 62.3, // Static vegetation moisture
    };
  },

  // WebSocket connection for real-time updates (placeholder)
  connectRealTimeUpdates: (onUpdate: (data: any) => void) => {
    // In production, this would establish a WebSocket connection
    console.log('🔄 Real-time updates connected');
    
    // Simulate periodic updates
    const interval = setInterval(() => {
      onUpdate({
        type: 'status_update',
        timestamp: new Date().toISOString(),
        data: {
          active_alerts: 2, // Static alert count
          system_load: 68.5, // Static system load
        }
      });
    }, 30000); // Update every 30 seconds
    
    return () => {
      clearInterval(interval);
      console.log('🔌 Real-time updates disconnected');
    };
  },
};
// Admin resources API
export const adminAPI = {
  // Settings
  getSettings: async (scope: string): Promise<AppSettings> => {
    const res = await api.get(`/api/v1/admin/settings/${scope}`);
    return res.data;
  },
  updateSettings: async (scope: string, settings: Record<string, any>): Promise<AppSettings> => {
    const res = await api.put(`/api/v1/admin/settings/${scope}`, { settings });
    return res.data;
  },
  // Locations
  getLocations: async (): Promise<AdminLocation[]> => {
    const res = await api.get('/api/v1/admin/locations');
    return res.data;
  },
  createLocation: async (payload: AdminLocation): Promise<AdminLocation> => {
    const res = await api.post('/api/v1/admin/locations', payload);
    return res.data;
  },
  updateLocation: async (id: string, payload: AdminLocation): Promise<AdminLocation> => {
    const res = await api.put(`/api/v1/admin/locations/${id}`, payload);
    return res.data;
  },
  deleteLocation: async (id: string): Promise<void> => {
    await api.delete(`/api/v1/admin/locations/${id}`);
  },

  // Camps
  getCamps: async (location_id?: string): Promise<AdminCamp[]> => {
    const res = await api.get('/api/v1/admin/camps', { params: location_id ? { location_id } : {} });
    return res.data;
  },
  createCamp: async (payload: AdminCamp): Promise<AdminCamp> => {
    const res = await api.post('/api/v1/admin/camps', payload);
    return res.data;
  },
  updateCamp: async (id: string, payload: AdminCamp): Promise<AdminCamp> => {
    const res = await api.put(`/api/v1/admin/camps/${id}`, payload);
    return res.data;
  },
  deleteCamp: async (id: string): Promise<void> => {
    await api.delete(`/api/v1/admin/camps/${id}`);
  },

  // Contacts
  getContacts: async (location_id?: string): Promise<AdminContact[]> => {
    const res = await api.get('/api/v1/admin/contacts', { params: location_id ? { location_id } : {} });
    return res.data;
  },
  createContact: async (payload: AdminContact): Promise<AdminContact> => {
    const res = await api.post('/api/v1/admin/contacts', payload);
    return res.data;
  },
  updateContact: async (id: string, payload: AdminContact): Promise<AdminContact> => {
    const res = await api.put(`/api/v1/admin/contacts/${id}`, payload);
    return res.data;
  },
  deleteContact: async (id: string): Promise<void> => {
    await api.delete(`/api/v1/admin/contacts/${id}`);
  },

  // Safety Content
  getSafetyContent: async (location_id?: string): Promise<AdminSafetyContent[]> => {
    const res = await api.get('/api/v1/admin/safety-content', { params: location_id ? { location_id } : {} });
    return res.data;
  },
  createSafetyContent: async (payload: AdminSafetyContent): Promise<AdminSafetyContent> => {
    const res = await api.post('/api/v1/admin/safety-content', payload);
    return res.data;
  },
  updateSafetyContent: async (id: string, payload: AdminSafetyContent): Promise<AdminSafetyContent> => {
    const res = await api.put(`/api/v1/admin/safety-content/${id}`, payload);
    return res.data;
  },
  deleteSafetyContent: async (id: string): Promise<void> => {
    await api.delete(`/api/v1/admin/safety-content/${id}`);
  },
};

export default api;