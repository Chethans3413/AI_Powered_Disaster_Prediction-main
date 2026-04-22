/**
 * useTraining — Custom hook for ML training job management.
 *
 * Features:
 * - Lists training jobs and models
 * - Polls active job progress every 3 seconds
 * - WebSocket-ready architecture (polls REST as fallback)
 */

import { useState, useEffect, useCallback, useRef } from 'react';
import type { TrainingJob, TrainedModel, Dataset } from '../types';

const API_BASE = '/api/v1';
const POLL_INTERVAL = 3_000; // 3 seconds for active jobs

interface UseTrainingResult {
  jobs: TrainingJob[];
  activeJob: TrainingJob | null;
  models: TrainedModel[];
  datasets: Dataset[];
  loading: boolean;
  error: string | null;
  refetchJobs: () => void;
  refetchModels: () => void;
}

export function useTraining(): UseTrainingResult {
  const [jobs, setJobs] = useState<TrainingJob[]>([]);
  const [models, setModels] = useState<TrainedModel[]>([]);
  const [datasets, setDatasets] = useState<Dataset[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const mountedRef = useRef(true);
  useEffect(() => {
    mountedRef.current = true;
    return () => { mountedRef.current = false; };
  }, []);

  const fetchJobs = useCallback(async () => {
    try {
      const res = await fetch(`${API_BASE}/ai-training/jobs`);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      if (mountedRef.current) {
        setJobs(data.jobs ?? []);
        setError(null);
      }
    } catch (err: unknown) {
      if (mountedRef.current) {
        setError(err instanceof Error ? err.message : 'Failed to load training jobs');
      }
    }
  }, []);

  const fetchModels = useCallback(async () => {
    try {
      const res = await fetch(`${API_BASE}/ai-training/models`);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      if (mountedRef.current) setModels(data.models ?? []);
    } catch {
      // non-critical — keep previous data
    }
  }, []);

  const fetchDatasets = useCallback(async () => {
    try {
      const res = await fetch(`${API_BASE}/ai-training/datasets`);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      if (mountedRef.current) setDatasets(data.datasets ?? []);
    } catch {
      // non-critical
    }
  }, []);

  // Initial load
  useEffect(() => {
    setLoading(true);
    Promise.all([fetchJobs(), fetchModels(), fetchDatasets()]).finally(() => {
      if (mountedRef.current) setLoading(false);
    });
  }, [fetchJobs, fetchModels, fetchDatasets]);

  // Poll active jobs
  const activeJob = jobs.find((j) => j.status === 'in_progress') ?? null;

  useEffect(() => {
    if (!activeJob) return;
    const id = setInterval(fetchJobs, POLL_INTERVAL);
    return () => clearInterval(id);
  }, [activeJob, fetchJobs]);

  return {
    jobs,
    activeJob,
    models,
    datasets,
    loading,
    error,
    refetchJobs: fetchJobs,
    refetchModels: fetchModels,
  };
}
