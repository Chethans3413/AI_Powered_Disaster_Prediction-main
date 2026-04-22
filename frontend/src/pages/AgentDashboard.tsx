import React, { useState, useEffect, useRef, useCallback } from 'react';
import {
  Box, Grid, Paper, Typography, Chip, IconButton, Button,
  LinearProgress, Tooltip, Alert, Divider, List, ListItem,
  ListItemText, Switch, FormControlLabel, CircularProgress,
  Fade, Card, CardContent, CardHeader, Badge,
} from '@mui/material';
import {
  SmartToy as AgentIcon,
  PlayArrow as TriggerIcon,
  Stop as StopIcon,
  Refresh as RefreshIcon,
  Circle as StatusDot,
  Warning as WarningIcon,
  CheckCircle as OkIcon,
  Error as ErrorIcon,
  WifiOff as OfflineIcon,
  Notifications as AlertsIcon,
  Map as MapIcon,
  Psychology as BrainIcon,
  Security as ShieldIcon,
  Cloud as FetchIcon,
} from '@mui/icons-material';
import type { Agent, AgentStatusMap, Alert as AgentAlert, ResponsePlan } from '../types';
import { timeAgo } from '../utils/errorHandler';

const API_BASE = '/api/v1';
const WS_URL = `ws://${window.location.host}/api/v1/agents/feed`;

// ── Agent meta (icon + description) ──────────────────────────────────────────
const AGENT_META: Record<string, { label: string; icon: React.ReactNode; description: string; schedule: string }> = {
  DataFetchAgent: {
    label: 'Data Fetch',
    icon: <FetchIcon />,
    description: 'Pulls live weather, earthquake, and fire hotspot data from external APIs.',
    schedule: 'Every 10 minutes',
  },
  PredictionAgent: {
    label: 'Prediction',
    icon: <BrainIcon />,
    description: 'Runs all 4 ML models against live data to generate disaster risk predictions.',
    schedule: 'Every 15 minutes',
  },
  AlertAgent: {
    label: 'Alert',
    icon: <AlertsIcon />,
    description: 'Sends in-app, email, and SMS notifications when risk exceeds threshold.',
    schedule: 'After each prediction cycle',
  },
  ModelHealthAgent: {
    label: 'Model Health',
    icon: <ShieldIcon />,
    description: 'Monitors ML model accuracy and triggers automatic retraining when needed.',
    schedule: 'Every 24 hours',
  },
  ResponseCoordinatorAgent: {
    label: 'Response Coordinator',
    icon: <MapIcon />,
    description: 'Auto-generates evacuation plans and shelter routes on critical risk events.',
    schedule: 'Every 30 minutes',
  },
};

// ── Status chip ───────────────────────────────────────────────────────────────
const StatusChip: React.FC<{ status: string }> = ({ status }) => {
  const map: Record<string, { color: string; label: string; icon: React.ReactNode }> = {
    idle: { color: '#22c55e', label: 'Idle', icon: <OkIcon sx={{ fontSize: 14 }} /> },
    running: { color: '#3b82f6', label: 'Running', icon: <CircularProgress size={12} sx={{ color: '#3b82f6' }} /> },
    error: { color: '#ef4444', label: 'Error', icon: <ErrorIcon sx={{ fontSize: 14 }} /> },
    disabled: { color: '#6b7280', label: 'Disabled', icon: <OfflineIcon sx={{ fontSize: 14 }} /> },
  };
  const cfg = map[status] ?? map.idle;
  return (
    <Chip
      icon={cfg.icon as any}
      label={cfg.label}
      size="small"
      sx={{
        bgcolor: cfg.color + '22',
        color: cfg.color,
        fontWeight: 700,
        border: `1px solid ${cfg.color}44`,
      }}
    />
  );
};

