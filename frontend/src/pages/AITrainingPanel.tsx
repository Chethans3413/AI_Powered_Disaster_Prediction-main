import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Container,
  Typography,
  Paper,
  Box,
  Grid,
  Card,
  CardContent,
  Button,
  Tabs,
  Tab,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Chip,
  LinearProgress,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  MenuItem,
  Alert,
  IconButton,
  Tooltip,
  CircularProgress,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  Divider,
} from '@mui/material';
import {
  CloudUpload as UploadIcon,
  PlayArrow as StartIcon,
  Stop as StopIcon,
  Delete as DeleteIcon,
  Refresh as RefreshIcon,
  Assessment as MetricsIcon,
  Cloud as DeployIcon,
  Info as InfoIcon,
  ExpandMore as ExpandMoreIcon,
  CheckCircle as SuccessIcon,
  Download as DownloadIcon,
  Error as ErrorIcon,
  Schedule as PendingIcon,
  Psychology as AIIcon,
  DatasetOutlined as DatasetIcon,
  ModelTraining as TrainingIcon,
} from '@mui/icons-material';
import { Line, Bar, Pie } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip as ChartTooltip,
  Legend,
} from 'chart.js';

import api from '../services/api';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  ChartTooltip,
  Legend
);

interface TabPanelProps {
  children?: React.ReactNode;
  index: number;
  value: number;
}

function TabPanel(props: TabPanelProps) {
  const { children, value, index, ...other } = props;
  return (
    <div 
      hidden={value !== index} 
      {...other}
      style={{ 
        width: '100%',
        display: value === index ? 'block' : 'none',
        minHeight: 'fit-content'
      }}
    >
      {value === index && (
        <Box sx={{ 
          p: 3,
          width: '100%',
          minHeight: 'fit-content',
          overflow: 'visible',
          // Ensure content is fully accessible
          '& > *': {
            maxWidth: '100%',
            overflow: 'visible'
          }
        }}>
          {children}
        </Box>
      )}
    </div>
  );
}

