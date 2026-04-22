import React from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import {
  Drawer,
  List,
  ListItem,
  ListItemButton,
  ListItemIcon,
  ListItemText,
  Divider,
  Box,
  Typography,
  useTheme,
  useMediaQuery,
} from '@mui/material';
import {
  Dashboard as DashboardIcon,
  Map as MapIcon,
  CrisisAlert as EmergencyIcon,
  Analytics as AnalyticsIcon,
  Thermostat as WeatherIcon,
  Tsunami as FloodIcon,
  LocalFireDepartment as FireIcon,
  Air as WindIcon,
  Shield as ShieldIcon,
  TrendingUp as PredictionsIcon,
} from '@mui/icons-material';

interface SidebarProps {
  open: boolean;
  onClose: () => void;
}

const getMenuItems = (t: any) => [
  {
    text: t('nav.safetyCenter'),
    icon: <ShieldIcon />,
    path: '/safety-dashboard',
    description: t('nav.liveAlerts')
  },
  {
    text: t('nav.dashboard'),
    icon: <DashboardIcon />,
    path: '/dashboard',
    description: t('nav.overview')
  },
  {
    text: 'Predictions',
    icon: <PredictionsIcon />,
    path: '/predictions',
    description: 'AI-powered forecasts'
  },
  {
    text: t('nav.predictionMap'),
    icon: <MapIcon />,
    path: '/map',
    description: t('nav.interactive')
  },
  {
    text: t('nav.emergencyServices'),
    icon: <EmergencyIcon />,
    path: '/emergency',
    description: t('nav.shelters')
  },
];

const getQuickActions = (navigate: any) => [
  {
    text: 'Weather Data',
    icon: <WeatherIcon />,
    color: '#2196f3',
    onClick: () => navigate('/predictions?action=all') // Run all predictions
  },
  {
    text: 'Flood Risk',
    icon: <FloodIcon />,
    color: '#03a9f4',
    onClick: () => navigate('/predictions?action=flood') // Flood-specific prediction
  },
  {
    text: 'Fire Risk',
    icon: <FireIcon />,
    color: '#ff5722',
    onClick: () => navigate('/predictions?action=fire') // Fire-specific prediction
  },
  {
    text: 'Wind Patterns',
    icon: <WindIcon />,
    color: '#607d8b',
    onClick: () => navigate('/map') // Navigate to map for wind/weather layers
  },
];

