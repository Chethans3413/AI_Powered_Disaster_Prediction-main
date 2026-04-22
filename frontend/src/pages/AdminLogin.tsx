import React, { useState, useEffect } from 'react';
import {
  Box,
  Container,
  Paper,
  Typography,
  TextField,
  Button,
  Alert,
  InputAdornment,
  IconButton,
  CircularProgress,
  Link,
  Card,
  CardContent,
  alpha,
  Stack,
  Divider,
  Grid,
  Chip,
} from '@mui/material';
import {
  Visibility,
  VisibilityOff,
  AdminPanelSettings,
  Login as LoginIcon,
  Shield,
  Security,
  VpnKey,
  Settings,
  Dashboard,
  Help,
  Language,
  Brightness4,
  Assessment,
  LocalHospital,
  Warning,
  LocationOn,
  ContactPhone,
  Info,
  Group,
  Analytics,
  Map,
} from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';
import { useAdmin } from '../contexts/AdminContext';

const API_BASE_URL = 'http://localhost:8000/api/v1';

const AdminLogin: React.FC = () => {
  const navigate = useNavigate();
  const { isAdmin, login } = useAdmin();
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Redirect if already logged in
  useEffect(() => {
    if (isAdmin) {
      navigate('/admin-dashboard');
    }
  }, [isAdmin, navigate]);

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);

    try {
      const response = await fetch(`${API_BASE_URL}/auth/login`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ username, password }),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Login failed');
      }

      const data = await response.json();
      
      // Use context to store admin info (persists across tabs)
      login(data.access_token, data.admin_username, data.admin_email || '');

      // Welcome message: Admin now has access to Safety Center management
      console.log(`Welcome back, ${data.admin_username}! You now have access to Safety Center management and all admin features.`);
      
      // Redirect to admin dashboard
      navigate('/admin-dashboard');
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Box
      sx={{
        minHeight: '100vh',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        background: 'linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%)',
        py: 4,
        px: 2,
      }}
    >
      <Container maxWidth="sm"  sx={{ width: '100%', maxWidth: '520px' }}>
        <Paper
          elevation={0}
          sx={{
            p: { xs: 4, sm: 5 },
            borderRadius: 6,
            width: '100%',
            background: '#ffffff',
            border: '1px solid',
            borderColor: alpha('#667eea', 0.1),
            boxShadow: `0 20px 60px ${alpha('#667eea', 0.15)}`,
          }}
        >
          <Box sx={{ textAlign: 'center', mb: 4 }}>
            <Box
              sx={{
                width: 80,
                height: 80,
                borderRadius: '50%',
                background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                margin: '0 auto 20px',
                boxShadow: '0 10px 30px rgba(102, 126, 234, 0.3)',
              }}
            >
              <Shield sx={{ fontSize: 48, color: 'white' }} />
            </Box>
            <Typography variant="h4" component="h1" fontWeight="bold" gutterBottom sx={{ color: '#1a202c' }}>
              Admin Portal
            </Typography>
            <Typography variant="body2" color="text.secondary" sx={{ mb: 1 }}>
              Secure access to disaster management system
            </Typography>
            <Typography variant="body2" sx={{ mb: 2, color: '#667eea', fontWeight: 500 }}>
              Manage Safety Center content, emergency protocols, and user safety features
            </Typography>
          </Box>

          {error && (
            <Alert severity="error" sx={{ mb: 3 }} onClose={() => setError(null)}>
              {error}
            </Alert>
          )}

          <Card 
            sx={{ 
              mb: 3, 
              background: `linear-gradient(135deg, ${alpha('#667eea', 0.08)} 0%, ${alpha('#764ba2', 0.08)} 100%)`,
              border: '1px solid',
              borderColor: alpha('#667eea', 0.2),
              borderRadius: 3,
            }}
            elevation={0}
          >
            <CardContent sx={{ py: 2.5 }}>
              <Stack direction="row" spacing={1} alignItems="center" sx={{ mb: 1.5 }}>
                <VpnKey sx={{ color: '#667eea', fontSize: 20 }} />
                <Typography variant="subtitle2" fontWeight="bold" sx={{ color: '#667eea' }}>
                  Demo Credentials
                </Typography>
              </Stack>
              <Stack spacing={1}>
                <Box sx={{ display: 'flex', gap: 1 }}>
                  <Typography variant="body2" fontWeight="600">Username:</Typography>
                  <Typography variant="body2" sx={{ fontFamily: 'monospace', color: 'text.secondary' }}>admin</Typography>
                </Box>
                <Box sx={{ display: 'flex', gap: 1 }}>
                  <Typography variant="body2" fontWeight="600">Password:</Typography>
                  <Typography variant="body2" sx={{ fontFamily: 'monospace', color: 'text.secondary' }}>Admin@123</Typography>
                </Box>
              </Stack>
            </CardContent>
          </Card>

          <form onSubmit={handleLogin}>
            <TextField
              fullWidth
              label="Username"
              variant="outlined"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              sx={{ 
                mb: 2.5,
                '& .MuiOutlinedInput-root': {
                  height: 56,
                  '&:hover fieldset': {
                    borderColor: '#667eea',
                  },
                  '&.Mui-focused fieldset': {
                    borderColor: '#667eea',
                    borderWidth: 2,
                  },
                },
              }}
              required
              autoFocus
              autoComplete="username"
            />

            <TextField
              fullWidth
              label="Password"
              type={showPassword ? 'text' : 'password'}
              variant="outlined"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              sx={{ 
                mb: 3,
                '& .MuiOutlinedInput-root': {
                  height: 56,
                  '&:hover fieldset': {
                    borderColor: '#667eea',
                  },
                  '&.Mui-focused fieldset': {
                    borderColor: '#667eea',
                    borderWidth: 2,
                  },
                },
              }}
              required
              autoComplete="current-password"
              InputProps={{
                endAdornment: (
                  <InputAdornment position="end">
                    <IconButton
                      onClick={() => setShowPassword(!showPassword)}
                      edge="end"
                      tabIndex={-1}
                    >
                      {showPassword ? <VisibilityOff /> : <Visibility />}
                    </IconButton>
                  </InputAdornment>
                ),
              }}
            />

            <Button
              fullWidth
              type="submit"
              variant="contained"
              size="large"
              disabled={loading}
              startIcon={loading ? <CircularProgress size={20} color="inherit" /> : <LoginIcon />}
              sx={{
                py: 1.75,
                fontSize: '1.05rem',
                fontWeight: 'bold',
                borderRadius: 3,
                background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                boxShadow: '0 8px 20px rgba(102, 126, 234, 0.3)',
                textTransform: 'none',
                '&:hover': {
                  background: 'linear-gradient(135deg, #5568d3 0%, #6a3f8a 100%)',
                  boxShadow: '0 12px 28px rgba(102, 126, 234, 0.4)',
                  transform: 'translateY(-2px)',
                },
                transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
              }}
            >
              {loading ? 'Signing in...' : 'Sign In to Admin Panel'}
            </Button>
          </form>

          <Divider sx={{ my: 3 }}>
            <Typography variant="caption" color="text.secondary">
              OR
            </Typography>
          </Divider>

          <Button
            fullWidth
            variant="outlined"
            onClick={() => navigate('/')}
            sx={{
              py: 1.5,
              borderRadius: 3,
              borderWidth: 2,
              borderColor: alpha('#667eea', 0.3),
              color: '#667eea',
              fontWeight: 600,
              textTransform: 'none',
              '&:hover': {
                borderWidth: 2,
                borderColor: '#667eea',
                background: alpha('#667eea', 0.05),
              },
            }}
          >
            Continue as Public User
          </Button>
        </Paper>

        {/* Comprehensive Admin Navigation Section */}
        <Box sx={{ mt: 4 }}>
          <Typography 
            variant="h5" 
            sx={{ 
              mb: 3, 
              textAlign: 'center',
              background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
              backgroundClip: 'text',
              WebkitBackgroundClip: 'text',
              WebkitTextFillColor: 'transparent',
              fontWeight: 'bold'
            }}
          >
            Admin Control Center
          </Typography>
          
          {/* Core System Management */}
          <Typography variant="h6" sx={{ mb: 2, color: '#667eea', fontWeight: 'bold' }}>
            🏛️ Core System Management
          </Typography>
          <Grid container spacing={3} sx={{ mb: 4 }}>
            <Grid item xs={12} sm={6} md={4}>
              <Card 
                sx={{
                  background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                  borderRadius: 3,
                  transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
                  cursor: 'pointer',
                  '&:hover': {
                    transform: 'translateY(-8px)',
                    boxShadow: '0 20px 40px rgba(102, 126, 234, 0.3)',
                  }
                }}
                onClick={() => navigate('/admin-dashboard?tab=dashboard')}
              >
                <CardContent sx={{ textAlign: 'center', p: 3 }}>
                  <Dashboard sx={{ fontSize: 40, color: 'white', mb: 2 }} />
                  <Typography variant="h6" sx={{ color: 'white', fontWeight: 'bold', mb: 1 }}>
                    System Dashboard
                  </Typography>
                  <Typography variant="body2" sx={{ color: 'rgba(255,255,255,0.9)' }}>
                    Monitor overall system health and performance metrics
                  </Typography>
                </CardContent>
              </Card>
            </Grid>

            <Grid item xs={12} sm={6} md={4}>
              <Card 
                sx={{
                  background: 'linear-gradient(135deg, #ff9a9e 0%, #fecfef 100%)',
                  borderRadius: 3,
                  transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
                  cursor: 'pointer',
                  '&:hover': {
                    transform: 'translateY(-8px)',
                    boxShadow: '0 20px 40px rgba(255, 154, 158, 0.3)',
                  }
                }}
                onClick={() => navigate('/admin-dashboard?tab=safety')}
              >
                <CardContent sx={{ textAlign: 'center', p: 3 }}>
                  <Security sx={{ fontSize: 40, color: 'white', mb: 2 }} />
                  <Typography variant="h6" sx={{ color: 'white', fontWeight: 'bold', mb: 1 }}>
                    Safety Center Admin
                  </Typography>
                  <Typography variant="body2" sx={{ color: 'rgba(255,255,255,0.9)' }}>
                    Manage user safety features and emergency protocols
                  </Typography>
                </CardContent>
              </Card>
            </Grid>

            <Grid item xs={12} sm={6} md={4}>
              <Card 
                sx={{
                  background: 'linear-gradient(135deg, #a8edea 0%, #fed6e3 100%)',
                  borderRadius: 3,
                  transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
                  cursor: 'pointer',
                  '&:hover': {
                    transform: 'translateY(-8px)',
                    boxShadow: '0 20px 40px rgba(168, 237, 234, 0.3)',
                  }
                }}
                onClick={() => navigate('/admin-dashboard?tab=settings')}
              >
                <CardContent sx={{ textAlign: 'center', p: 3 }}>
                  <Settings sx={{ fontSize: 40, color: 'white', mb: 2 }} />
                  <Typography variant="h6" sx={{ color: 'white', fontWeight: 'bold', mb: 1 }}>
                    System Settings
                  </Typography>
                  <Typography variant="body2" sx={{ color: 'rgba(255,255,255,0.9)' }}>
                    Configure system settings and preferences
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
          </Grid>

          {/* AI & Prediction Management */}
          <Typography variant="h6" sx={{ mb: 2, color: '#667eea', fontWeight: 'bold' }}>
            🤖 AI & Prediction Management
          </Typography>
          <Grid container spacing={3} sx={{ mb: 4 }}>
            <Grid item xs={12} sm={6} md={4}>
              <Card 
                sx={{
                  background: 'linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%)',
                  borderRadius: 3,
                  transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
                  cursor: 'pointer',
                  '&:hover': {
                    transform: 'translateY(-8px)',
                    boxShadow: '0 20px 40px rgba(252, 182, 159, 0.3)',
                  }
                }}
                onClick={() => navigate('/admin-dashboard?tab=predictions')}
              >
                <CardContent sx={{ textAlign: 'center', p: 3 }}>
                  <Analytics sx={{ fontSize: 40, color: 'white', mb: 2 }} />
                  <Typography variant="h6" sx={{ color: 'white', fontWeight: 'bold', mb: 1 }}>
                    AI Predictions Admin
                  </Typography>
                  <Typography variant="body2" sx={{ color: 'rgba(255,255,255,0.9)' }}>
                    Monitor and manage AI prediction algorithms
                  </Typography>
                </CardContent>
              </Card>
            </Grid>

            <Grid item xs={12} sm={6} md={4}>
              <Card 
                sx={{
                  background: 'linear-gradient(135deg, #a1c4fd 0%, #c2e9fb 100%)',
                  borderRadius: 3,
                  transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
                  cursor: 'pointer',
                  '&:hover': {
                    transform: 'translateY(-8px)',
                    boxShadow: '0 20px 40px rgba(161, 196, 253, 0.3)',
                  }
                }}
                onClick={() => navigate('/admin-dashboard?tab=map')}
              >
                <CardContent sx={{ textAlign: 'center', p: 3 }}>
                  <Map sx={{ fontSize: 40, color: 'white', mb: 2 }} />
                  <Typography variant="h6" sx={{ color: 'white', fontWeight: 'bold', mb: 1 }}>
                    Prediction Map Admin
                  </Typography>
                  <Typography variant="body2" sx={{ color: 'rgba(255,255,255,0.9)' }}>
                    Configure interactive map settings and zones
                  </Typography>
                </CardContent>
              </Card>
            </Grid>

            <Grid item xs={12} sm={6} md={4}>
              <Card 
                sx={{
                  background: 'linear-gradient(135deg, #d299c2 0%, #fef9d7 100%)',
                  borderRadius: 3,
                  transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
                  cursor: 'pointer',
                  '&:hover': {
                    transform: 'translateY(-8px)',
                    boxShadow: '0 20px 40px rgba(210, 153, 194, 0.3)',
                  }
                }}
                onClick={() => navigate('/admin-dashboard?tab=ai-training')}
              >
                <CardContent sx={{ textAlign: 'center', p: 3 }}>
                  <Assessment sx={{ fontSize: 40, color: 'white', mb: 2 }} />
                  <Typography variant="h6" sx={{ color: 'white', fontWeight: 'bold', mb: 1 }}>
                    AI Training Panel
                  </Typography>
                  <Typography variant="body2" sx={{ color: 'rgba(255,255,255,0.9)' }}>
                    Train and optimize AI models for disaster prediction
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
          </Grid>

          {/* Emergency & Service Management */}
          <Typography variant="h6" sx={{ mb: 2, color: '#667eea', fontWeight: 'bold' }}>
            🚨 Emergency & Service Management
          </Typography>
          <Grid container spacing={3} sx={{ mb: 4 }}>
            <Grid item xs={12} sm={6} md={6}>
              <Card 
                sx={{
                  background: 'linear-gradient(135deg, #ff6b6b 0%, #ee5a52 100%)',
                  borderRadius: 3,
                  transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
                  cursor: 'pointer',
                  '&:hover': {
                    transform: 'translateY(-8px)',
                    boxShadow: '0 20px 40px rgba(255, 107, 107, 0.3)',
                  }
                }}
                onClick={() => navigate('/admin-dashboard?tab=emergency')}
              >
                <CardContent sx={{ textAlign: 'center', p: 3 }}>
                  <LocalHospital sx={{ fontSize: 40, color: 'white', mb: 2 }} />
                  <Typography variant="h6" sx={{ color: 'white', fontWeight: 'bold', mb: 1 }}>
                    Emergency Services Admin
                  </Typography>
                  <Typography variant="body2" sx={{ color: 'rgba(255,255,255,0.9)' }}>
                    Manage emergency services, shelters, and response teams
                  </Typography>
                </CardContent>
              </Card>
            </Grid>

            <Grid item xs={12} sm={6} md={6}>
              <Card 
                sx={{
                  background: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
                  borderRadius: 3,
                  transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
                  cursor: 'pointer',
                  '&:hover': {
                    transform: 'translateY(-8px)',
                    boxShadow: '0 20px 40px rgba(79, 172, 254, 0.3)',
                  }
                }}
                onClick={() => navigate('/admin-dashboard?tab=users')}
              >
                <CardContent sx={{ textAlign: 'center', p: 3 }}>
                  <Group sx={{ fontSize: 40, color: 'white', mb: 2 }} />
                  <Typography variant="h6" sx={{ color: 'white', fontWeight: 'bold', mb: 1 }}>
                    User Management
                  </Typography>
                  <Typography variant="body2" sx={{ color: 'rgba(255,255,255,0.9)' }}>
                    Monitor user accounts and activity across all sections
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
          </Grid>

          {/* Quick Admin Actions Panel */}
          <Paper 
            sx={{ 
              mt: 4, 
              p: 3, 
              background: 'linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%)',
              backdropFilter: 'blur(10px)',
              borderRadius: 3,
              border: '1px solid rgba(102, 126, 234, 0.2)'
            }}
          >
            <Typography variant="h6" sx={{ mb: 2, color: '#667eea', fontWeight: 'bold' }}>
              🚀 Quick Admin Actions
            </Typography>
            <Stack direction={{ xs: 'column', sm: 'row' }} spacing={2} flexWrap="wrap" useFlexGap>
              <Button
                variant="outlined"
                startIcon={<Dashboard />}
                onClick={() => navigate('/admin-dashboard?tab=overview')}
                sx={{
                  borderColor: '#667eea',
                  color: '#667eea',
                  flex: '1 1 200px',
                  '&:hover': {
                    borderColor: '#5568d3',
                    backgroundColor: alpha('#667eea', 0.1),
                  }
                }}
              >
                System Overview
              </Button>
              <Button
                variant="outlined"
                startIcon={<Analytics />}
                onClick={() => navigate('/admin-dashboard?tab=analytics')}
                sx={{
                  borderColor: '#667eea',
                  color: '#667eea',
                  flex: '1 1 200px',
                  '&:hover': {
                    borderColor: '#5568d3',
                    backgroundColor: alpha('#667eea', 0.1),
                  }
                }}
              >
                View Analytics
              </Button>
              <Button
                variant="outlined"
                startIcon={<Security />}
                onClick={() => navigate('/admin-dashboard?tab=safety')}
                sx={{
                  borderColor: '#667eea',
                  color: '#667eea',
                  flex: '1 1 200px',
                  '&:hover': {
                    borderColor: '#5568d3',
                    backgroundColor: alpha('#667eea', 0.1),
                  }
                }}
              >
                Safety Management
              </Button>
              <Button
                variant="outlined"
                startIcon={<Group />}
                onClick={() => navigate('/admin-dashboard?tab=users')}
                sx={{
                  borderColor: '#667eea',
                  color: '#667eea',
                  flex: '1 1 200px',
                  '&:hover': {
                    borderColor: '#5568d3',
                    backgroundColor: alpha('#667eea', 0.1),
                  }
                }}
              >
                Manage Users
              </Button>
            </Stack>
          </Paper>

          {/* Features Information Panel */}
          <Paper 
            sx={{ 
              mt: 3, 
              p: 3, 
              background: 'linear-gradient(135deg, rgba(255, 154, 158, 0.1) 0%, rgba(254, 207, 239, 0.1) 100%)',
              backdropFilter: 'blur(10px)',
              borderRadius: 3,
              border: '1px solid rgba(255, 154, 158, 0.2)'
            }}
          >
            <Typography variant="h6" sx={{ mb: 2, color: '#ff6b6b', fontWeight: 'bold' }}>
              📋 All User Features Available in Admin Context
            </Typography>
            <Typography variant="body2" sx={{ color: 'text.secondary', lineHeight: 1.6 }}>
              As an administrator, you have access to ALL user interface features from within the admin dashboard. 
              Each section includes user views with admin-level controls and settings. Navigate through tabs to access:
              Dashboard views, Safety Center, Predictions, Interactive Maps, Emergency Services, and Settings - 
              all with administrative oversight and management capabilities.
            </Typography>
          </Paper>
        </Box>

        <Box sx={{ mt: 4, textAlign: 'center' }}>
          <Stack direction="row" spacing={1} justifyContent="center" alignItems="center">
            <Security sx={{ fontSize: 16, color: '#667eea' }} />
            <Typography 
              variant="caption" 
              sx={{ 
                color: '#667eea',
                fontWeight: 600,
              }}
            >
              Secure Admin Portal - 256-bit Encryption
            </Typography>
          </Stack>
        </Box>
      </Container>
    </Box>
  );
};

export default AdminLogin;
