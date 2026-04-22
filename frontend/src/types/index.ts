/**
 * Shared TypeScript types for the AI Disaster Prediction System.
 * Import from here instead of re-defining types per component.
 */

// ── Risk & Prediction ─────────────────────────────────────────────────────

export type RiskLevel = 'low' | 'medium' | 'high' | 'critical' | 'unknown';

export type DisasterType = 'flood' | 'hurricane' | 'earthquake' | 'fire';

export interface Prediction {
  id?: string;
  disaster_type: DisasterType;
  risk_level: RiskLevel;
  confidence: number;         // 0-1
  probability: number;        // 0-1
  location: {
    lat: number;
    lng: number;
    name?: string;
  };
  time_horizon: number;       // hours
  details?: Record<string, unknown>;
  timestamp: string;          // ISO string
}

export interface PredictionSummary {
  predictions: Prediction[];
  high_risk_count: number;
  total_count: number;
  timestamp: string;
}

// ── Location ──────────────────────────────────────────────────────────────

export interface Location {
  id?: string;
  name: string;
  lat: number;
  lon: number;
  country?: string;
  region?: string;
}

// ── AI Agent Types ────────────────────────────────────────────────────────

export type AgentStatus = 'idle' | 'running' | 'error' | 'disabled';

export interface Agent {
  name: string;
  enabled: boolean;
  status: AgentStatus;
  last_run: string | null;
  last_success: string | null;
  last_error: string | null;
  run_count: number;
  error_count: number;
  recent_logs: string[];
}

export interface AgentStatusMap {
  DataFetchAgent: Agent;
  PredictionAgent: Agent;
  AlertAgent: Agent;
  ModelHealthAgent: Agent;
  ResponseCoordinatorAgent: Agent;
}

export interface AgentFeedMessage {
  type: 'agent_status';
  agents: AgentStatusMap;
  high_risk_count: number;
  alert_count: number;
  timestamp: string;
}

// ── Alert ─────────────────────────────────────────────────────────────────

export interface Alert {
  type: string;
  disaster_type: DisasterType;
  risk_level: RiskLevel;
  location_name: string | null;
  lat: number | null;
  lon: number | null;
  confidence: number;
  message: string;
  created_at: string;
}

// ── Response Plan ─────────────────────────────────────────────────────────

export interface SafeZone {
  name: string;
  lat: number;
  lon: number;
  distance_km: number;
}

export interface ResponsePlan {
  plan_id: string;
  generated_at: string;
  disaster_type: DisasterType;
  risk_level: RiskLevel;
  affected_area: {
    name: string;
    lat: number;
    lon: number;
    radius_km: number;
  };
  evacuation_advisories: string[];
  emergency_contacts: {
    name: string;
    phone: string;
    type: string;
  }[];
  action_priority: string[];
  estimated_safe_zones: SafeZone[];
  resources_needed: Record<string, number>;
}

// ── AI Training ───────────────────────────────────────────────────────────

export type TrainingStatus = 'pending' | 'in_progress' | 'completed' | 'failed' | 'stopped';

export interface TrainingJob {
  job_id: string;
  disaster_type: DisasterType;
  model_type: string;
  status: TrainingStatus;
  progress: number;           // 0-100
  started_at: string;
  estimated_completion?: string;
  current_epoch?: number;
  total_epochs: number;
  metrics?: {
    accuracy?: number;
    loss?: number;
    val_accuracy?: number;
    val_loss?: number;
  };
}

export interface TrainedModel {
  model_id: string;
  disaster_type: DisasterType;
  model_type: string;
  version: string;
  accuracy?: number;
  status: 'deployed' | 'training' | 'failed';
  trained_on: string;
  last_used?: string;
}

export interface Dataset {
  dataset_id: string;
  filename: string;
  disaster_type: DisasterType;
  records_count: number;
  size_bytes: number;
  uploaded_at: string;
}

// ── API Response Wrappers ─────────────────────────────────────────────────

export interface ApiError {
  detail: string;
  status_code?: number;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
}

// ── Auth ──────────────────────────────────────────────────────────────────

export interface AuthUser {
  username: string;
  role: 'admin' | 'user';
  token: string;
}

// ── Dashboard Stats ───────────────────────────────────────────────────────

export interface DashboardStats {
  total_predictions: number;
  high_risk_count: number;
  active_models: number;
  training_jobs_active: number;
  last_updated: string;
}
