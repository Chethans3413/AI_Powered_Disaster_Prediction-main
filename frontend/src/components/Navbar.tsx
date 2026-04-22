import React, { useState, useEffect, useContext } from 'react';
import { useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import {
  AppBar,
  Toolbar,
  Typography,
  IconButton,
  Badge,
  Box,
  Button,
  Chip,
  Menu,
  MenuItem,
  Alert,
  Collapse,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
} from '@mui/material';
import {
  Menu as MenuIcon,
  Notifications as NotificationsIcon,
  Warning as WarningIcon,
  CrisisAlert as EmergencyIcon,
  Refresh as RefreshIcon,
  Brightness4 as DarkModeIcon,
  Brightness7 as LightModeIcon,
  Settings as SettingsIcon,
  AdminPanelSettings as AdminIcon,
  Lock as LockIcon,
} from '@mui/icons-material';
import { disasterAPI, type HealthStatus } from '../services/api';
import { ThemeModeContext } from '../App';
import { useAdmin } from '../contexts/AdminContext';

interface NavbarProps {
  onMenuClick: () => void;
}

const Navbar: React.FC<NavbarProps> = ({ onMenuClick }) => {
  const navigate = useNavigate();
  const { t } = useTranslation();
  const { mode: themeMode, toggleTheme } = useContext(ThemeModeContext);
  const { isAdmin, adminUsername, login, logout } = useAdmin();
  const [healthStatus, setHealthStatus] = useState<HealthStatus | null>(null);
  const [notificationAnchor, setNotificationAnchor] = useState<null | HTMLElement>(null);
  const [showSystemAlert, setShowSystemAlert] = useState(false);
  const [lastUpdate, setLastUpdate] = useState<Date>(new Date());
  
  // Admin login modal state
  const [adminLoginOpen, setAdminLoginOpen] = useState(false);
  const [adminCredentials, setAdminCredentials] = useState({ username: '', password: '' });
  const [loginError, setLoginError] = useState('');

  // Fetch health status
  const fetchHealthStatus = async () => {
    try {
      const status = await disasterAPI.getHealth();
      setHealthStatus(status);
      setLastUpdate(new Date());
      
      // Show alert if system is not healthy
      if (status.status !== 'healthy') {
        setShowSystemAlert(true);
      }
    } catch (error) {
      console.error('Failed to fetch health status:', error);
      setShowSystemAlert(true);
    }
  };

  // Auto-refresh health status
  useEffect(() => {
    fetchHealthStatus();
    const interval = setInterval(fetchHealthStatus, 30000); // Every 30 seconds
    return () => clearInterval(interval);
  }, []);

  const handleNotificationClick = (event: React.MouseEvent<HTMLElement>) => {
    setNotificationAnchor(event.currentTarget);
  };

  const handleNotificationClose = () => {
    setNotificationAnchor(null);
  };

  const handleAdminLogin = async () => {
    setLoginError('');
    
    // Check demo credentials first (fallback when backend is not available)
    if (adminCredentials.username === 'admin' && adminCredentials.password === 'Admin@123') {
      login('demo_token_12345', 'admin', 'admin@disaster.com');
      setAdminLoginOpen(false);
      setAdminCredentials({ username: '', password: '' });
      navigate('/admin');
      return;
    }
    
    // Try backend API
    try {
      const response = await fetch('http://localhost:8000/api/v1/admin/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(adminCredentials),
      });

      if (response.ok) {
        const data = await response.json();
        login(data.access_token, data.admin_username, data.admin_email || '');
        setAdminLoginOpen(false);
        setAdminCredentials({ username: '', password: '' });
        navigate('/admin');
      } else {
        setLoginError('Invalid username or password');
      }
    } catch (error) {
      // If backend is not available, only allow demo credentials
      setLoginError('Invalid username or password. Use demo credentials: admin / Admin@123');
    }
  };

  const handleAdminLogout = () => {
    logout();
    navigate('/');
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'healthy':
      case 'operational':
      case 'ready':
      case 'active':
        return 'success';
      case 'degraded':
        return 'warning';
      case 'down':
        return 'error';
      default:
        return 'default';
    }
  };

  const getNotificationCount = () => {
    let count = 0;
    if (healthStatus?.status !== 'healthy') count++;
    if (showSystemAlert) count++;
    return count;
  };

  return (
    <>
      <AppBar 
        position="fixed" 
        sx={{ 
          zIndex: (theme) => theme.zIndex.drawer + 1,
          background: 'linear-gradient(45deg, #1976d2 30%, #42a5f5 90%)',
        }}
      >
        <Toolbar>
          {/* Menu Button */}
          <IconButton
            color="inherit"
            aria-label="open menu"
            onClick={onMenuClick}
            edge="start"
            sx={{ mr: 2 }}
          >
            <MenuIcon />
          </IconButton>

          {/* Title */}
          <Typography 
            variant="h6" 
            component="div" 
            sx={{ 
              flexGrow: 1,
              fontWeight: 600,
              display: 'flex',
              alignItems: 'center',
              gap: 1,
              fontSize: { xs: '1rem', sm: '1.25rem', md: '1.5rem' },
              '& .MuiSvgIcon-root': {
                fontSize: { xs: '1.2rem', sm: '1.5rem', md: '1.8rem' }
              }
            }}
          >
            <EmergencyIcon />
            <Box 
              component="span"
              sx={{ 
                display: { xs: 'none', sm: 'inline' } // Hide title text on mobile
              }}
            >
              {t('app.title')}
            </Box>
            <Box 
              component="span"
              sx={{ 
                display: { xs: 'inline', sm: 'none' }, // Show short title on mobile
                fontSize: '0.9rem'
              }}
            >
              Disaster Alert
            </Box>
          </Typography>

          {/* Action Buttons Container */}
          <Box sx={{ 
            display: 'flex', 
            alignItems: 'center', 
            gap: { xs: 0.5, sm: 1 },
            ml: 'auto'
          }}>
            {/* Dark Mode Toggle */}
            <IconButton
              color="inherit"
              onClick={toggleTheme}
              title={`Switch to ${themeMode === 'light' ? 'dark' : 'light'} mode`}
              size={window.innerWidth < 600 ? 'small' : 'medium'}
              sx={{ 
                display: { xs: 'none', sm: 'flex' } // Hide on mobile
              }}
            >
              {themeMode === 'light' ? <DarkModeIcon /> : <LightModeIcon />}
            </IconButton>

            {/* Notifications */}
            <IconButton
              color="inherit"
              onClick={handleNotificationClick}
              title="Notifications"
              size={window.innerWidth < 600 ? 'small' : 'medium'}
            >
              <Badge badgeContent={getNotificationCount()} color="error">
                <NotificationsIcon />
              </Badge>
            </IconButton>

            {/* Settings Icon */}
            <IconButton
              color="inherit"
              onClick={() => navigate('/settings')}
              title="Settings"
              size={window.innerWidth < 600 ? 'small' : 'medium'}
            >
              <SettingsIcon />
            </IconButton>

            {/* Admin Login/Status */}
            {isAdmin ? (
              <Chip
                icon={<AdminIcon />}
                label={adminUsername || 'Admin'}
                color="success"
                variant="filled"
                onClick={() => navigate('/admin')}
                onDelete={handleAdminLogout}
                sx={{
                  ml: 1,
                  bgcolor: 'rgba(76, 175, 80, 0.3)',
                  color: 'white',
                  fontWeight: 600,
                  cursor: 'pointer',
                  '&:hover': {
                    bgcolor: 'rgba(76, 175, 80, 0.4)',
                  },
                  '& .MuiChip-deleteIcon': {
                    color: 'rgba(255,255,255,0.7)',
                    '&:hover': {
                      color: 'white',
                    }
                  }
                }}
              />
            ) : (
              <IconButton
                color="inherit"
                onClick={() => setAdminLoginOpen(true)}
                title="Admin Login"
                size="small"
                sx={{ 
                  ml: 0.5,
                  border: '1px solid rgba(255,255,255,0.3)',
                  '&:hover': {
                    bgcolor: 'rgba(255,255,255,0.1)',
                  }
                }}
              >
                <LockIcon fontSize="small" />
              </IconButton>
            )}
          </Box>
        </Toolbar>
      </AppBar>

      {/* Admin Login Modal */}
      <Dialog 
        open={adminLoginOpen} 
        onClose={() => {
          setAdminLoginOpen(false);
          setLoginError('');
          setAdminCredentials({ username: '', password: '' });
        }}
        maxWidth="xs"
        fullWidth
      >
        <DialogTitle sx={{ 
          background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
          color: 'white',
          display: 'flex',
          alignItems: 'center',
          gap: 1
        }}>
          <AdminIcon />
          Admin Login
        </DialogTitle>
        <DialogContent sx={{ mt: 2 }}>
          <TextField
            fullWidth
            label="Username"
            value={adminCredentials.username}
            onChange={(e) => setAdminCredentials({ ...adminCredentials, username: e.target.value })}
            margin="normal"
            autoFocus
            onKeyPress={(e) => e.key === 'Enter' && handleAdminLogin()}
          />
          <TextField
            fullWidth
            label="Password"
            type="password"
            value={adminCredentials.password}
            onChange={(e) => setAdminCredentials({ ...adminCredentials, password: e.target.value })}
            margin="normal"
            onKeyPress={(e) => e.key === 'Enter' && handleAdminLogin()}
          />
          {loginError && (
            <Alert severity="error" sx={{ mt: 2 }}>
              {loginError}
            </Alert>
          )}
          <Box sx={{ mt: 2, p: 2, bgcolor: 'action.hover', borderRadius: 1 }}>
            <Typography variant="caption" color="text.secondary" sx={{ display: 'block', mb: 0.5 }}>
              <strong>Demo Credentials:</strong>
            </Typography>
            <Typography variant="caption" color="text.secondary" sx={{ fontFamily: 'monospace' }}>
              Username: admin
            </Typography>
            <br />
            <Typography variant="caption" color="text.secondary" sx={{ fontFamily: 'monospace' }}>
              Password: Admin@123
            </Typography>
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setAdminLoginOpen(false)}>
            Cancel
          </Button>
          <Button 
            onClick={handleAdminLogin}
            variant="contained"
            sx={{
              background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
            }}
          >
            Login
          </Button>
        </DialogActions>
      </Dialog>

      {/* System Alert */}
      <Collapse in={showSystemAlert}>
        <Alert 
          severity="warning"
          sx={{ 
            position: 'fixed', 
            top: 64, 
            left: 0, 
            right: 0, 
            zIndex: 1300,
            borderRadius: 0
          }}
          action={
            <Button 
              color="inherit" 
              size="small" 
              onClick={() => setShowSystemAlert(false)}
            >
              DISMISS
            </Button>
          }
          icon={<WarningIcon />}
        >
          System health check detected issues. Please check system status and try refreshing.
        </Alert>
      </Collapse>

      {/* Notifications Menu */}
      <Menu
        anchorEl={notificationAnchor}
        open={Boolean(notificationAnchor)}
        onClose={handleNotificationClose}
        PaperProps={{
          sx: { width: 320, maxHeight: 400 }
        }}
      >
        <MenuItem>
          <Box sx={{ width: '100%' }}>
            <Typography variant="subtitle2" color="primary" gutterBottom>
              System Status
            </Typography>
            {healthStatus ? (
              <Box>
                <Typography variant="body2" gutterBottom>
                  Last updated: {lastUpdate.toLocaleTimeString()}
                </Typography>
                <Box sx={{ mt: 1 }}>
                  <Chip size="small" label={`API: ${healthStatus.services.api}`} color={getStatusColor(healthStatus.services.api) as any} sx={{ mr: 0.5, mb: 0.5 }} />
                  <Chip size="small" label={`AI Engine: ${healthStatus.services.prediction_engine}`} color={getStatusColor(healthStatus.services.prediction_engine) as any} sx={{ mr: 0.5, mb: 0.5 }} />
                  <Chip size="small" label={`Data: ${healthStatus.services.data_ingestion}`} color={getStatusColor(healthStatus.services.data_ingestion) as any} sx={{ mr: 0.5, mb: 0.5 }} />
                </Box>
              </Box>
            ) : (
              <Typography variant="body2" color="text.secondary">
                Checking system status...
              </Typography>
            )}
          </Box>
        </MenuItem>
        <MenuItem onClick={handleNotificationClose}>
          <Typography variant="body2" color="text.secondary">
            No active emergency alerts
          </Typography>
        </MenuItem>
      </Menu>
    </>
  );
};

export default Navbar;