// ── Single Agent Card ─────────────────────────────────────────────────────────
const AgentCard: React.FC<{
  name: string;
  agent: Agent;
  onTrigger: (name: string) => void;
  onToggle: (name: string, enabled: boolean) => void;
  triggering: boolean;
}> = ({ name, agent, onTrigger, onToggle, triggering }) => {
  const meta = AGENT_META[name] ?? { label: name, icon: <AgentIcon />, description: '', schedule: '' };

  return (
    <Card
      elevation={0}
      sx={{
        border: '1px solid',
        borderColor: agent.status === 'error' ? '#ef444444' : 'divider',
        borderRadius: 3,
        height: '100%',
        transition: 'box-shadow 0.2s',
        '&:hover': { boxShadow: 4 },
      }}
    >
      <CardHeader
        avatar={
          <Box
            sx={{
              width: 42, height: 42,
              borderRadius: 2,
              bgcolor: 'primary.main' + '22',
              display: 'flex', alignItems: 'center', justifyContent: 'center',
              color: 'primary.main',
            }}
          >
            {meta.icon}
          </Box>
        }
        title={
          <Typography fontWeight={700} fontSize={15}>{meta.label}</Typography>
        }
        subheader={<StatusChip status={agent.status} />}
        action={
          <FormControlLabel
            control={
              <Switch
                checked={agent.enabled}
                onChange={(e) => onToggle(name, e.target.checked)}
                size="small"
              />
            }
            label=""
          />
        }
      />
      <CardContent sx={{ pt: 0 }}>
        <Typography variant="body2" color="text.secondary" mb={1.5}>
          {meta.description}
        </Typography>

        <Box display="flex" gap={3} mb={1.5} flexWrap="wrap">
          <Box>
            <Typography variant="caption" color="text.secondary">Schedule</Typography>
            <Typography variant="body2" fontWeight={600}>{meta.schedule}</Typography>
          </Box>
          <Box>
            <Typography variant="caption" color="text.secondary">Last Run</Typography>
            <Typography variant="body2" fontWeight={600}>{timeAgo(agent.last_run)}</Typography>
          </Box>
          <Box>
            <Typography variant="caption" color="text.secondary">Runs</Typography>
            <Typography variant="body2" fontWeight={600}>{agent.run_count}</Typography>
          </Box>
          <Box>
            <Typography variant="caption" color="text.secondary">Errors</Typography>
            <Typography variant="body2" fontWeight={600} color={agent.error_count > 0 ? 'error.main' : 'text.primary'}>
              {agent.error_count}
            </Typography>
          </Box>
        </Box>

        {agent.status === 'running' && (
          <LinearProgress sx={{ mb: 1.5, borderRadius: 1 }} />
        )}

        {agent.last_error && (
          <Alert severity="error" sx={{ mb: 1.5, py: 0, fontSize: 12 }}>
            {agent.last_error}
          </Alert>
        )}

        {/* Recent logs */}
        {agent.recent_logs.length > 0 && (
          <Box
            sx={{
              bgcolor: 'background.default',
              borderRadius: 1.5,
              p: 1,
              maxHeight: 100,
              overflowY: 'auto',
              fontFamily: 'monospace',
              fontSize: 11,
              mb: 1.5,
            }}
          >
            {agent.recent_logs.slice(-5).map((log, i) => (
              <Box key={i} color={log.includes('ERROR') ? '#ef4444' : 'text.secondary'}>
                {log}
              </Box>
            ))}
          </Box>
        )}

        <Button
          variant="outlined"
          size="small"
          startIcon={triggering ? <CircularProgress size={12} /> : <TriggerIcon />}
          onClick={() => onTrigger(name)}
          disabled={triggering || !agent.enabled || agent.status === 'running'}
          fullWidth
        >
          {triggering ? 'Triggering…' : 'Run Now'}
        </Button>
      </CardContent>
    </Card>
  );
};

// ── Default offline agent state (shown when backend is offline) ───────────────
const DEFAULT_AGENTS: AgentStatusMap = {
  DataFetchAgent: {
    name: 'DataFetchAgent', enabled: true, status: 'idle',
    last_run: null, last_success: null, last_error: null,
    run_count: 0, error_count: 0, recent_logs: ['Waiting for backend connection...'],
  },
  PredictionAgent: {
    name: 'PredictionAgent', enabled: true, status: 'idle',
    last_run: null, last_success: null, last_error: null,
    run_count: 0, error_count: 0, recent_logs: ['Waiting for backend connection...'],
  },
  AlertAgent: {
    name: 'AlertAgent', enabled: true, status: 'idle',
    last_run: null, last_success: null, last_error: null,
    run_count: 0, error_count: 0, recent_logs: ['Waiting for backend connection...'],
  },
  ModelHealthAgent: {
    name: 'ModelHealthAgent', enabled: true, status: 'idle',
    last_run: null, last_success: null, last_error: null,
    run_count: 0, error_count: 0, recent_logs: ['Waiting for backend connection...'],
  },
  ResponseCoordinatorAgent: {
    name: 'ResponseCoordinatorAgent', enabled: true, status: 'idle',
    last_run: null, last_success: null, last_error: null,
    run_count: 0, error_count: 0, recent_logs: ['Waiting for backend connection...'],
  },
};

