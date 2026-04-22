import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Box, Container, Typography, Paper, Grid, Card, CardContent,
  Button, Alert, CircularProgress, Chip, Divider
} from '@mui/material';
import {
  CheckCircle, Memory, Speed, Cloud
} from '@mui/icons-material';
import { useAdmin } from '../contexts/AdminContext';
import { disasterAPI } from '../services/api';
import Navbar from '../components/Navbar';
import Sidebar from '../components/Sidebar';
import SafetyDashboard from './SafetyDashboard';
import Dashboard from './Dashboard';
import Predictions from './Predictions';
import ModernPredictionMap from './ModernPredictionMap';

const AdminDashboard: React.FC = () => {
  const navigate = useNavigate();
  const { isAdmin } = useAdmin();
  const [systemHealth, setSystemHealth] = useState<any>(null);
  const [sidebarOpen, setSidebarOpen] = useState(() => window.innerWidth >= 900);
  const [aiModels] = useState([
    { name: 'Flood', accuracy: 89.5, type: 'flood' },
    { name: 'Earthquake', accuracy: 85.2, type: 'earthquake' },
    { name: 'Fire', accuracy: 92.1, type: 'fire' },
    { name: 'Hurricane', accuracy: 87.8, type: 'hurricane' },
  ]);

  useEffect(() => {
    if (!isAdmin) navigate('/');
  }, [isAdmin, navigate]);

  useEffect(() => {
    const fetch = async () => {
      try {
        const health = await disasterAPI.getHealth();
        setSystemHealth(health);
      } catch (e) {}
    };
    fetch();
    const interval = setInterval(fetch, 30000);
    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    const handleResize = () => {
      if (window.innerWidth >= 900) {
        setSidebarOpen(true);
      } else {
        setSidebarOpen(false);
      }
    };
    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  const handleSidebarToggle = () => {
    setSidebarOpen(!sidebarOpen);
  };

  return (
    <Box sx={{ display: 'flex', height: '100vh' }}>
      {/* Navigation Bar */}
      <Navbar onMenuClick={handleSidebarToggle} />
      
      {/* Sidebar */}
      <Sidebar open={sidebarOpen} onClose={() => setSidebarOpen(false)} />
      
      {/* Main Content */}
      <Box
        component="main"
        sx={{
          flexGrow: 1,
          pt: '64px',
          pl: { 
            xs: 0,
            sm: 0,
            md: sidebarOpen ? '240px' : 0
          },
          transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
          height: '100vh',
          overflow: 'auto',
          width: '100%',
        }}
      >
        <Container maxWidth="xl" sx={{ py: 4 }}>
          {/* Admin Header */}
          <Paper sx={{ p: 3, mb: 3, background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', color: 'white' }}>
            <Typography variant="h4" fontWeight="bold">
              🛡️ Admin Control Panel
            </Typography>
            <Typography variant="body1" sx={{ mt: 1, opacity: 0.9 }}>
              Complete system management, monitoring, and configuration
            </Typography>
          </Paper>

          {/* System Health Section */}
          <Typography variant="h5" gutterBottom sx={{ fontWeight: 700, mb: 3 }}>
            📊 System Health & Monitoring
          </Typography>
          <Grid container spacing={3} sx={{ mb: 4 }}>
            <Grid item xs={12} md={3}>
              <Card>
                <CardContent>
                  <CheckCircle sx={{ color: 'success.main', fontSize: 32, mb: 1 }} />
                  <Typography variant="h6">System Status</Typography>
                  {systemHealth ? (
                    <Chip label={systemHealth.status?.toUpperCase()} color="success" sx={{ mt: 1 }} />
                  ) : (
                    <CircularProgress size={24} sx={{ mt: 1 }} />
                  )}
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} md={3}>
              <Card>
                <CardContent>
                  <Memory sx={{ color: 'primary.main', fontSize: 32, mb: 1 }} />
                  <Typography variant="h6">AI Models</Typography>
                  <Typography variant="h4" color="primary">{aiModels.length}</Typography>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} md={3}>
              <Card>
                <CardContent>
                  <Speed sx={{ color: 'info.main', fontSize: 32, mb: 1 }} />
                  <Typography variant="h6">Uptime</Typography>
                  <Typography variant="h4" color="info.main">
                    {systemHealth?.uptime_seconds ? `${Math.floor(systemHealth.uptime_seconds / 3600)}h` : 'N/A'}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} md={3}>
              <Card>
                <CardContent>
                  <Cloud sx={{ color: 'warning.main', fontSize: 32, mb: 1 }} />
                  <Typography variant="h6">Services</Typography>
                  <Typography variant="h4" color="warning.main">
                    {systemHealth?.services ? Object.keys(systemHealth.services).length : 0}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
          </Grid>

          <Divider sx={{ my: 4 }} />

          {/* Dashboard Section */}
          <Typography variant="h5" gutterBottom sx={{ fontWeight: 700, mb: 3 }}>
            📈 User Dashboard (Live Monitor)
          </Typography>
          <Paper sx={{ p: 3, mb: 4 }}>
            <Dashboard />
          </Paper>

          <Divider sx={{ my: 4 }} />

          {/* Safety Center Section */}
          <Typography variant="h5" gutterBottom sx={{ fontWeight: 700, mb: 3 }}>
            🛡️ Safety Center Management
          </Typography>
          <Alert severity="info" sx={{ mb: 3 }}>
            Monitor and manage safety information displayed to users
          </Alert>
          <Paper sx={{ p: 3, mb: 4 }}>
            <SafetyDashboard />
          </Paper>

          <Divider sx={{ my: 4 }} />

          {/* AI Models Section */}
          <Typography variant="h5" gutterBottom sx={{ fontWeight: 700, mb: 3 }}>
            🤖 AI Model Management
          </Typography>
          <Grid container spacing={3} sx={{ mb: 3 }}>
            {aiModels.map((model, i) => (
              <Grid item xs={12} sm={6} md={3} key={i}>
                <Card>
                  <CardContent>
                    <Typography variant="h6" gutterBottom>{model.name} Model</Typography>
                    <Typography variant="h3" color="primary" sx={{ mb: 1 }}>{model.accuracy}%</Typography>
                    <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                      Current Accuracy
                    </Typography>
                    <Button fullWidth variant="contained" sx={{ background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' }}>
                      Retrain Model
                    </Button>
                  </CardContent>
                </Card>
              </Grid>
            ))}
          </Grid>
          <Paper sx={{ p: 3, mb: 4 }}>
            <Typography variant="h6" gutterBottom fontWeight={600}>User Predictions (Live Monitor)</Typography>
            <Predictions />
          </Paper>

          <Divider sx={{ my: 4 }} />

          {/* Map Configuration Section */}
          <Typography variant="h5" gutterBottom sx={{ fontWeight: 700, mb: 3 }}>
            🗺️ Map Configuration & Monitoring
          </Typography>
          <Alert severity="info" sx={{ mb: 3 }}>
            Monitor user map view and configure risk zones
          </Alert>
          <Paper sx={{ p: 3, mb: 4 }}>
            <ModernPredictionMap />
          </Paper>
        </Container>
      </Box>
    </Box>
  );
};

export default AdminDashboard;