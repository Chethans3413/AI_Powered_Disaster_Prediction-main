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
  Tabs,
  Tab,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  LinearProgress,
  Chip,
  IconButton,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  ButtonGroup,
  Button,
  Alert,
  CircularProgress,
} from '@mui/material';
import {
  TrendingUp as TrendingUpIcon,
  TrendingDown as TrendingDownIcon,
  Analytics as AnalyticsIcon,
  Assessment as AssessmentIcon,
  Timeline as TimelineIcon,
  PieChart as PieChartIcon,
  BarChart as BarChartIcon,
  ShowChart as ShowChartIcon,
  Refresh as RefreshIcon,
  Download as DownloadIcon,
  FilterList as FilterIcon,
} from '@mui/icons-material';
import { disasterAPI, HealthStatus, SystemMetrics, ModelStatus } from '../services/api';
import api from '../services/api';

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

// Real data interfaces for AI training
interface TrainingJob {
  job_id: string;
  disaster_type: string;
  model_type: string;
  status: string;
  progress: number;
  started_at: string;
  completed_at?: string;
  metrics?: {
    accuracy?: number;
    val_accuracy?: number;
    loss?: number;
  };
}

interface AIModel {
  model_id: string;
  disaster_type: string;
  model_type: string;
  accuracy?: number;
  f1_score?: number;
  trained_on: string;
  deployed: boolean;
}

interface SystemStatus {
  statistics: {
    total_models: number;
    deployed_models: number;
    total_training_jobs: number;
    active_training_jobs: number;
    available_datasets: number;
  };
  gpu_info?: {
    gpu_available: boolean;
    gpu_name?: string;
  };
}

const MockChart: React.FC<{ 
  type: 'line' | 'bar' | 'pie'; 
  data: any[]; 
  title: string;
  height?: number;
}> = ({ type, data, title, height = 300 }) => {
  const getChartColor = (index: number) => {
    const colors = ['#2196f3', '#4caf50', '#ff9800', '#f44336', '#9c27b0', '#00bcd4'];
    return colors[index % colors.length];
  };

  const renderLineChart = () => (
    <Box
      sx={{
        height,
        background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
        borderRadius: 2,
        position: 'relative',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        color: 'white',
      }}
    >
      <Box sx={{ textAlign: 'center' }}>
        <ShowChartIcon sx={{ fontSize: 40, mb: 1 }} />
        <Typography variant="h6">{title}</Typography>
        <Typography variant="body2" sx={{ opacity: 0.8 }}>
          {data.length} data points
        </Typography>
      </Box>
      
      {/* Simulated line chart */}
      <svg
        style={{
          position: 'absolute',
          width: '80%',
          height: '60%',
          opacity: 0.3,
        }}
        viewBox="0 0 300 150"
      >
        <polyline
          fill="none"
          stroke="white"
          strokeWidth="2"
          points={data
            .slice(0, 10)
            .map((_, i) => `${i * 30},${75 + Math.sin(i) * 30}`)
            .join(' ')}
        />
      </svg>
    </Box>
  );

  const renderBarChart = () => (
    <Box
      sx={{
        height,
        background: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
        borderRadius: 2,
        position: 'relative',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        color: 'white',
      }}
    >
      <Box sx={{ textAlign: 'center' }}>
        <BarChartIcon sx={{ fontSize: 40, mb: 1 }} />
        <Typography variant="h6">{title}</Typography>
        <Typography variant="body2" sx={{ opacity: 0.8 }}>
          {data.length} categories
        </Typography>
      </Box>
      
      {/* Simulated bar chart */}
      <Box
        sx={{
          position: 'absolute',
          bottom: 20,
          left: '10%',
          right: '10%',
          display: 'flex',
          alignItems: 'end',
          height: '40%',
          gap: 1,
        }}
      >
        {[40, 60, 80, 50, 70, 90, 30].map((height, i) => (
          <Box
            key={i}
            sx={{
              flex: 1,
              height: `${height}%`,
              backgroundColor: 'rgba(255,255,255,0.6)',
              borderRadius: '2px 2px 0 0',
            }}
          />
        ))}
      </Box>
    </Box>
  );

  const renderPieChart = () => (
    <Box
      sx={{
        height,
        background: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
        borderRadius: 2,
        position: 'relative',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        color: 'white',
      }}
    >
      <Box sx={{ textAlign: 'center' }}>
        <PieChartIcon sx={{ fontSize: 40, mb: 1 }} />
        <Typography variant="h6">{title}</Typography>
        <Typography variant="body2" sx={{ opacity: 0.8 }}>
          Distribution view
        </Typography>
      </Box>
      
      {/* Simulated pie chart */}
      <Box
        sx={{
          position: 'absolute',
          width: 80,
          height: 80,
          borderRadius: '50%',
          background: `conic-gradient(
            rgba(255,255,255,0.8) 0deg 120deg,
            rgba(255,255,255,0.6) 120deg 200deg,
            rgba(255,255,255,0.4) 200deg 280deg,
            rgba(255,255,255,0.3) 280deg 360deg
          )`,
        }}
      />
    </Box>
  );

  switch (type) {
    case 'line':
      return renderLineChart();
    case 'bar':
      return renderBarChart();
    case 'pie':
      return renderPieChart();
    default:
      return renderLineChart();
  }
};