// ── Main Page ─────────────────────────────────────────────────────────────────
const AgentDashboard: React.FC = () => {
  const [agents, setAgents] = useState<Partial<AgentStatusMap>>(DEFAULT_AGENTS);
  const [alerts, setAlerts] = useState<AgentAlert[]>([]);
  const [plans, setPlans] = useState<ResponsePlan[]>([]);
  const [loading, setLoading] = useState(false);
  const [wsConnected, setWsConnected] = useState(false);
  const [backendOnline, setBackendOnline] = useState<boolean | null>(null);
  const [triggering, setTriggering] = useState<string | null>(null);
  const wsRef = useRef<WebSocket | null>(null);
  const mountedRef = useRef(true);

  useEffect(() => {
    mountedRef.current = true;
    return () => { mountedRef.current = false; wsRef.current?.close(); };
  }, []);

  // REST fallback fetch — merges live data ON TOP of defaults so cards always render
  const fetchStatus = useCallback(async () => {
    try {
      const res = await fetch(`${API_BASE}/agents/status`);
      if (!res.ok) {
        if (mountedRef.current) setBackendOnline(false);
        return;
      }
      const data = await res.json();
      if (mountedRef.current) {
        setBackendOnline(true);
        // Merge: keep defaults for any agents not yet returned by backend
        setAgents((prev) => ({ ...prev, ...(data.agents ?? {}) }));
      }
    } catch {
      if (mountedRef.current) setBackendOnline(false);
    }
  }, []);

  const fetchAlerts = useCallback(async () => {
    try {
      const res = await fetch(`${API_BASE}/agents/alerts`);
      if (!res.ok) return;
      const data = await res.json();
      if (mountedRef.current) setAlerts(data.alerts ?? []);
    } catch { /* ignore */ }
  }, []);

  const fetchPlans = useCallback(async () => {
    try {
      const res = await fetch(`${API_BASE}/agents/response-plans`);
      if (!res.ok) return;
      const data = await res.json();
      if (mountedRef.current) setPlans(data.plans ?? []);
    } catch { /* ignore */ }
  }, []);

  // WebSocket for real-time updates
  useEffect(() => {
    const connect = () => {
      try {
        const ws = new WebSocket(WS_URL);
        wsRef.current = ws;

        ws.onopen = () => { if (mountedRef.current) setWsConnected(true); };
        ws.onclose = () => {
          if (mountedRef.current) {
            setWsConnected(false);
            setTimeout(connect, 5000);
          }
        };
        ws.onmessage = (event) => {
          try {
            const msg = JSON.parse(event.data);
            if (msg.type === 'agent_status' && mountedRef.current) {
              setBackendOnline(true);
              setAgents((prev) => ({ ...prev, ...(msg.agents ?? {}) }));
            }
          } catch { /* ignore */ }
        };
        ws.onerror = () => ws.close();
      } catch { /* WS not available, use polling */ }
    };

    connect();
    fetchStatus();
    fetchAlerts();
    fetchPlans();

    const poll = setInterval(() => {
      if (!wsConnected) fetchStatus();
      fetchAlerts();
      fetchPlans();
    }, 10_000);

    return () => clearInterval(poll);
  }, [fetchStatus, fetchAlerts, fetchPlans, wsConnected]);

  const handleTrigger = async (agentName: string) => {
    setTriggering(agentName);
    try {
      await fetch(`${API_BASE}/agents/trigger/${agentName}`, { method: 'POST' });
      setTimeout(fetchStatus, 1500);
    } finally {
      if (mountedRef.current) setTriggering(null);
    }
  };

  const handleToggle = async (agentName: string, enabled: boolean) => {
    const endpoint = enabled ? 'enable' : 'disable';
    await fetch(`${API_BASE}/agents/${endpoint}/${agentName}`, { method: 'POST' });
    fetchStatus();
  };

  const agentEntries = Object.entries(agents) as [string, Agent][];
  const runningCount = agentEntries.filter(([, a]) => a.status === 'running').length;
  const errorCount = agentEntries.filter(([, a]) => a.status === 'error').length;

  return (
    <Box sx={{ p: 3 }}>
      {/* Header */}
      <Box display="flex" alignItems="center" justifyContent="space-between" mb={3}>
        <Box display="flex" alignItems="center" gap={2}>
          <Box
            sx={{
              width: 48, height: 48, borderRadius: 2.5,
              background: 'linear-gradient(135deg, #6366f1, #8b5cf6)',
              display: 'flex', alignItems: 'center', justifyContent: 'center',
            }}
          >
            <AgentIcon sx={{ color: 'white', fontSize: 26 }} />
          </Box>
          <Box>
            <Typography variant="h5" fontWeight={800}>AI Agent Dashboard</Typography>
            <Typography variant="body2" color="text.secondary">
              Autonomous background agents managing your disaster prediction system
            </Typography>
          </Box>
        </Box>

        <Box display="flex" alignItems="center" gap={1.5}>
          <Chip
            icon={<StatusDot sx={{ fontSize: 10, color: wsConnected ? '#22c55e' : '#ef4444' }} />}
            label={wsConnected ? 'Live' : 'Polling'}
            size="small"
            sx={{ bgcolor: 'background.paper', border: '1px solid', borderColor: 'divider' }}
          />
          <IconButton onClick={fetchStatus} size="small">
            <RefreshIcon />
          </IconButton>
        </Box>
      </Box>

      {/* Summary cards */}
      <Grid container spacing={2} mb={3}>
        {[
          { label: 'Total Agents', value: agentEntries.length, color: '#6366f1' },
          { label: 'Running', value: runningCount, color: '#3b82f6' },
          { label: 'Errors', value: errorCount, color: '#ef4444' },
          { label: 'Active Alerts', value: alerts.length, color: '#f59e0b' },
          { label: 'Response Plans', value: plans.length, color: '#22c55e' },
        ].map(({ label, value, color }) => (
          <Grid item xs={6} sm={4} md={2.4} key={label}>
            <Paper
              elevation={0}
              sx={{
                p: 2, borderRadius: 3, textAlign: 'center',
                border: '1px solid', borderColor: 'divider',
              }}
            >
              <Typography variant="h4" fontWeight={800} color={color}>{value}</Typography>
              <Typography variant="caption" color="text.secondary">{label}</Typography>
            </Paper>
          </Grid>
        ))}
      </Grid>

      {/* Backend offline banner */}
      {backendOnline === false && (
        <Alert
          severity="warning"
          sx={{ mb: 3, borderRadius: 2 }}
          action={
            <Button size="small" onClick={fetchStatus}>Retry</Button>
          }
        >
          <strong>Backend offline</strong> — Showing default agent structure. Start the backend server to see live agent status.
        </Alert>
      )}
      {backendOnline === true && (
        <Alert severity="success" sx={{ mb: 3, borderRadius: 2 }} icon={false}>
          ✅ Backend connected — agents are live
        </Alert>
      )}

      {loading ? (
        <Box display="flex" justifyContent="center" p={6}>
          <CircularProgress size={48} />
        </Box>
      ) : (
        <Fade in>
          <Box>
            {/* Agent Cards */}
            <Typography variant="h6" fontWeight={700} mb={2}>Agent Status</Typography>
            <Grid container spacing={2} mb={4}>
              {agentEntries.map(([name, agent]) => (
                <Grid item xs={12} sm={6} md={4} key={name}>
                  <AgentCard
                    name={name}
                    agent={agent}
                    onTrigger={handleTrigger}
                    onToggle={handleToggle}
                    triggering={triggering === name}
                  />
                </Grid>
              ))}
            </Grid>

            {/* Recent Alerts */}
            {alerts.length > 0 && (
              <>
                <Typography variant="h6" fontWeight={700} mb={2}>Recent Alerts</Typography>
                <Paper elevation={0} sx={{ border: '1px solid', borderColor: 'divider', borderRadius: 3, mb: 4, overflow: 'hidden' }}>
                  <List disablePadding>
                    {alerts.slice(0, 10).map((alert, i) => (
                      <React.Fragment key={i}>
                        {i > 0 && <Divider />}
                        <ListItem sx={{ py: 1.5 }}>
                          <ListItemText
                            primary={alert.message}
                            secondary={`${alert.disaster_type} · ${timeAgo(alert.created_at)}`}
                            primaryTypographyProps={{ fontSize: 14 }}
                            secondaryTypographyProps={{ fontSize: 12 }}
                          />
                          <Chip
                            label={alert.risk_level}
                            size="small"
                            color={alert.risk_level === 'critical' ? 'error' : alert.risk_level === 'high' ? 'warning' : 'default'}
                          />
                        </ListItem>
                      </React.Fragment>
                    ))}
                  </List>
                </Paper>
              </>
            )}

            {/* Response Plans */}
            {plans.length > 0 && (
              <>
                <Typography variant="h6" fontWeight={700} mb={2}>Emergency Response Plans</Typography>
                <Grid container spacing={2}>
                  {plans.slice(0, 3).map((plan) => (
                    <Grid item xs={12} md={4} key={plan.plan_id}>
                      <Paper elevation={0} sx={{ p: 2.5, border: '1px solid', borderColor: 'error.light', borderRadius: 3 }}>
                        <Typography fontWeight={700} fontSize={14} mb={0.5}>
                          {plan.disaster_type.toUpperCase()} — {plan.risk_level.toUpperCase()}
                        </Typography>
                        <Typography variant="caption" color="text.secondary">
                          {plan.affected_area.name} · {timeAgo(plan.generated_at)}
                        </Typography>
                        <Divider sx={{ my: 1 }} />
                        <Typography variant="caption" color="text.secondary" fontWeight={600}>Action Priority</Typography>
                        {plan.action_priority.slice(0, 2).map((action, i) => (
                          <Typography key={i} variant="body2" color="error.main" sx={{ fontSize: 12, mt: 0.5 }}>
                            • {action}
                          </Typography>
                        ))}
                      </Paper>
                    </Grid>
                  ))}
                </Grid>
              </>
            )}
          </Box>
        </Fade>
      )}
    </Box>
  );
};

export default AgentDashboard;
