/**
 * Global error handler utility.
 * Centralizes axios/fetch error normalization so every component
 * gets a consistent, user-friendly error message.
 */

import axios, { AxiosError } from 'axios';

export interface AppError {
  message: string;
  statusCode?: number;
  isNetworkError: boolean;
  isAuthError: boolean;
  raw?: unknown;
}

/**
 * Normalize any thrown value into a structured AppError.
 */
export function normalizeError(err: unknown): AppError {
  if (axios.isAxiosError(err)) {
    const axiosErr = err as AxiosError<{ detail?: string }>;
    const statusCode = axiosErr.response?.status;
    const detail =
      axiosErr.response?.data?.detail ??
      axiosErr.message ??
      'An unexpected error occurred';

    return {
      message: typeof detail === 'string' ? detail : JSON.stringify(detail),
      statusCode,
      isNetworkError: !axiosErr.response,
      isAuthError: statusCode === 401 || statusCode === 403,
      raw: err,
    };
  }

  if (err instanceof Error) {
    return {
      message: err.message,
      isNetworkError: err.message.toLowerCase().includes('network'),
      isAuthError: false,
      raw: err,
    };
  }

  return {
    message: 'An unexpected error occurred',
    isNetworkError: false,
    isAuthError: false,
    raw: err,
  };
}

/**
 * Setup global axios interceptors.
 * Call this once in main.tsx or App.tsx.
 */
export function setupAxiosInterceptors(): void {
  // Request: attach auth token from localStorage
  axios.interceptors.request.use((config) => {
    const token = localStorage.getItem('admin_token');
    if (token && config.headers) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  });

  // Response: handle 401 globally
  axios.interceptors.response.use(
    (response) => response,
    (error: AxiosError) => {
      if (error.response?.status === 401) {
        // Token expired or invalid — clear auth and redirect to login
        localStorage.removeItem('admin_token');
        localStorage.removeItem('admin_user');
        // Use window.location to avoid importing router here
        if (window.location.pathname.startsWith('/admin')) {
          window.location.href = '/admin-login';
        }
      }
      return Promise.reject(error);
    }
  );
}

/**
 * Sleep utility for polling loops.
 */
export const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));

/**
 * Format a relative time string (e.g. "2 minutes ago").
 */
export function timeAgo(dateStr: string | null | undefined): string {
  if (!dateStr) return 'Never';
  const diff = Date.now() - new Date(dateStr).getTime();
  const seconds = Math.floor(diff / 1000);
  if (seconds < 60) return `${seconds}s ago`;
  const minutes = Math.floor(seconds / 60);
  if (minutes < 60) return `${minutes}m ago`;
  const hours = Math.floor(minutes / 60);
  if (hours < 24) return `${hours}h ago`;
  return `${Math.floor(hours / 24)}d ago`;
}