const DataAnalytics: React.FC = () => {
  const [tabValue, setTabValue] = useState(0);
  const [timeRange, setTimeRange] = useState('7d');
  const [selectedMetric, setSelectedMetric] = useState('accuracy');
  const [healthData, setHealthData] = useState<HealthStatus | null>(null);
  const [systemMetrics, setSystemMetrics] = useState<SystemMetrics | null>(null);
  const [modelStatus, setModelStatus] = useState<ModelStatus | null>(null);
  const [loading, setLoading] = useState<{ [key: string]: boolean }>({});
  const [error, setError] = useState<string | null>(null);
  
  // Real AI training data
  const [trainingJobs, setTrainingJobs] = useState<TrainingJob[]>([]);
  const [aiModels, setAIModels] = useState<AIModel[]>([]);
  const [aiSystemStatus, setAISystemStatus] = useState<SystemStatus | null>(null);
  const [aiDataLoading, setAIDataLoading] = useState(true);

  const handleTabChange = (event: React.SyntheticEvent, newValue: number) => {
    setTabValue(newValue);
  };

  const setLoadingState = (key: string, value: boolean) => {
    setLoading(prev => ({ ...prev, [key]: value }));
  };

  const fetchHealthData = async () => {
    setLoadingState('health', true);
    try {
      const health = await disasterAPI.getHealth();
      setHealthData(health);
    } catch (err: any) {
      setError(err.message || 'Failed to fetch health data');
    } finally {
      setLoadingState('health', false);
    }
  };

  const fetchSystemMetrics = async () => {
    setLoadingState('metrics', true);
    try {
      const metrics = await disasterAPI.getSystemMetrics();
      setSystemMetrics(metrics);
    } catch (err: any) {
      setError(err.message || 'Failed to fetch system metrics');
    } finally {
      setLoadingState('metrics', false);
    }
  };

  const fetchModelStatus = async () => {
    setLoadingState('models', true);
    try {
      const status = await disasterAPI.getModelStatus();
      setModelStatus(status);
    } catch (err: any) {
      setError(err.message || 'Failed to fetch model status');
    } finally {
      setLoadingState('models', false);
    }
  };

  const fetchAITrainingData = async () => {
    setAIDataLoading(true);
    try {
      const token = localStorage.getItem('admin_token');
      const headers = token ? { Authorization: `Bearer ${token}` } : {};

      const [statusRes, modelsRes, jobsRes] = await Promise.all([
        api.get('/api/v1/ai-training/status', { headers }),
        api.get('/api/v1/ai-training/models', { headers }),
        api.get('/api/v1/ai-training/jobs', { headers })
      ]);

      setAISystemStatus(statusRes.data);
      setAIModels(modelsRes.data.models || []);
      setTrainingJobs(jobsRes.data.jobs || []);
    } catch (err: any) {
      console.error('Error loading AI training data:', err);
      // Set fallback empty data
      setAISystemStatus({
        statistics: {
          total_models: 0,
          deployed_models: 0,
          total_training_jobs: 0,
          active_training_jobs: 0,
          available_datasets: 0
        }
      });
      setAIModels([]);
      setTrainingJobs([]);
    } finally {
      setAIDataLoading(false);
    }
  };

  const refreshAllData = async () => {
    await Promise.all([
      fetchHealthData(),
      fetchSystemMetrics(),
      fetchModelStatus(),
      fetchAITrainingData(),
    ]);
  };

  useEffect(() => {
    refreshAllData();
  }, []);

  // Calculate real statistics from AI training data
  const realStatistics = {
    totalPredictions: aiSystemStatus?.statistics.total_training_jobs || 0,
    accuracy: aiModels.length > 0 
      ? aiModels.reduce((sum, m) => sum + (m.accuracy || 0), 0) / aiModels.length / 100
      : 0,
    avgProcessingTime: trainingJobs.filter(j => j.completed_at && j.started_at).length > 0
      ? trainingJobs
          .filter(j => j.completed_at && j.started_at)
          .reduce((sum, j) => {
            const duration = new Date(j.completed_at!).getTime() - new Date(j.started_at).getTime();
            return sum + (duration / 1000); // Convert to seconds
          }, 0) / trainingJobs.filter(j => j.completed_at && j.started_at).length
      : 0,
    criticalAlerts: trainingJobs.filter(j => j.status === 'failed').length,
    modelUptime: aiSystemStatus?.statistics.deployed_models || 0,
    dataPoints: aiSystemStatus?.statistics.available_datasets || 0,
  };

  // Convert training jobs to prediction history format
  const predictionHistory = trainingJobs.map((job, index) => ({
    id: index + 1,
    date: job.started_at ? new Date(job.started_at).toISOString().split('T')[0] : new Date().toISOString().split('T')[0],
    disaster_type: job.disaster_type,
    risk_level: job.status === 'completed' ? 'low' : job.status === 'failed' ? 'critical' : 'medium',
    confidence: (job.metrics?.accuracy || 0) / 100,
    accuracy: (job.metrics?.accuracy || 0) / 100,
    processing_time: job.completed_at && job.started_at 
      ? (new Date(job.completed_at).getTime() - new Date(job.started_at).getTime()) / 1000
      : 0,
    location: `${job.model_type} Model`,
  }));

  const getRiskLevelColor = (level: string) => {
    switch (level) {
      case 'critical': return '#f44336';
      case 'high': return '#ff9800';
      case 'medium': return '#2196f3';
      case 'low': return '#4caf50';
      default: return '#9e9e9e';
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'healthy': return 'success';
      case 'degraded': return 'warning';
      case 'unhealthy': return 'error';
      default: return 'default';
    }
  };

  return (
    <Container maxWidth="lg" sx={{ mt: 4, mb: 4, px: { xs: 2, sm: 3, md: 4 }, width: '100%' }}>
      <Paper sx={{ p: 3 }}>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
          <Typography variant="h4" gutterBottom>
            Data Analytics Dashboard
          </Typography>
          <Box>
            <FormControl size="small" sx={{ mr: 2, minWidth: 120 }}>
              <InputLabel>Time Range</InputLabel>
              <Select
                value={timeRange}
                label="Time Range"
                onChange={(e) => setTimeRange(e.target.value)}
              >
                <MenuItem value="1d">Last 24 hours</MenuItem>
                <MenuItem value="7d">Last 7 days</MenuItem>
                <MenuItem value="30d">Last 30 days</MenuItem>
                <MenuItem value="90d">Last 3 months</MenuItem>
              </Select>
            </FormControl>
            <IconButton onClick={refreshAllData} color="primary">
              <RefreshIcon />
            </IconButton>
            <IconButton color="primary">
              <DownloadIcon />
            </IconButton>
          </Box>
        </Box>

        {error && (
          <Alert severity="error" sx={{ mb: 2 }} onClose={() => setError(null)}>
            {error}
          </Alert>
        )}

        {/* Key Metrics Cards */}
        <Grid container spacing={3} sx={{ mb: 3 }}>
          <Grid item xs={12} sm={6} md={3}>
            <Card>
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                  <AssessmentIcon color="primary" sx={{ mr: 1 }} />
                  <Typography variant="h6">Total Predictions</Typography>
                </Box>
                <Typography variant="h4" color="primary">
                  {realStatistics.totalPredictions.toLocaleString()}
                </Typography>
                <Box sx={{ display: 'flex', alignItems: 'center', mt: 1 }}>
                  <TrendingUpIcon color="success" fontSize="small" />
                  <Typography variant="body2" color="success.main">
                    +12% from last period
                  </Typography>
                </Box>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} sm={6} md={3}>
            <Card>
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                  <AnalyticsIcon color="success" sx={{ mr: 1 }} />
                  <Typography variant="h6">Accuracy</Typography>
                </Box>
                <Typography variant="h4" color="success.main">
                  {(realStatistics.accuracy * 100).toFixed(1)}%
                </Typography>
                <LinearProgress
                  variant="determinate"
                  value={realStatistics.accuracy * 100}
                  color="success"
                  sx={{ mt: 1 }}
                />
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} sm={6} md={3}>
            <Card>
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                  <TimelineIcon color="info" sx={{ mr: 1 }} />
                  <Typography variant="h6">Avg Response</Typography>
                </Box>
                <Typography variant="h4" color="info.main">
                  {realStatistics.avgProcessingTime > 3600 
                    ? `${(realStatistics.avgProcessingTime / 3600).toFixed(1)}h`
                    : realStatistics.avgProcessingTime > 60
                    ? `${(realStatistics.avgProcessingTime / 60).toFixed(1)}m`
                    : `${realStatistics.avgProcessingTime.toFixed(1)}s`}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Training time
                </Typography>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} sm={6} md={3}>
            <Card>
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                  <TrendingUpIcon color="warning" sx={{ mr: 1 }} />
                  <Typography variant="h6">Critical Alerts</Typography>
                </Box>
                <Typography variant="h4" color="warning.main">
                  {realStatistics.criticalAlerts}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Failed jobs
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        </Grid>

        <Tabs value={tabValue} onChange={handleTabChange} sx={{ borderBottom: 1, borderColor: 'divider' }}>
          <Tab label="Prediction Analytics" icon={<AnalyticsIcon />} />
          <Tab label="System Performance" icon={<AssessmentIcon />} />
          <Tab label="Model Status" icon={<TimelineIcon />} />
          <Tab label="Historical Data" icon={<BarChartIcon />} />
        </Tabs>

        {/* Prediction Analytics Tab */}
        <TabPanel value={tabValue} index={0}>
          <Grid container spacing={3}>
            <Grid item xs={12} md={6}>
              <Card>
                <CardHeader title="Prediction Accuracy Trends" />
                <CardContent>
                  <MockChart
                    type="line"
                    data={predictionHistory}
                    title="Training Accuracy Over Time"
                    height={250}
                  />
                </CardContent>
              </Card>
            </Grid>

            <Grid item xs={12} md={6}>
              <Card>
                <CardHeader title="Risk Level Distribution" />
                <CardContent>
                  <MockChart
                    type="pie"
                    data={predictionHistory}
                    title="Training Status Distribution"
                    height={250}
                  />
                </CardContent>
              </Card>
            </Grid>

            <Grid item xs={12}>
              <Card>
                <CardHeader title="Disaster Type Analysis" />
                <CardContent>
                  <MockChart
                    type="bar"
                    data={predictionHistory}
                    title="Models by Disaster Type"
                    height={200}
                  />
                </CardContent>
              </Card>
            </Grid>
          </Grid>
        </TabPanel>

        {/* System Performance Tab */}
        <TabPanel value={tabValue} index={1}>
          <Grid container spacing={3}>
            {/* System Health */}
            <Grid item xs={12} md={6}>
              <Card>
                <CardHeader title="System Health" />
                <CardContent>
                  {loading.health ? (
                    <Box sx={{ display: 'flex', justifyContent: 'center', py: 3 }}>
                      <CircularProgress />
                    </Box>
                  ) : healthData ? (
                    <Box>
                      <Box sx={{ mb: 2 }}>
                        <Typography variant="subtitle2" color="text.secondary">
                          Overall Status
                        </Typography>
                        <Chip
                          label={healthData.status.toUpperCase()}
                          color={getStatusColor(healthData.status) as any}
                          sx={{ mt: 0.5 }}
                        />
                      </Box>
                      <Box sx={{ mb: 2 }}>
                        <Typography variant="subtitle2" color="text.secondary">
                          Uptime: {healthData.uptime}
                        </Typography>
                      </Box>
                      <Box>
                        <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                          Services
                        </Typography>
                        {Object.entries(healthData.services).map(([service, status]) => (
                          <Box key={service} sx={{ display: 'flex', justifyContent: 'space-between', mb: 0.5 }}>
                            <Typography variant="body2" sx={{ textTransform: 'capitalize' }}>
                              {service.replace('_', ' ')}
                            </Typography>
                            <Chip
                              label={status}
                              size="small"
                              color={getStatusColor(status) as any}
                            />
                          </Box>
                        ))}
                      </Box>
                    </Box>
                  ) : (
                    <Alert severity="warning">No health data available</Alert>
                  )}
                </CardContent>
              </Card>
            </Grid>

            {/* System Metrics */}
            <Grid item xs={12} md={6}>
              <Card>
                <CardHeader title="Resource Usage" />
                <CardContent>
                  {loading.metrics ? (
                    <Box sx={{ display: 'flex', justifyContent: 'center', py: 3 }}>
                      <CircularProgress />
                    </Box>
                  ) : systemMetrics ? (
                    <Box>
                      <Box sx={{ mb: 2 }}>
                        <Typography variant="subtitle2" color="text.secondary">
                          CPU Usage
                        </Typography>
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                          <LinearProgress
                            variant="determinate"
                            value={systemMetrics.cpu.percent}
                            sx={{ flexGrow: 1 }}
                            color={systemMetrics.cpu.percent > 80 ? 'error' : 'primary'}
                          />
                          <Typography variant="body2">
                            {systemMetrics.cpu.percent.toFixed(1)}%
                          </Typography>
                        </Box>
                      </Box>
                      <Box sx={{ mb: 2 }}>
                        <Typography variant="subtitle2" color="text.secondary">
                          Memory Usage
                        </Typography>
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                          <LinearProgress
                            variant="determinate"
                            value={systemMetrics.memory.percent}
                            sx={{ flexGrow: 1 }}
                            color={systemMetrics.memory.percent > 80 ? 'error' : 'primary'}
                          />
                          <Typography variant="body2">
                            {systemMetrics.memory.percent.toFixed(1)}%
                          </Typography>
                        </Box>
                      </Box>
                      <Box>
                        <Typography variant="subtitle2" color="text.secondary">
                          Disk Usage
                        </Typography>
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                          <LinearProgress
                            variant="determinate"
                            value={systemMetrics.disk.percent}
                            sx={{ flexGrow: 1 }}
                            color={systemMetrics.disk.percent > 80 ? 'error' : 'primary'}
                          />
                          <Typography variant="body2">
                            {systemMetrics.disk.percent.toFixed(1)}%
                          </Typography>
                        </Box>
                      </Box>
                    </Box>
                  ) : (
                    <Alert severity="warning">No metrics data available</Alert>
                  )}
                </CardContent>
              </Card>
            </Grid>
          </Grid>
        </TabPanel>

        {/* Model Status Tab */}
        <TabPanel value={tabValue} index={2}>
          <Grid container spacing={3}>
            {loading.models ? (
              <Grid item xs={12}>
                <Box sx={{ display: 'flex', justifyContent: 'center', py: 4 }}>
                  <CircularProgress />
                </Box>
              </Grid>
            ) : modelStatus ? (
              Object.entries(modelStatus.models).map(([modelName, model]) => (
                <Grid item xs={12} sm={6} md={3} key={modelName}>
                  <Card>
                    <CardContent>
                      <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                        <AnalyticsIcon color="primary" sx={{ mr: 1 }} />
                        <Typography variant="h6" sx={{ textTransform: 'capitalize' }}>
                          {modelName} Model
                        </Typography>
                      </Box>
                      <Box sx={{ mb: 1 }}>
                        <Chip
                          label={model.loaded ? 'Loaded' : 'Not Loaded'}
                          color={model.loaded ? 'success' : 'error'}
                          size="small"
                        />
                      </Box>
                      {model.last_prediction && (
                        <Typography variant="caption" color="text.secondary">
                          Last prediction: {new Date(model.last_prediction).toLocaleString()}
                        </Typography>
                      )}
                    </CardContent>
                  </Card>
                </Grid>
              ))
            ) : (
              <Grid item xs={12}>
                <Alert severity="warning">No model status data available</Alert>
              </Grid>
            )}
          </Grid>
        </TabPanel>

        {/* Historical Data Tab */}
        <TabPanel value={tabValue} index={3}>
          <Card>
            <CardHeader
              title="Recent Training Jobs"
              action={
                <ButtonGroup size="small">
                  <Button onClick={() => setSelectedMetric('accuracy')}>Accuracy</Button>
                  <Button onClick={() => setSelectedMetric('confidence')}>Confidence</Button>
                  <Button onClick={() => setSelectedMetric('processing_time')}>Speed</Button>
                </ButtonGroup>
              }
            />
            <CardContent>
              <TableContainer>
                <Table size="small">
                  <TableHead>
                    <TableRow>
                      <TableCell>Date</TableCell>
                      <TableCell>Disaster Type</TableCell>
                      <TableCell>Risk Level</TableCell>
                      <TableCell>Confidence</TableCell>
                      <TableCell>Accuracy</TableCell>
                      <TableCell>Processing Time</TableCell>
                      <TableCell>Location</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {predictionHistory.slice(0, 10).map((prediction) => (
                      <TableRow key={prediction.id}>
                        <TableCell>{prediction.date}</TableCell>
                        <TableCell sx={{ textTransform: 'capitalize' }}>
                          {prediction.disaster_type}
                        </TableCell>
                        <TableCell>
                          <Chip
                            label={prediction.risk_level}
                            size="small"
                            sx={{
                              backgroundColor: getRiskLevelColor(prediction.risk_level),
                              color: 'white',
                            }}
                          />
                        </TableCell>
                        <TableCell>{(prediction.confidence * 100).toFixed(1)}%</TableCell>
                        <TableCell>{(prediction.accuracy * 100).toFixed(1)}%</TableCell>
                        <TableCell>
                          {prediction.processing_time > 3600 
                            ? `${(prediction.processing_time / 3600).toFixed(1)}h`
                            : prediction.processing_time > 60
                            ? `${(prediction.processing_time / 60).toFixed(1)}m`
                            : `${prediction.processing_time.toFixed(1)}s`}
                        </TableCell>
                        <TableCell>{prediction.location}</TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </TableContainer>
            </CardContent>
          </Card>
        </TabPanel>
      </Paper>
    </Container>
  );
};

export default DataAnalytics;