const Sidebar: React.FC<SidebarProps> = ({ open, onClose }) => {
  const { t } = useTranslation();
  const navigate = useNavigate();
  const location = useLocation();
  const theme = useTheme();
  const isMobile = useMediaQuery(theme.breakpoints.down('md')); // Changed from 'sm' to 'md' for better responsiveness
  const menuItems = getMenuItems(t);
  const quickActions = getQuickActions(navigate);

  const handleNavigation = (path: string) => {
    navigate(path);
    // Auto-close sidebar on mobile/tablet after navigation
    if (isMobile) {
      onClose();
    }
  };

  const drawerContent = (
    <Box sx={{ width: 240, height: '100%', pt: 1 }}>
      {/* Main Navigation */}
      <List>
        {menuItems.map((item) => (
          <ListItem key={item.text} disablePadding>
            <ListItemButton
              selected={location.pathname === item.path}
              onClick={() => handleNavigation(item.path)}
              sx={{
                mx: 1,
                borderRadius: 2,
                mb: 0.5,
                transition: 'all 0.2s ease-in-out',
                '&.Mui-selected': {
                  bgcolor: (theme) => theme.palette.mode === 'dark'
                    ? 'rgba(144, 202, 249, 0.2)'
                    : 'primary.main',
                  color: (theme) => theme.palette.mode === 'dark'
                    ? '#90caf9'
                    : 'white',
                  boxShadow: (theme) => theme.palette.mode === 'dark'
                    ? '0 4px 12px rgba(144, 202, 249, 0.3)'
                    : '0 4px 12px rgba(25, 118, 210, 0.3)',
                  '&:hover': {
                    bgcolor: (theme) => theme.palette.mode === 'dark'
                      ? 'rgba(144, 202, 249, 0.3)'
                      : 'primary.dark',
                    transform: 'translateX(4px)',
                  },
                  '& .MuiListItemIcon-root': {
                    color: (theme) => theme.palette.mode === 'dark'
                      ? '#90caf9'
                      : 'white',
                  },
                },
                '&:hover': {
                  bgcolor: (theme) => theme.palette.mode === 'dark'
                    ? 'rgba(144, 202, 249, 0.08)'
                    : 'rgba(25, 118, 210, 0.08)',
                  transform: 'translateX(4px)',
                },
              }}
            >
              <ListItemIcon
                sx={{
                  color: location.pathname === item.path 
                    ? (theme) => theme.palette.mode === 'dark' ? '#90caf9' : 'white'
                    : 'primary.main',
                  minWidth: 40,
                  transition: 'all 0.2s ease-in-out',
                }}
              >
                {item.icon}
              </ListItemIcon>
              <ListItemText
                primary={item.text}
                secondary={item.description}
                primaryTypographyProps={{
                  fontWeight: location.pathname === item.path ? 600 : 400,
                  fontSize: '0.875rem',
                }}
                secondaryTypographyProps={{
                  fontSize: '0.75rem',
                  color: location.pathname === item.path 
                    ? (theme) => theme.palette.mode === 'dark' 
                      ? 'rgba(144, 202, 249, 0.7)' 
                      : 'rgba(255,255,255,0.7)'
                    : 'text.secondary',
                }}
              />
            </ListItemButton>
          </ListItem>
        ))}
      </List>

      <Divider sx={{ my: 2 }} />

      {/* Quick Actions */}
      <Box sx={{ px: 2, mb: 2 }}>
        <Typography 
          variant="overline" 
          color="text.secondary" 
          sx={{ fontWeight: 600, fontSize: '0.75rem' }}
        >
          Quick Actions
        </Typography>
      </Box>

      <List dense>
        {quickActions.map((action) => (
          <ListItem key={action.text} disablePadding>
            <ListItemButton
              onClick={() => {
                action.onClick();
                if (isMobile) {
                  onClose();
                }
              }}
              sx={{
                mx: 1,
                borderRadius: 2,
                mb: 0.5,
                transition: 'all 0.2s ease-in-out',
                '&:hover': {
                  bgcolor: (theme) => theme.palette.mode === 'dark'
                    ? 'rgba(144, 202, 249, 0.08)'
                    : 'rgba(25, 118, 210, 0.05)',
                  transform: 'translateX(4px)',
                },
              }}
            >
              <ListItemIcon sx={{ color: action.color, minWidth: 36, transition: 'all 0.2s' }}>
                {action.icon}
              </ListItemIcon>
              <ListItemText
                primary={action.text}
                primaryTypographyProps={{
                  fontSize: '0.8rem',
                }}
              />
            </ListItemButton>
          </ListItem>
        ))}
      </List>

      {/* Footer */}
      <Box
        sx={{
          position: 'absolute',
          bottom: 16,
          left: 16,
          right: 16,
          textAlign: 'center',
        }}
      >
        <Typography variant="caption" color="text.secondary">
          AI Disaster Prediction v1.0
        </Typography>
        <Box sx={{ mt: 0.5 }}>
          <Typography variant="caption" color="primary.main" sx={{ fontWeight: 500 }}>
            ⚛️ Powered by Atomic.ai
          </Typography>
        </Box>
      </Box>
    </Box>
  );

  return (
    <Drawer
      variant={isMobile ? 'temporary' : 'persistent'}
      anchor="left"
      open={open}
      onClose={onClose}
      ModalProps={{
        keepMounted: true, // Better mobile performance
      }}
      sx={{
        '& .MuiDrawer-paper': {
          boxSizing: 'border-box',
          width: 240,
          top: 64, // Account for navbar height
          height: 'calc(100% - 64px)',
          border: 'none',
          boxShadow: (theme) => isMobile 
            ? theme.palette.mode === 'dark' 
              ? '0 8px 32px rgba(0,0,0,0.8)' 
              : '0 8px 32px rgba(0,0,0,0.3)'
            : theme.palette.mode === 'dark'
              ? '2px 0 12px rgba(0,0,0,0.5)'
              : '2px 0 8px rgba(0,0,0,0.1)',
          background: (theme) => theme.palette.mode === 'dark'
            ? 'rgba(19, 47, 76, 0.95)'
            : '#ffffff',
          backdropFilter: 'blur(20px)',
          borderRight: (theme) => theme.palette.mode === 'dark'
            ? '1px solid rgba(144, 202, 249, 0.12)'
            : '1px solid rgba(0, 0, 0, 0.08)',
          transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
        },
      }}
    >
      {drawerContent}
    </Drawer>
  );
};

export default Sidebar;