const AITrainingPanel: React.FC = () => {
  const navigate = useNavigate();
  const [tabValue, setTabValue] = useState(0);
  const [systemStatus, setSystemStatus] = useState<any>(null);
  const [models, setModels] = useState<any[]>([]);
  const [datasets, setDatasets] = useState<any[]>([]);
  const [trainingJobs, setTrainingJobs] = useState<any[]>([]);
  const [algorithms, setAlgorithms] = useState<any>(null);
  const [loading, setLoading] = useState({
    status: false,
    models: false,
    datasets: false,
    jobs: false,
  });
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  // Dialogs
  const [uploadDialogOpen, setUploadDialogOpen] = useState(false);
  const [multiUploadDialogOpen, setMultiUploadDialogOpen] = useState(false);
  const [trainDialogOpen, setTrainDialogOpen] = useState(false);
  const [sampleDownloadDialogOpen, setSampleDownloadDialogOpen] = useState(false);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [dragActive, setDragActive] = useState(false);

  // Training form
  const [trainingConfig, setTrainingConfig] = useState({
    disaster_type: 'cyclone',
    model_type: 'cnn',
    dataset_path: '',
    epochs: 100,
    batch_size: 32,
    learning_rate: 0.001,
    validation_split: 0.2,
    use_augmentation: true,
  });

  // Multi-algorithm training
  const [multiAlgorithmMode, setMultiAlgorithmMode] = useState(false);
  const [selectedAlgorithms, setSelectedAlgorithms] = useState<string[]>(['cnn']);
  const [ensembleMode, setEnsembleMode] = useState(false);

  // Upload form
  const [uploadConfig, setUploadConfig] = useState({
    disaster_type: 'cyclone',
    description: '',
  });

  // Multi-disaster upload form
  const [multiUploadConfig, setMultiUploadConfig] = useState({
    description: '',
    disaster_type_column: 'disaster_type',
  });

  useEffect(() => {
    // Check authentication - create dummy token if not exists
    let token = localStorage.getItem('admin_token');
    if (!token) {
      // Create dummy token for development
      token = 'dummy_admin_token_12345';
      localStorage.setItem('admin_token', token);
    }
    
    loadSystemStatus();
    loadModels();
    loadDatasets();
    loadTrainingJobs();
  }, [navigate]);

  useEffect(() => {
    // Auto-refresh training jobs every 5 seconds
    const interval = setInterval(() => {
      if (trainingJobs.some((job) => job.status === 'in_progress')) {
        loadTrainingJobs();
      }
    }, 5000);

    return () => clearInterval(interval);
  }, [trainingJobs]);

  const loadSystemStatus = async () => {
    setLoading((prev) => ({ ...prev, status: true }));
    try {
      const token = localStorage.getItem('admin_token');
      const response = await api.get('/api/v1/ai-training/status', {
        headers: { Authorization: `Bearer ${token}` },
        params: { t: Date.now() } // cache-bust
      });
      const data = response.data;
      setSystemStatus(data);
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading((prev) => ({ ...prev, status: false }));
    }
  };

  const loadModels = async () => {
    setLoading((prev) => ({ ...prev, models: true }));
    try {
      const token = localStorage.getItem('admin_token');
      const response = await api.get('/api/v1/ai-training/models', {
        headers: { Authorization: `Bearer ${token}` },
        params: { t: Date.now() } // cache-bust
      });
      const data = response.data;
      setModels(data.models || []);
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading((prev) => ({ ...prev, models: false }));
    }
  };

  const loadDatasets = async () => {
    setLoading((prev) => ({ ...prev, datasets: true }));
    setError(null);
    try {
      const token = localStorage.getItem('admin_token');
      const response = await api.get('/api/v1/ai-training/datasets', {
        headers: { Authorization: `Bearer ${token}` },
        params: { t: Date.now() } // cache-bust
      });
      const data = response.data;
      setDatasets(data.datasets || []);
      
      if (data.datasets && data.datasets.length === 0) {
        console.log('No datasets found. Upload your first dataset!');
      }
    } catch (err: any) {
      console.error('Error loading datasets:', err);
      setError(`Error loading datasets: ${err.message}`);
      setDatasets([]); // Set empty array on error
    } finally {
      setLoading((prev) => ({ ...prev, datasets: false }));
    }
  };

  const loadTrainingJobs = async () => {
    setLoading((prev) => ({ ...prev, jobs: true }));
    try {
      const token = localStorage.getItem('admin_token');
      const response = await api.get('/api/v1/ai-training/jobs', {
        headers: { Authorization: `Bearer ${token}` },
        params: { t: Date.now() } // cache-bust
      });
      const data = response.data;
      setTrainingJobs(data.jobs || []);
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading((prev) => ({ ...prev, jobs: false }));
    }
  };

  const loadAlgorithmRecommendations = async (disasterType: string) => {
    try {
      const token = localStorage.getItem('admin_token');
      const response = await api.get(
        `/api/v1/ai-training/algorithms/recommendations?disaster_type=${disasterType}`,
        {
          headers: { Authorization: `Bearer ${token}` },
        }
      );
      const data = response.data;
      setAlgorithms(data);
    } catch (err: any) {
      setError(err.message);
    }
  };

  const handleFileUpload = async () => {
    if (!selectedFile) {
      console.error('No file selected for upload');
      setError('Please select a file to upload');
      return;
    }

    console.log('Uploading file:', selectedFile.name, 'Type:', uploadConfig.disaster_type);
    console.log('🧹 Auto-cleaning will be applied: noise removal, outlier detection, data splitting');

    const formData = new FormData();
    formData.append('file', selectedFile);
    formData.append('disaster_type', uploadConfig.disaster_type);
    formData.append('description', uploadConfig.description);
    // Add preprocessing options
    formData.append('apply_lemmatization', 'true');
    formData.append('remove_outliers', 'true');
    formData.append('outlier_method', 'iqr');
    formData.append('normalize_method', 'minmax');

    try {
      const token = localStorage.getItem('admin_token');
      if (!token) {
        throw new Error('Not authenticated. Please login again.');
      }

      console.log('Sending upload request with auto-preprocessing...');
      const response = await api.post('/api/v1/ai-training/datasets/upload-clean', formData, {
        headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'multipart/form-data' },
      });

      console.log('Upload response status:', response.status, response.statusText);
      
      const result = response.data;
      console.log('✅ Upload successful with preprocessing:', result);
      console.log('📊 Data quality score:', result.preprocessing_report?.data_quality_score);
      console.log('🔧 Rows cleaned:', result.preprocessing_report?.rows_removed);
      
      setUploadDialogOpen(false);
      setSelectedFile(null);
      
      // Show success message with preprocessing info
      setError(null);
      alert(`Dataset uploaded and cleaned successfully!\n\nOriginal rows: ${result.preprocessing_report?.original_rows}\nCleaned rows: ${result.preprocessing_report?.final_rows}\nData quality: ${result.preprocessing_report?.data_quality_score?.toFixed(2)}/100\n\nNoise removed, outliers handled, ready for training!`);
      
      console.log('Reloading datasets...');
      await loadDatasets();
      await loadSystemStatus(); // Refresh stats count
      
    } catch (err: any) {
      console.error('Upload error:', err);
      setError(`Upload failed: ${err.message}`);
    }
  };

  const handleMultiDisasterUpload = async () => {
    if (!selectedFile) {
      console.error('No file selected for upload');
      setError('Please select a file to upload');
      return;
    }

    console.log('Uploading multi-disaster file:', selectedFile.name);

    const formData = new FormData();
    formData.append('file', selectedFile);
    formData.append('description', multiUploadConfig.description);
    formData.append('disaster_type_column', multiUploadConfig.disaster_type_column);

    try {
      const token = localStorage.getItem('admin_token');
      if (!token) {
        throw new Error('Not authenticated. Please login again.');
      }

      console.log('Sending multi-disaster upload request...');
      const response = await api.post('/api/v1/ai-training/datasets/upload-multi', formData, {
        headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'multipart/form-data' },
      });

      console.log('Multi-upload response status:', response.status, response.statusText);
      
      const result = response.data;
      console.log('Multi-upload successful:', result);
      
      setMultiUploadDialogOpen(false);
      setSelectedFile(null);
      
      // Show success message
      setError(null);
      console.log('Reloading datasets...');
      await loadDatasets();
      await loadSystemStatus(); // Refresh stats count
      
    } catch (err: any) {
      console.error('Multi-upload error:', err);
      setError(`Upload failed: ${err.message}`);
    }
  };

  const handleStartTraining = async () => {
    try {
      const token = localStorage.getItem('admin_token');
      
      if (multiAlgorithmMode && selectedAlgorithms.length > 0) {
        // Train multiple algorithms with proper error handling
        let successCount = 0;
        let failedAlgorithms = [];
        
        for (const algorithm of selectedAlgorithms) {
          try {
            await api.post('/api/v1/ai-training/train', 
              { 
                ...trainingConfig, 
                model_type: algorithm,
                ensemble_mode: ensembleMode,
                ensemble_id: ensembleMode ? `ensemble_${Date.now()}` : undefined
              },
              { headers: { Authorization: `Bearer ${token}` } }
            );
            successCount++;
            // Small delay between training starts to avoid resource conflicts
            await new Promise(resolve => setTimeout(resolve, 1000));
          } catch (err: any) {
            console.error(`Failed to start training for ${algorithm}:`, err);
            failedAlgorithms.push(algorithm);
          }
        }
        
        setTrainDialogOpen(false);
        await loadTrainingJobs();
        await loadSystemStatus();
        
        if (successCount > 0) {
          if (failedAlgorithms.length > 0) {
            setSuccess(`Started ${successCount} training jobs successfully. Failed: ${failedAlgorithms.join(', ')}`);
          } else {
            if (ensembleMode) {
              setSuccess(`Started ensemble training with ${selectedAlgorithms.length} algorithms! Results will be combined for higher accuracy.`);
            } else {
              setSuccess(`Started ${selectedAlgorithms.length} training jobs successfully!`);
            }
          }
        } else {
          setError(`All training jobs failed to start. Check backend logs.`);
        }
      } else {
        // Single algorithm training
        const response = await api.post('/api/v1/ai-training/train', trainingConfig, {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        });

        if (response.status >= 200 && response.status < 300) {
          setTrainDialogOpen(false);
          await loadTrainingJobs();
          await loadSystemStatus();
          setSuccess('Training job started successfully!');
        }
      }
    } catch (err: any) {
      console.error('Training start error:', err);
      setError(`Training failed: ${err.response?.data?.detail || err.message}`);
    }
  };

  const handleStopTraining = async (jobId: string) => {
    try {
      const token = localStorage.getItem('admin_token');
      await api.post(`/api/v1/ai-training/jobs/${jobId}/stop`, null, {
        headers: { Authorization: `Bearer ${token}` },
      });
      await loadTrainingJobs();
      await loadSystemStatus();
    } catch (err: any) {
      setError(err.message);
    }
  };

  const handleDeployModel = async (modelId: string) => {
    try {
      const token = localStorage.getItem('admin_token');
      await api.post(`/api/v1/ai-training/models/${modelId}/deploy`, null, {
        headers: { Authorization: `Bearer ${token}` },
      });
      await loadModels();
      await loadSystemStatus();
    } catch (err: any) {
      setError(err.message);
    }
  };

  const handleDeleteModel = async (modelId: string) => {
    if (!confirm('Are you sure you want to delete this model?')) return;

    try {
      const token = localStorage.getItem('admin_token');
      await api.delete(`/api/v1/ai-training/models/${modelId}`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      // Optimistic update so repeated deletions reflect immediately
      setModels((prev) => prev.filter((m) => m.model_id !== modelId));
      await loadModels();
      await loadSystemStatus();
    } catch (err: any) {
      setError(err.message);
    }
  };

  const handleDeleteDataset = async (datasetId: string) => {
    if (!confirm('Are you sure you want to delete this dataset? This action cannot be undone.')) return;

    try {
      const token = localStorage.getItem('admin_token');
      const response = await api.delete(`/api/v1/ai-training/datasets/${datasetId}`, {
        headers: { Authorization: `Bearer ${token}` },
      });

      if (response.status === 200 || response.status === 204) {
        setSuccess('Dataset deleted successfully!');
        // Optimistic update to prevent stale item remaining until page refresh
        setDatasets((prev) => prev.filter((d) => d.dataset_id !== datasetId));
        await loadDatasets();
        await loadSystemStatus();
        setError(null);
      }
    } catch (err: any) {
      console.error('Delete dataset error:', err);
      setError(`Delete failed: ${err.response?.data?.detail || err.message}`);
    }
  };

  const handleDeleteTrainingJob = async (jobId: string) => {
    if (!confirm('Are you sure you want to delete this training job? This will also remove associated logs.')) return;

    try {
      const token = localStorage.getItem('admin_token');
      const response = await api.delete(`/api/v1/ai-training/jobs/${jobId}`, {
        headers: { Authorization: `Bearer ${token}` },
      });

      if (response.status === 200 || response.status === 204) {
        setSuccess('Training job deleted successfully!');
        // Optimistic update to reflect immediate removal
        setTrainingJobs((prev) => prev.filter((j) => j.job_id !== jobId));
        await loadTrainingJobs();
        await loadSystemStatus();
        setError(null);
      }
    } catch (err: any) {
      console.error('Delete job error:', err);
      setError(`Delete failed: ${err.response?.data?.detail || err.message}`);
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed':
        return 'success';
      case 'in_progress':
        return 'info';
      case 'failed':
        return 'error';
      case 'pending':
        return 'warning';
      default:
        return 'default';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'completed':
        return <SuccessIcon />;
      case 'in_progress':
        return <CircularProgress size={20} />;
      case 'failed':
        return <ErrorIcon />;
      case 'pending':
        return <PendingIcon />;
      default:
        return <InfoIcon />;
    }
  };

  // Drag and Drop handlers
  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const file = e.dataTransfer.files[0];
      // Check if file is CSV, JSON, or ZIP
      const validTypes = ['.csv', '.json', '.zip'];
      const fileExtension = file.name.substring(file.name.lastIndexOf('.')).toLowerCase();
      
      if (validTypes.includes(fileExtension)) {
        setSelectedFile(file);
      } else {
        setError('Please upload a CSV, JSON, or ZIP file');
      }
    }
  };

  const handleFileInput = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setSelectedFile(e.target.files[0]);
    }
  };

  return (
    <Container maxWidth="xl" sx={{ 
      mt: 4, 
      mb: 8, // More bottom margin for better scrolling
      minHeight: 'auto',
      pb: 4 // Extra padding at bottom
    }}>
      <Box sx={{ mb: 4 }}>
        <Typography variant="h4" gutterBottom>
          <AIIcon sx={{ mr: 1, verticalAlign: 'middle' }} />
          AI Model Training Center
        </Typography>
        <Typography variant="body2" color="text.secondary">
          Train and manage disaster prediction AI models using advanced algorithms
        </Typography>
      </Box>

      {error && (
        <Alert severity="error" sx={{ mb: 3 }} onClose={() => setError(null)}>
          {error}
        </Alert>
      )}
      
      {success && (
        <Alert severity="success" sx={{ mb: 3 }} onClose={() => setSuccess(null)}>
          {success}
        </Alert>
      )}

      {/* System Status Cards */}
      {systemStatus && (
        <Grid container spacing={3} sx={{ mb: 3 }}>
          <Grid item xs={12} md={3}>
            <Card>
              <CardContent>
                <Typography color="text.secondary" gutterBottom>
                  Total Models
                </Typography>
                <Typography variant="h4">{systemStatus.statistics.total_models}</Typography>
                <Chip
                  label={`${systemStatus.statistics.deployed_models} Deployed`}
                  size="small"
                  color="success"
                  sx={{ mt: 1 }}
                />
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} md={3}>
            <Card>
              <CardContent>
                <Typography color="text.secondary" gutterBottom>
                  Training Jobs
                </Typography>
                <Typography variant="h4">{systemStatus.statistics.total_training_jobs}</Typography>
                <Chip
                  label={`${systemStatus.statistics.active_training_jobs} Active`}
                  size="small"
                  color="info"
                  sx={{ mt: 1 }}
                />
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} md={3}>
            <Card>
              <CardContent>
                <Typography color="text.secondary" gutterBottom>
                  Datasets
                </Typography>
                <Typography variant="h4">{systemStatus.statistics.available_datasets}</Typography>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} md={3}>
            <Card>
              <CardContent>
                <Typography color="text.secondary" gutterBottom>
                  GPU Status
                </Typography>
                <Typography variant="h4">
                  {systemStatus.gpu_info?.gpu_available || systemStatus.gpu_info?.gpu_detected ? '✅' : '❌'}
                </Typography>
                <Typography variant="caption" sx={{ display: 'block' }}>
                  {systemStatus.gpu_info?.gpu_available
                    ? `${systemStatus.gpu_info?.gpu_name || 'GPU Available'}`
                    : (systemStatus.gpu_info?.gpu_detected
                        ? `${systemStatus.gpu_info?.gpu_name || 'NVIDIA GPU'}`
                        : 'Not Available')}
                </Typography>
                {systemStatus.gpu_info?.gpu_detected && !systemStatus.gpu_info?.gpu_available && (
                  <Chip
                    label="Install GPU Libraries"
                    size="small"
                    color="warning"
                    sx={{ mt: 1 }}
                  />
                )}
                {systemStatus.gpu_info?.gpu_available && (
                  <Chip
                    label="Training Ready"
                    size="small"
                    color="success"
                    sx={{ mt: 1 }}
                  />
                )}
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      )}

      

      <Paper sx={{ 
        width: '100%',
        display: 'flex',
        flexDirection: 'column',
        overflow: 'visible',
        position: 'relative',
        minHeight: 'fit-content',
        // Ensure all content is accessible
        '& > *': {
          overflow: 'visible'
        }
      }}>
        <Tabs 
          value={tabValue} 
          onChange={(e, v) => setTabValue(v)}
          sx={{ 
            borderBottom: 1, 
            borderColor: 'divider', 
            flexShrink: 0,
            position: 'sticky',
            top: 0,
            backgroundColor: 'background.paper',
            zIndex: 1
          }}
        >
          <Tab label="Datasets" icon={<DatasetIcon />} iconPosition="start" />
          <Tab label="Training Jobs" icon={<TrainingIcon />} iconPosition="start" />
          <Tab label="Trained Models" icon={<AIIcon />} iconPosition="start" />
          <Tab label="Model Analytics" icon={<MetricsIcon />} iconPosition="start" />
          <Tab label="Algorithms" icon={<InfoIcon />} iconPosition="start" />
        </Tabs>

        {/* Datasets Tab */}
        <TabPanel value={tabValue} index={0}>
          <Box sx={{ mb: 2, display: 'flex', justifyContent: 'space-between' }}>
            <Typography variant="h6">Training Datasets</Typography>
            <Box sx={{ display: 'flex', gap: 1 }}>
              <Button
                variant="outlined"
                startIcon={<RefreshIcon />}
                onClick={async () => { await loadDatasets(); await loadSystemStatus(); }}
              >
                Refresh
              </Button>
              <Button
                variant="outlined"
                startIcon={<UploadIcon />}
                onClick={() => setMultiUploadDialogOpen(true)}
              >
                Upload Multi-Disaster File
              </Button>
              <Button
                variant="contained"
                startIcon={<UploadIcon />}
                onClick={() => setUploadDialogOpen(true)}
              >
                Upload Dataset
              </Button>
              <Button
                variant="outlined"
                color="info"
                startIcon={<DownloadIcon />}
                onClick={() => setSampleDownloadDialogOpen(true)}
              >
                Download Sample CSV
              </Button>
            </Box>
          </Box>

          <TableContainer>
            <Table>
              <TableHead>
                <TableRow>
                  <TableCell>Dataset ID</TableCell>
                  <TableCell>Filename</TableCell>
                  <TableCell>Disaster Type</TableCell>
                  <TableCell>Records</TableCell>
                  <TableCell>Size</TableCell>
                  <TableCell>Uploaded</TableCell>
                  <TableCell>Actions</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {datasets.map((dataset, idx) => (
                  <TableRow key={dataset.dataset_id || dataset.id || idx}>
                    <TableCell>{dataset.dataset_id || dataset.id || 'N/A'}</TableCell>
                    <TableCell>{dataset.filename || dataset.name || 'N/A'}</TableCell>
                    <TableCell>
                      <Chip label={dataset.disaster_type} size="small" color="primary" />
                    </TableCell>
                    <TableCell>{dataset.records_count || 'N/A'}</TableCell>
                    <TableCell>
                      {dataset.size_bytes
                        ? `${(dataset.size_bytes / 1024 / 1024).toFixed(2)} MB`
                        : 'N/A'}
                    </TableCell>
                    <TableCell>
                      {dataset.uploaded_at
                        ? new Date(dataset.uploaded_at).toLocaleDateString()
                        : 'N/A'}
                    </TableCell>
                    <TableCell>
                      <IconButton
                        onClick={() => handleDeleteDataset((dataset as any).dataset_id || (dataset as any).id)}
                        color="error"
                        size="small"
                        title="Delete Dataset"
                      >
                        <DeleteIcon />
                      </IconButton>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </TableContainer>
          
          {/* Add some bottom padding for better scrolling */}
          <Box sx={{ height: '20px' }} />
        </TabPanel>

        {/* Training Jobs Tab */}
        <TabPanel value={tabValue} index={1}>
          <Box sx={{ mb: 2, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <Box>
              <Typography variant="h6">Training Jobs</Typography>
              {trainingJobs.filter(j => j.status === 'in_progress').length > 0 && (
                <Chip
                  label={`${trainingJobs.filter(j => j.status === 'in_progress').length} In Progress`}
                  color="info"
                  size="small"
                  icon={<CircularProgress size={12} sx={{ color: 'white' }} />}
                  sx={{ ml: 2 }}
                />
              )}
            </Box>
            <Box>
              <Button
                startIcon={<RefreshIcon />}
                onClick={async () => { await loadTrainingJobs(); await loadSystemStatus(); }}
                sx={{ mr: 1 }}
              >
                Refresh
              </Button>
              <Button
                variant="contained"
                startIcon={<StartIcon />}
                onClick={() => setTrainDialogOpen(true)}
              >
                Start New Training
              </Button>
            </Box>
          </Box>

          <TableContainer>
            <Table>
              <TableHead>
                <TableRow>
                  <TableCell>Job ID</TableCell>
                  <TableCell>Disaster Type</TableCell>
                  <TableCell>Model Type</TableCell>
                  <TableCell>Status</TableCell>
                  <TableCell>Progress</TableCell>
                  <TableCell>Train Acc</TableCell>
                  <TableCell>Val Acc</TableCell>
                  <TableCell>Started</TableCell>
                  <TableCell>Actions</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {trainingJobs.map((job, idx) => (
                  <TableRow 
                    key={(job as any).job_id || (job as any).id || idx}
                    sx={{
                      backgroundColor: job.status === 'in_progress' ? 'action.hover' : 'inherit',
                      '&:hover': {
                        backgroundColor: job.status === 'in_progress' ? 'action.selected' : 'action.hover',
                      },
                    }}
                  >
                    <TableCell>{(job as any).job_id || (job as any).id || 'N/A'}</TableCell>
                    <TableCell>
                      <Chip label={job.disaster_type} size="small" />
                    </TableCell>
                    <TableCell>{job.model_type?.toUpperCase?.() ?? 'N/A'}</TableCell>
                    <TableCell>
                      <Chip
                        icon={getStatusIcon(job.status)}
                        label={job.status === 'in_progress' ? 'TRAINING' : job.status?.toUpperCase?.()}
                        color={getStatusColor(job.status)}
                        size="small"
                        variant={job.status === 'in_progress' ? 'filled' : 'outlined'}
                      />
                    </TableCell>
                    <TableCell>
                      <Box sx={{ display: 'flex', alignItems: 'center' }}>
                        <Box sx={{ width: '100%', mr: 1 }}>
                          <LinearProgress
                            variant="determinate"
                            value={Number.isFinite(job.progress) ? job.progress : 0}
                            color={job.status === 'in_progress' ? 'info' : 'success'}
                            sx={{ height: 8, borderRadius: 4 }}
                          />
                        </Box>
                        <Typography variant="body2" sx={{ minWidth: 45 }}>
                          {(typeof job.progress === 'number' ? job.progress : 0).toFixed(1)}%
                        </Typography>
                      </Box>
                      {job.status === 'in_progress' && (
                        <Typography variant="caption" color="text.secondary">
                          Epoch {job.current_epoch}/{job.total_epochs}
                        </Typography>
                      )}
                    </TableCell>
                    <TableCell>
                      {typeof job.metrics?.accuracy === 'number' ? `${(job.metrics.accuracy).toFixed(1)}%` : 'N/A'}
                    </TableCell>
                    <TableCell>
                      {typeof job.metrics?.val_accuracy === 'number' ? `${(job.metrics.val_accuracy).toFixed(1)}%` : 'N/A'}
                    </TableCell>
                    <TableCell>
                      {job.started_at ? new Date(job.started_at).toLocaleString('en-IN', {
                        timeZone: 'Asia/Kolkata',
                        year: 'numeric',
                        month: '2-digit',
                        day: '2-digit',
                        hour: '2-digit',
                        minute: '2-digit',
                        second: '2-digit',
                        hour12: true
                      }) : 'N/A'}
                    </TableCell>
                    <TableCell>
                      <Box sx={{ display: 'flex', gap: 1 }}>
                        {job.status === 'in_progress' && (
                          <IconButton
                            onClick={() => handleStopTraining(job.job_id)}
                            color="warning"
                            size="small"
                            title="Stop Training"
                          >
                            <StopIcon />
                          </IconButton>
                        )}
                        <IconButton
                          onClick={() => handleDeleteTrainingJob(job.job_id)}
                          color="error"
                          size="small"
                          title="Delete Job"
                        >
                          <DeleteIcon />
                        </IconButton>
                      </Box>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </TableContainer>
          
          {/* Add some bottom padding for better scrolling */}
          <Box sx={{ height: '20px' }} />
        </TabPanel>

        {/* Trained Models Tab */}
        <TabPanel value={tabValue} index={2}>
          <Box sx={{ mb: 2, display: 'flex', justifyContent: 'space-between' }}>
            <Typography variant="h6">Trained Models</Typography>
            <Button startIcon={<RefreshIcon />} onClick={async () => { await loadModels(); await loadSystemStatus(); }}>
              Refresh
            </Button>
          </Box>

          

          <Grid container spacing={2} sx={{ 
            maxHeight: 'none', // Remove height restrictions
            overflow: 'visible' // Allow content to flow naturally
          }}>
            {models.map((model) => (
              <Grid item xs={12} md={6} lg={4} key={(model as any).model_id || (model as any).id}>
                <Card sx={{ 
                  height: 'auto', // Let card size naturally
                  minHeight: '280px', // Minimum height for consistency
                  display: 'flex',
                  flexDirection: 'column'
                }}>
                  <CardContent sx={{ flex: 1 }}>
                    <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 2 }}>
                      <Typography variant="h6">{(model as any).model_id || (model as any).id || model.name || 'Model'}</Typography>
                      {model.deployed && (
                        <Chip label="Deployed" color="success" size="small" />
                      )}
                    </Box>

                    <Typography variant="body2" color="text.secondary" gutterBottom>
                      <strong>Type:</strong> {model.disaster_type} - {model.model_type?.toUpperCase?.() ?? 'N/A'}
                    </Typography>

                    <Grid container spacing={2} sx={{ mt: 1 }}>
                      <Grid item xs={6}>
                        <Typography variant="caption" color="text.secondary">
                          Accuracy
                        </Typography>
                        <Typography variant="body1">
                          {typeof model.accuracy === 'number' ? model.accuracy.toFixed(2) : 'N/A'}%
                        </Typography>
                      </Grid>
                      <Grid item xs={6}>
                        <Typography variant="caption" color="text.secondary">
                          F1 Score
                        </Typography>
                        <Typography variant="body1">
                          {typeof model.f1_score === 'number' ? model.f1_score.toFixed(2) : 'N/A'}%
                        </Typography>
                      </Grid>
                    </Grid>

                    <Typography variant="caption" display="block" sx={{ mt: 2 }}>
                      Trained: {new Date((model as any).trained_on || (model as any).last_trained || (model as any).created_at).toLocaleDateString()}
                    </Typography>

                    <Box sx={{ mt: 2, display: 'flex', gap: 1 }}>
                      {!model.deployed && (
                        <Button
                          size="small"
                          variant="contained"
                          startIcon={<DeployIcon />}
                          onClick={() => handleDeployModel(((model as any).model_id || (model as any).id) as string)}
                        >
                          Deploy
                        </Button>
                      )}
                      <Button
                        size="small"
                        variant="outlined"
                        color="error"
                        startIcon={<DeleteIcon />}
                        onClick={() => handleDeleteModel(((model as any).model_id || (model as any).id) as string)}
                      >
                        Delete
                      </Button>
                    </Box>
                  </CardContent>
                </Card>
              </Grid>
            ))}
          </Grid>
          
          {/* Add some bottom padding for better scrolling */}
          <Box sx={{ height: '20px' }} />
        </TabPanel>

        {/* Model Analytics Tab */}
        <TabPanel value={tabValue} index={3}>
          <Box sx={{ mb: 2, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <Box>
              <Typography variant="h6">Model Performance Analytics</Typography>
              <Typography variant="body2" color="text.secondary">
                View training metrics, accuracy graphs, and model performance over time
              </Typography>
            </Box>
            <Button
              startIcon={<RefreshIcon />}
              onClick={async () => { await loadModels(); await loadTrainingJobs(); await loadSystemStatus(); }}
            >
              Refresh
            </Button>
          </Box>

          {/* Training Metrics Overview */}
          <Grid container spacing={3} sx={{ mb: 3 }}>
            <Grid item xs={12} md={4}>
              <Card>
                <CardContent>
                  <Typography color="text.secondary" gutterBottom>
                    Average Model Accuracy
                  </Typography>
                  <Typography variant="h3" color="primary">
                    {models.length > 0
                      ? `${(
                          models.reduce((sum, m) => sum + (m.accuracy || 0), 0) / models.length
                        ).toFixed(2)}%`
                      : 'N/A'}
                  </Typography>
                  <LinearProgress
                    variant="determinate"
                    value={
                      models.length > 0
                        ? models.reduce((sum, m) => sum + (m.accuracy || 0), 0) / models.length
                        : 0
                    }
                    sx={{ mt: 2 }}
                  />
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} md={4}>
              <Card>
                <CardContent>
                  <Typography color="text.secondary" gutterBottom>
                    Best Performing Model
                  </Typography>
                  <Typography variant="h5">
                    {models.length > 0
                      ? (models.reduce((best, m) => (
                          (typeof m.accuracy === 'number' ? m.accuracy : 0) > 
                          (typeof best.accuracy === 'number' ? best.accuracy : 0) ? m : best
                        ), models[0])?.model_type?.toUpperCase?.() ?? 'N/A')
                      : 'N/A'}
                  </Typography>
                  <Chip
                    label={
                      models.length > 0
                        ? `${models.reduce((best, m) => (
                            (typeof m.accuracy === 'number' ? m.accuracy : 0) > 
                            (typeof best.accuracy === 'number' ? best.accuracy : 0) ? m : best
                          ), models[0])?.accuracy ?? 0}% accuracy`
                        : 'No models yet'
                    }
                    color="success"
                    size="small"
                    sx={{ mt: 1 }}
                  />
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} md={4}>
              <Card>
                <CardContent>
                  <Typography color="text.secondary" gutterBottom>
                    Total Training Time
                  </Typography>
                  <Typography variant="h5">
                    {(trainingJobs
                      .filter((j) => j.status === 'completed')
                      .reduce((total, j) => {
                        if (j.completed_at && j.started_at) {
                          try {
                            const duration =
                              new Date(j.completed_at).getTime() - new Date(j.started_at).getTime();
                            return total + (isNaN(duration) ? 0 : duration);
                          } catch {
                            return total;
                          }
                        }
                        return total;
                      }, 0) / (1000 * 60 * 60)).toFixed(1) || '0.0'}
                    h
                  </Typography>
                  <Typography variant="caption" color="text.secondary">
                    Across {trainingJobs.filter((j) => j.status === 'completed').length} jobs
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
          </Grid>

          {/* Training History Graph */}
          <Card sx={{ mb: 3 }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Training Accuracy Over Time
              </Typography>
              {trainingJobs.filter((j) => j.status === 'completed' && j.metrics && j.completed_at).length > 0 ? (
                <Box sx={{ height: 400 }}>
                  <Line
                    data={{
                      labels: trainingJobs
                        .filter((j) => j.status === 'completed' && j.metrics && j.completed_at)
                        .map((j) => {
                          try {
                            return new Date(j.completed_at).toLocaleDateString();
                          } catch {
                            return 'Unknown';
                          }
                        }),
                      datasets: [
                        {
                          label: 'Training Accuracy',
                          data: trainingJobs
                            .filter((j) => j.status === 'completed' && j.metrics && j.completed_at)
                            .map((j) => (typeof j.metrics?.accuracy === 'number' ? j.metrics.accuracy : 0)),
                          borderColor: 'rgb(75, 192, 192)',
                          backgroundColor: 'rgba(75, 192, 192, 0.2)',
                          tension: 0.4,
                        },
                        {
                          label: 'Validation Accuracy',
                          data: trainingJobs
                            .filter((j) => j.status === 'completed' && j.metrics && j.completed_at)
                            .map((j) => (typeof j.metrics?.val_accuracy === 'number' ? j.metrics.val_accuracy : 0)),
                          borderColor: 'rgb(255, 99, 132)',
                          backgroundColor: 'rgba(255, 99, 132, 0.2)',
                          tension: 0.4,
                        },
                      ],
                    }}
                    options={{
                      responsive: true,
                      maintainAspectRatio: false,
                      plugins: {
                        legend: {
                          position: 'top' as const,
                        },
                        title: {
                          display: true,
                          text: 'Model Training Performance',
                        },
                      },
                      scales: {
                        y: {
                          beginAtZero: true,
                          max: 100,
                          title: {
                            display: true,
                            text: 'Accuracy (%)',
                          },
                        },
                      },
                    }}
                  />
                </Box>
              ) : (
                <Alert severity="info">No completed training jobs with metrics available yet.</Alert>
              )}
            </CardContent>
          </Card>

          {/* Model Performance by Type */}
          <Grid container spacing={3}>
            <Grid item xs={12} md={6}>
              <Card>
                <CardContent>
                  <Typography variant="h6" gutterBottom>
                    Models by Disaster Type
                  </Typography>
                  {models.length > 0 ? (
                    <Box sx={{ height: 300 }}>
                      <Pie
                        data={{
                          labels: [...new Set(models.filter((m) => m.disaster_type).map((m) => m.disaster_type))],
                          datasets: [
                            {
                              data: [...new Set(models.filter((m) => m.disaster_type).map((m) => m.disaster_type))].map(
                                (type) => models.filter((m) => m.disaster_type === type).length
                              ),
                              backgroundColor: [
                                'rgba(255, 99, 132, 0.8)',
                                'rgba(54, 162, 235, 0.8)',
                                'rgba(255, 206, 86, 0.8)',
                                'rgba(75, 192, 192, 0.8)',
                              ],
                            },
                          ],
                        }}
                        options={{
                          responsive: true,
                          maintainAspectRatio: false,
                          plugins: {
                            legend: {
                              position: 'bottom' as const,
                            },
                          },
                        }}
                      />
                    </Box>
                  ) : (
                    <Alert severity="info">No models trained yet.</Alert>
                  )}
                </CardContent>
              </Card>
            </Grid>

            <Grid item xs={12} md={6}>
              <Card>
                <CardContent>
                  <Typography variant="h6" gutterBottom>
                    Model Accuracy Comparison
                  </Typography>
                  {models.length > 0 ? (
                    <Box sx={{ height: 300 }}>
                      <Bar
                        data={{
                          labels: models.map((m) => `${(m.model_type?.toUpperCase?.() || m.name?.toUpperCase?.() || 'N/A')}`),
                          datasets: [
                            {
                              label: 'Accuracy (%)',
                              data: models.map((m) => (typeof m.accuracy === 'number' ? m.accuracy : 0)),
                              backgroundColor: 'rgba(75, 192, 192, 0.8)',
                            },
                          ],
                        }}
                        options={{
                          responsive: true,
                          maintainAspectRatio: false,
                          plugins: {
                            legend: {
                              display: false,
                            },
                          },
                          scales: {
                            y: {
                              beginAtZero: true,
                              max: 100,
                              title: {
                                display: true,
                                text: 'Accuracy (%)',
                              },
                            },
                          },
                        }}
                      />
                    </Box>
                  ) : (
                    <Alert severity="info">No models trained yet.</Alert>
                  )}
                </CardContent>
              </Card>
            </Grid>
          </Grid>

          {/* Detailed Training Jobs Metrics */}
          <Card sx={{ mt: 3 }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Detailed Training Metrics
              </Typography>
              <TableContainer>
                <Table size="small">
                  <TableHead>
                    <TableRow>
                      <TableCell>Job ID</TableCell>
                      <TableCell>Model</TableCell>
                      <TableCell>Accuracy</TableCell>
                      <TableCell>Loss</TableCell>
                      <TableCell>Epochs</TableCell>
                      <TableCell>Duration</TableCell>
                      <TableCell>Status</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {trainingJobs
                      .filter((j) => j.status === 'completed')
                      .map((job, idx) => {
                        const jid = (job as any).job_id || (job as any).id || '';
                        return (
                          <TableRow key={jid || idx}>
                            <TableCell>{jid ? `${String(jid).substring(0, 8)}...` : 'N/A'}</TableCell>
                            <TableCell>
                              <Chip label={job.model_type?.toUpperCase?.() ?? 'N/A'} size="small" />
                            </TableCell>
                            <TableCell>
                              <Chip
                                label={`${job.metrics?.accuracy || 0}%`}
                                color={
                                  (job.metrics?.accuracy || 0) > 90
                                    ? 'success'
                                    : (job.metrics?.accuracy || 0) > 70
                                    ? 'warning'
                                    : 'error'
                                }
                                size="small"
                              />
                            </TableCell>
                            <TableCell>{typeof job.metrics?.loss === 'number' ? job.metrics.loss.toFixed(4) : 'N/A'}</TableCell>
                            <TableCell>{(job as any).epochs ?? 'N/A'}</TableCell>
                            <TableCell>
                              {job.completed_at && (job as any).started_at
                                ? `${(
                                    (new Date(job.completed_at).getTime() -
                                      new Date((job as any).started_at).getTime()) /
                                    60000
                                  ).toFixed(1)}m`
                                : 'N/A'}
                            </TableCell>
                            <TableCell>
                              <Chip label={job.status?.toUpperCase?.() ?? 'N/A'} size="small" />
                            </TableCell>
                          </TableRow>
                        );
                      })}
                  </TableBody>
                </Table>
              </TableContainer>
              {trainingJobs.filter((j) => j.status === 'completed').length === 0 && (
                <Alert severity="info" sx={{ mt: 2 }}>
                  No completed training jobs available yet.
                </Alert>
              )}
            </CardContent>
          </Card>
        </TabPanel>

        {/* Algorithms Tab */}
        <TabPanel value={tabValue} index={4}>
          <Box sx={{ mb: 2, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <Box>
              <Typography variant="h6">Recommended AI/ML Algorithms by Disaster Type</Typography>
              <Typography variant="body2" color="text.secondary">
                Select a disaster type to view recommended algorithms and their characteristics
              </Typography>
            </Box>
            <Button
              startIcon={<RefreshIcon />}
              onClick={async () => {
                if (algorithms?.disaster_type) {
                  await loadAlgorithmRecommendations(algorithms.disaster_type);
                } else {
                  await loadAlgorithmRecommendations('cyclone');
                }
              }}
            >
              Refresh
            </Button>
          </Box>

          <Box sx={{ mb: 3 }}>
            {['cyclone', 'flood', 'wildfire', 'earthquake'].map((type) => (
              <Button
                key={type}
                variant={algorithms?.disaster_type === type ? 'contained' : 'outlined'}
                onClick={() => loadAlgorithmRecommendations(type)}
                sx={{ mr: 1, mb: 1 }}
              >
                {type.charAt(0).toUpperCase() + type.slice(1)}
              </Button>
            ))}
          </Box>

          {algorithms && (
            <Box>
              {algorithms.recommendations.map((algo: any, index: number) => (
                <Accordion key={index}>
                  <AccordionSummary expandIcon={<ExpandMoreIcon />}>
                    <Typography variant="h6">
                      {algo.algorithm} - {algo.name}
                    </Typography>
                  </AccordionSummary>
                  <AccordionDetails>
                    <Typography variant="body2" gutterBottom>
                      <strong>Use Case:</strong> {algo.use_case}
                    </Typography>
                    <Typography variant="body2" gutterBottom>
                      <strong>Recommended For:</strong> {algo.recommended_for}
                    </Typography>

                    <Grid container spacing={2} sx={{ mt: 2 }}>
                      <Grid item xs={12} md={6}>
                        <Typography variant="subtitle2" color="success.main">
                          Pros:
                        </Typography>
                        <List dense>
                          {algo.pros.map((pro: string, i: number) => (
                            <ListItem key={i}>
                              <ListItemIcon>
                                <SuccessIcon color="success" fontSize="small" />
                              </ListItemIcon>
                              <ListItemText primary={pro} />
                            </ListItem>
                          ))}
                        </List>
                      </Grid>
                      <Grid item xs={12} md={6}>
                        <Typography variant="subtitle2" color="warning.main">
                          Cons:
                        </Typography>
                        <List dense>
                          {algo.cons.map((con: string, i: number) => (
                            <ListItem key={i}>
                              <ListItemIcon>
                                <ErrorIcon color="warning" fontSize="small" />
                              </ListItemIcon>
                              <ListItemText primary={con} />
                            </ListItem>
                          ))}
                        </List>
                      </Grid>
                    </Grid>
                  </AccordionDetails>
                </Accordion>
              ))}
            </Box>
          )}
        </TabPanel>
      </Paper>

      {/* Upload Dataset Dialog */}
      <Dialog open={uploadDialogOpen} onClose={() => setUploadDialogOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>Upload Training Dataset with Auto-Cleaning</DialogTitle>
        <DialogContent>
          <Box sx={{ pt: 2 }}>
            {/* Auto-Cleaning Info Alert */}
            <Alert severity="info" sx={{ mb: 2 }}>
              <Typography variant="subtitle2" gutterBottom>
                🧹 Automatic Data Preprocessing Enabled
              </Typography>
              <Typography variant="caption" component="div">
                Your dataset will be automatically cleaned:
              </Typography>
              <Typography variant="caption" component="ul" sx={{ mt: 1, mb: 0 }}>
                <li>✓ Remove noise and duplicate rows</li>
                <li>✓ Handle missing values intelligently</li>
                <li>✓ Detect and cap outliers (IQR method)</li>
                <li>✓ Normalize numerical features</li>
                <li>✓ Smart column mapping for any CSV format</li>
                <li>✓ Split data for training/validation</li>
              </Typography>
            </Alert>

            <TextField
              fullWidth
              select
              label="Disaster Type"
              value={uploadConfig.disaster_type}
              onChange={(e) =>
                setUploadConfig({ ...uploadConfig, disaster_type: e.target.value })
              }
              sx={{ mb: 2 }}
            >
              <MenuItem value="cyclone">Cyclone</MenuItem>
              <MenuItem value="flood">Flood</MenuItem>
              <MenuItem value="wildfire">Wildfire</MenuItem>
              <MenuItem value="earthquake">Earthquake</MenuItem>
            </TextField>

            <TextField
              fullWidth
              multiline
              rows={3}
              label="Description"
              value={uploadConfig.description}
              onChange={(e) =>
                setUploadConfig({ ...uploadConfig, description: e.target.value })
              }
              sx={{ mb: 2 }}
            />

            {/* Drag and Drop Zone */}
            <Box
              onDragEnter={handleDrag}
              onDragLeave={handleDrag}
              onDragOver={handleDrag}
              onDrop={handleDrop}
              sx={{
                border: dragActive ? '3px dashed #1976d2' : '2px dashed #ccc',
                borderRadius: 2,
                p: 4,
                textAlign: 'center',
                backgroundColor: dragActive ? '#e3f2fd' : '#f5f5f5',
                cursor: 'pointer',
                transition: 'all 0.3s ease',
                '&:hover': {
                  backgroundColor: '#e8e8e8',
                  borderColor: '#1976d2',
                },
                mb: 2,
              }}
            >
              <UploadIcon sx={{ fontSize: 48, color: dragActive ? '#1976d2' : '#757575', mb: 2 }} />
              <Typography variant="h6" gutterBottom>
                {dragActive ? 'Drop file here' : 'Drag & Drop your dataset'}
              </Typography>
              <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                or click to browse
              </Typography>
              <Button variant="outlined" component="label">
                Choose File
                <input
                  type="file"
                  hidden
                  accept=".csv,.xlsx,.xls,.json,.zip"
                  onChange={handleFileInput}
                />
              </Button>
              <Typography variant="caption" display="block" sx={{ mt: 2 }} color="text.secondary">
                Supported formats: CSV, Excel (.xlsx, .xls), JSON, ZIP
              </Typography>
            </Box>

            {selectedFile && (
              <Alert severity="success" sx={{ mb: 2 }}>
                <Typography variant="body2">
                  <strong>Selected file:</strong> {selectedFile.name}
                </Typography>
                <Typography variant="caption" display="block">
                  Size: {(selectedFile.size / 1024 / 1024).toFixed(2)} MB
                </Typography>
              </Alert>
            )}
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => {
            setUploadDialogOpen(false);
            setSelectedFile(null);
          }}>
            Cancel
          </Button>
          <Button onClick={handleFileUpload} variant="contained" disabled={!selectedFile}>
            Upload
          </Button>
        </DialogActions>
      </Dialog>

      {/* Upload Multi-Disaster Dataset Dialog */}
      <Dialog open={multiUploadDialogOpen} onClose={() => setMultiUploadDialogOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>Upload Multi-Disaster Dataset</DialogTitle>
        <DialogContent>
          <Alert severity="info" sx={{ mt: 2, mb: 2 }}>
            <Typography variant="body2">
              Upload a single CSV or Excel file containing data for <strong>multiple disaster types</strong>.
              The file must have a column (e.g., "disaster_type" or "disastertype") indicating which disaster each row belongs to.
            </Typography>
            <Typography variant="caption" display="block" sx={{ mt: 1 }}>
              Expected values: cyclone, flood, wildfire, earthquake (also accepts: hurricane, storm, fire, quake, etc.)
            </Typography>
          </Alert>
          
          <Box sx={{ pt: 1 }}>
            <TextField
              fullWidth
              label="Disaster Type Column Name"
              value={multiUploadConfig.disaster_type_column}
              onChange={(e) =>
                setMultiUploadConfig({ ...multiUploadConfig, disaster_type_column: e.target.value })
              }
              helperText="Name of the column in your CSV that contains the disaster type"
              sx={{ mb: 2 }}
            />

            <TextField
              fullWidth
              multiline
              rows={2}
              label="Description"
              value={multiUploadConfig.description}
              onChange={(e) =>
                setMultiUploadConfig({ ...multiUploadConfig, description: e.target.value })
              }
              sx={{ mb: 2 }}
            />

            {/* Drag and Drop Zone */}
            <Box
              onDragEnter={handleDrag}
              onDragLeave={handleDrag}
              onDragOver={handleDrag}
              onDrop={handleDrop}
              sx={{
                border: dragActive ? '3px dashed #1976d2' : '2px dashed #ccc',
                borderRadius: 2,
                p: 4,
                textAlign: 'center',
                backgroundColor: dragActive ? '#e3f2fd' : '#f5f5f5',
                cursor: 'pointer',
                transition: 'all 0.3s ease',
                '&:hover': {
                  backgroundColor: '#e8e8e8',
                  borderColor: '#1976d2',
                },
                mb: 2,
              }}
            >
              <UploadIcon sx={{ fontSize: 48, color: dragActive ? '#1976d2' : '#757575', mb: 2 }} />
              <Typography variant="h6" gutterBottom>
                {dragActive ? 'Drop file here' : 'Drag & Drop your CSV file'}
              </Typography>
              <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                or click to browse
              </Typography>
              <Button variant="outlined" component="label">
                Choose CSV File
                <input
                  type="file"
                  hidden
                  accept=".csv,.xlsx,.xls"
                  onChange={handleFileInput}
                />
              </Button>
              <Typography variant="caption" display="block" sx={{ mt: 2 }} color="text.secondary">
                Supported formats: CSV, Excel (.xlsx, .xls)
              </Typography>
            </Box>

            {selectedFile && (
              <Alert severity="success" sx={{ mb: 2 }}>
                <Typography variant="body2">
                  <strong>Selected file:</strong> {selectedFile.name}
                </Typography>
                <Typography variant="caption" display="block">
                  Size: {(selectedFile.size / 1024 / 1024).toFixed(2)} MB
                </Typography>
              </Alert>
            )}
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => {
            setMultiUploadDialogOpen(false);
            setSelectedFile(null);
          }}>
            Cancel
          </Button>
          <Button onClick={handleMultiDisasterUpload} variant="contained" disabled={!selectedFile}>
            Upload & Split
          </Button>
        </DialogActions>
      </Dialog>

      {/* Start Training Dialog */}
      <Dialog open={trainDialogOpen} onClose={() => setTrainDialogOpen(false)} maxWidth="md" fullWidth>
        <DialogTitle>Start Model Training</DialogTitle>
        <DialogContent>
          <Grid container spacing={2} sx={{ pt: 2 }}>
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                select
                label="Disaster Type"
                value={trainingConfig.disaster_type}
                onChange={(e) =>
                  setTrainingConfig({ ...trainingConfig, disaster_type: e.target.value })
                }
              >
                <MenuItem value="cyclone">Cyclone</MenuItem>
                <MenuItem value="flood">Flood</MenuItem>
                <MenuItem value="wildfire">Wildfire</MenuItem>
                <MenuItem value="earthquake">Earthquake</MenuItem>
              </TextField>
            </Grid>

            <Grid item xs={12}>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, mb: 2, flexWrap: 'wrap' }}>
                <Typography variant="subtitle1">Training Mode:</Typography>
                <Chip 
                  label={multiAlgorithmMode ? "Multiple Algorithms" : "Single Algorithm"}
                  color={multiAlgorithmMode ? "primary" : "default"}
                  onClick={() => setMultiAlgorithmMode(!multiAlgorithmMode)}
                  sx={{ cursor: 'pointer' }}
                />
                {multiAlgorithmMode && (
                  <>
                    <Chip 
                      label={ensembleMode ? "Ensemble: ON" : "Ensemble: OFF"}
                      color={ensembleMode ? "success" : "default"}
                      onClick={() => setEnsembleMode(!ensembleMode)}
                      sx={{ cursor: 'pointer' }}
                      icon={ensembleMode ? <SuccessIcon /> : undefined}
                    />
                    <Tooltip title="Ensemble mode combines predictions from all selected algorithms for a single, more accurate output">
                      <InfoIcon color="action" fontSize="small" />
                    </Tooltip>
                  </>
                )}
              </Box>
            </Grid>

            {ensembleMode && multiAlgorithmMode && (
              <Grid item xs={12}>
                <Alert severity="success" icon={<SuccessIcon />}>
                  <Typography variant="subtitle2" gutterBottom>
                    🎯 Ensemble Learning Mode Enabled
                  </Typography>
                  <Typography variant="caption">
                    Selected algorithms will be trained and their predictions will be combined for higher accuracy. The system will create a meta-model that combines the strengths of each algorithm.
                  </Typography>
                </Alert>
              </Grid>
            )}

            {!multiAlgorithmMode ? (
              <Grid item xs={12} md={6}>
                <TextField
                  fullWidth
                  select
                  label="Model Type"
                  value={trainingConfig.model_type}
                  onChange={(e) =>
                    setTrainingConfig({ ...trainingConfig, model_type: e.target.value })
                  }
                >
                  <MenuItem value="cnn">CNN (Convolutional Neural Network)</MenuItem>
                  <MenuItem value="lstm">LSTM (Long Short-Term Memory)</MenuItem>
                  <MenuItem value="rnn">RNN (Recurrent Neural Network)</MenuItem>
                  <MenuItem value="xgboost">XGBoost (Gradient Boosting)</MenuItem>
                  <MenuItem value="autoencoder">Autoencoder</MenuItem>
                  <MenuItem value="transformer">Transformer</MenuItem>
                </TextField>
              </Grid>
            ) : (
              <Grid item xs={12}>
                <TextField
                  fullWidth
                  select
                  label="Select Algorithms to Train"
                  SelectProps={{
                    multiple: true,
                    value: selectedAlgorithms,
                    onChange: (e) => setSelectedAlgorithms(e.target.value as string[]),
                    renderValue: (selected) => (
                      <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5 }}>
                        {(selected as string[]).map((value) => (
                          <Chip key={value} label={value.toUpperCase()} size="small" />
                        ))}
                      </Box>
                    ),
                  }}
                  helperText="Select multiple algorithms to train simultaneously and compare results"
                >
                  <MenuItem value="cnn">CNN (Convolutional Neural Network)</MenuItem>
                  <MenuItem value="lstm">LSTM (Long Short-Term Memory)</MenuItem>
                  <MenuItem value="rnn">RNN (Recurrent Neural Network)</MenuItem>
                  <MenuItem value="xgboost">XGBoost (Gradient Boosting)</MenuItem>
                  <MenuItem value="autoencoder">Autoencoder</MenuItem>
                  <MenuItem value="transformer">Transformer</MenuItem>
                </TextField>
              </Grid>
            )}

            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                type="number"
                label="Epochs"
                value={trainingConfig.epochs}
                onChange={(e) =>
                  setTrainingConfig({ ...trainingConfig, epochs: parseInt(e.target.value) })
                }
              />
            </Grid>

            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                type="number"
                label="Batch Size"
                value={trainingConfig.batch_size}
                onChange={(e) =>
                  setTrainingConfig({ ...trainingConfig, batch_size: parseInt(e.target.value) })
                }
              />
            </Grid>

            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                type="number"
                label="Learning Rate"
                value={trainingConfig.learning_rate}
                onChange={(e) =>
                  setTrainingConfig({ ...trainingConfig, learning_rate: parseFloat(e.target.value) })
                }
                inputProps={{ step: 0.0001 }}
              />
            </Grid>

            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                type="number"
                label="Validation Split"
                value={trainingConfig.validation_split}
                onChange={(e) =>
                  setTrainingConfig({ ...trainingConfig, validation_split: parseFloat(e.target.value) })
                }
                inputProps={{ step: 0.1, min: 0, max: 1 }}
              />
            </Grid>
          </Grid>
          
          {multiAlgorithmMode && !ensembleMode && (
            <Alert severity="info" sx={{ mt: 2 }}>
              <Typography variant="subtitle2" gutterBottom>
                🚀 Multi-Algorithm Training Enabled
              </Typography>
              <Typography variant="caption">
                {selectedAlgorithms.length} algorithm(s) selected. Training jobs will run simultaneously to help you compare and find the best model for {trainingConfig.disaster_type} prediction.
              </Typography>
            </Alert>
          )}
          
          {multiAlgorithmMode && ensembleMode && (
            <Alert severity="success" sx={{ mt: 2 }}>
              <Typography variant="subtitle2" gutterBottom>
                🎯 Ensemble Mode Active
              </Typography>
              <Typography variant="caption">
                {selectedAlgorithms.length} algorithm(s) selected. All models will be trained and their predictions will be combined into a single, more accurate ensemble output for {trainingConfig.disaster_type} prediction.
              </Typography>
            </Alert>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setTrainDialogOpen(false)}>Cancel</Button>
          <Button 
            onClick={handleStartTraining} 
            variant="contained"
            disabled={multiAlgorithmMode && selectedAlgorithms.length === 0}
          >
            {multiAlgorithmMode 
              ? (ensembleMode 
                  ? `Start Ensemble (${selectedAlgorithms.length} Models)` 
                  : `Start ${selectedAlgorithms.length} Training Job${selectedAlgorithms.length !== 1 ? 's' : ''}`)
              : 'Start Training'}
          </Button>
        </DialogActions>
      </Dialog>

      {/* Download Sample CSV Dialog */}
      <Dialog 
        open={sampleDownloadDialogOpen} 
        onClose={() => setSampleDownloadDialogOpen(false)} 
        maxWidth="sm" 
        fullWidth
      >
        <DialogTitle>Download Sample CSV Template</DialogTitle>
        <DialogContent>
          <Alert severity="info" sx={{ mb: 3 }}>
            Download ready-to-use CSV templates with sample disaster data. 
            These templates include all required columns with proper formatting.
          </Alert>
          
          <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
            Select a disaster type to download its sample CSV:
          </Typography>
          
          <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
            <Button
              variant="outlined"
              fullWidth
              startIcon={<DownloadIcon />}
              onClick={() => {
                window.location.href = `${api.defaults.baseURL}/api/v1/ai-training/datasets/download-sample/earthquake`;
                setSampleDownloadDialogOpen(false);
              }}
            >
              Earthquake Sample (10 records)
            </Button>
            
            <Button
              variant="outlined"
              fullWidth
              startIcon={<DownloadIcon />}
              onClick={() => {
                window.location.href = `${api.defaults.baseURL}/api/v1/ai-training/datasets/download-sample/flood`;
                setSampleDownloadDialogOpen(false);
              }}
            >
              Flood Sample (10 records)
            </Button>
            
            <Button
              variant="outlined"
              fullWidth
              startIcon={<DownloadIcon />}
              onClick={() => {
                window.location.href = `${api.defaults.baseURL}/api/v1/ai-training/datasets/download-sample/fire`;
                setSampleDownloadDialogOpen(false);
              }}
            >
              Fire Sample (10 records)
            </Button>
            
            <Button
              variant="outlined"
              fullWidth
              startIcon={<DownloadIcon />}
              onClick={() => {
                window.location.href = `${api.defaults.baseURL}/api/v1/ai-training/datasets/download-sample/hurricane`;
                setSampleDownloadDialogOpen(false);
              }}
            >
              Hurricane Sample (10 records)
            </Button>
            
            <Button
              variant="outlined"
              fullWidth
              startIcon={<DownloadIcon />}
              onClick={() => {
                window.location.href = `${api.defaults.baseURL}/api/v1/ai-training/datasets/download-sample/multi-disaster`;
                setSampleDownloadDialogOpen(false);
              }}
            >
              Multi-Disaster Sample (Mixed types)
            </Button>
          </Box>
          
          <Alert severity="success" sx={{ mt: 3 }}>
            <Typography variant="body2" fontWeight="bold">
              What's included:
            </Typography>
            <Typography variant="body2" component="ul" sx={{ mt: 1, mb: 0, pl: 2 }}>
              <li>All required columns with proper headers</li>
              <li>Sample data with realistic values</li>
              <li>Correct data types and formats</li>
              <li>Ready to upload for AI training</li>
            </Typography>
          </Alert>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setSampleDownloadDialogOpen(false)}>Close</Button>
        </DialogActions>
      </Dialog>
    </Container>
  );
};

export default AITrainingPanel;
