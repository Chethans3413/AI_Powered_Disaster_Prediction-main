/**
 * usePrediction — Custom hook for fetching and auto-refreshing predictions.
 *
 * Features:
 * - Auto-polls every `refreshInterval` ms (default 30s)
 * - Deduplicates concurrent requests
 * - Exposes loading, error, and refetch states
 */

import { useState, useEffect, useCallback, useRef } from 'react';
import type { Prediction, RiskLevel } from '../types';

const API_BASE = '/api/v1';
const DEFAULT_REFRESH = 30_000; // 30 seconds

interface UsePredictionOptions {
  lat?: number;
  lon?: number;
  disasterType?: string;
  refreshInterval?: number;
  autoRefresh?: boolean;
}

interface UsePredictionResult {
  predictions: Prediction[];
  highRiskCount: number;
  loading: boolean;
  error: string | null;
  lastUpdated: Date | null;
  refetch: () => void;
}

export function usePrediction(options: UsePredictionOptions = {}): UsePredictionResult {
  const {
    lat,
    lon,
    disasterType,
    refreshInterval = DEFAULT_REFRESH,
    autoRefresh = true,
  } = options;

  const [predictions, setPredictions] = useState<Prediction[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [lastUpdated, setLastUpdated] = useState<Date | null>(null);

  // Prevent overlapping fetches
  const fetchingRef = useRef(false);
  // Track mounted state to avoid state updates after unmount
  const mountedRef = useRef(true);

  useEffect(() => {
    mountedRef.current = true;
    return () => { mountedRef.current = false; };
  }, []);

  const fetchPredictions = useCallback(async () => {
    if (fetchingRef.current) return;
    fetchingRef.current = true;
    setLoading(true);

    try {
      // Use agent predictions endpoint for auto-generated results
      const agentRes = await fetch(`${API_BASE}/agents/predictions/latest`);
      if (agentRes.ok) {
        const data = await agentRes.json();
        if (mountedRef.current) {
          setPredictions(data.predictions ?? []);
          setLastUpdated(new Date());
          setError(null);
        }
        return;
      }

      // Fallback: manual prediction request
      const params = new URLSearchParams();
      if (lat !== undefined) params.set('lat', String(lat));
      if (lon !== undefined) params.set('lon', String(lon));
      if (disasterType) params.set('disaster_type', disasterType);

      const res = await fetch(`${API_BASE}/predictions?${params}`);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();

      if (mountedRef.current) {
        setPredictions(Array.isArray(data) ? data : data.predictions ?? []);
        setLastUpdated(new Date());
        setError(null);
      }
    } catch (err: unknown) {
      if (mountedRef.current) {
        setError(err instanceof Error ? err.message : 'Failed to load predictions');
      }
    } finally {
      fetchingRef.current = false;
      if (mountedRef.current) setLoading(false);
    }
  }, [lat, lon, disasterType]);

  // Initial fetch
  useEffect(() => {
    fetchPredictions();
  }, [fetchPredictions]);

  // Auto-refresh
  useEffect(() => {
    if (!autoRefresh) return;
    const id = setInterval(fetchPredictions, refreshInterval);
    return () => clearInterval(id);
  }, [autoRefresh, refreshInterval, fetchPredictions]);

  const highRiskCount = predictions.filter(
    (p) => p.risk_level === 'high' || p.risk_level === 'critical'
  ).length;

  return { predictions, highRiskCount, loading, error, lastUpdated, refetch: fetchPredictions };
}

// Helper — risk level to color
export const riskColor: Record<RiskLevel, string> = {
  low: '#22c55e',
  medium: '#f59e0b',
  high: '#ef4444',
  critical: '#7c3aed',
  unknown: '#6b7280',
};
