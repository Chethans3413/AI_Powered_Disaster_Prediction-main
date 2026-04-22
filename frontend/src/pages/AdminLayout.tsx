import React, { useState, useEffect, useContext } from 'react';
import { useNavigate, Outlet, useLocation } from 'react-router-dom';
import {
  Box,
  AppBar,
  Toolbar,
  Typography,
  IconButton,
  Drawer,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  ListItemButton,
  Divider,
  Avatar,
  Button,
  Tooltip,
  Badge,
  Menu,
  MenuItem,
  useTheme,
} from '@mui/material';
import {
  Menu as MenuIcon,
  Dashboard,
  Settings,
  People,
  CloudUpload,
  ExitToApp,
  Notifications,
  AccountCircle,
  LocalHospital,
  School,
  Visibility,
  BarChart,
  Brightness4,
  Brightness7,
  SmartToy as AgentIcon,
} from '@mui/icons-material';
import { useAdmin } from '../contexts/AdminContext';
import { ThemeModeContext } from '../App';

interface AdminLayoutProps {
  children?: React.ReactNode;
}

const AdminLayout: React.FC<AdminLayoutProps> = ({ children }) => {
  const navigate = useNavigate();
  const theme = useTheme();
  const location = useLocation();
  const { mode, toggleTheme } = useContext(ThemeModeContext);
  const { isAdmin, logout, adminUsername } = useAdmin();
  const [drawerOpen, setDrawerOpen] = useState(true);
  const [anchorEl, setAnchorEl] = useState<null | HTMLElement>(null);

  useEffect(() => {
    const hasToken = !!localStorage.getItem('admin_token');
    const onTrainingPage = location.pathname.startsWith('/admin/ai-training');
    if (!isAdmin && !hasToken && !onTrainingPage) {
      navigate('/');
    }
  }, [isAdmin, navigate, location.pathname]);

  const handleLogout = () => {
    logout();
    navigate('/');
  };

  const handleProfileMenuOpen = (event: React.MouseEvent<HTMLElement>) => {
    setAnchorEl(event.currentTarget);
  };

  const handleProfileMenuClose = () => {
    setAnchorEl(null);
  };

  const menuItems = [
    { text: 'Dashboard', icon: <Dashboard />, path: '/admin/dashboard', color: '#667eea' },
    { text: 'User Page Settings', icon: <Settings />, path: '/admin/user-settings', color: '#f093fb' },
    { text: 'Emergency Resources', icon: <LocalHospital />, path: '/admin/emergency-resources', color: '#43e97b' },
    { text: 'User Info Management', icon: <People />, path: '/admin/user-info', color: '#fa709a' },
    { text: 'AI Training', icon: <School />, path: '/admin/ai-training', color: '#30cfd0' },
    { text: 'AI Agents', icon: <AgentIcon />, path: '/admin/agents', color: '#a855f7' },  // 🤖 NEW
    { text: 'Preview User Page', icon: <Visibility />, path: '/admin/preview', color: '#a8edea' },
    { text: 'Analytics', icon: <BarChart />, path: '/admin/analytics', color: '#fbc2eb' },
  ];

  return (
    <Box sx={{ display: 'flex', height: '100vh', overflow: 'hidden' }}>
      {/* Top AppBar - Match User Interface Theme */}
      <AppBar
        position="fixed"
        sx={{
          zIndex: (theme) => theme.zIndex.drawer + 1,
          boxShadow: mode === 'dark' 
            ? '0 4px 20px rgba(0,0,0,0.8)' 
            : '0 2px 8px rgba(0,0,0,0.1)',
          backdropFilter: mode === 'dark' ? 'blur(20px)' : 'blur(10px)',
          background: mode === 'dark'
            ? 'linear-gradient(135deg, #1a237e 0%, #0d47a1 100%)'
            : 'linear-gradient(45deg, #1976d2 30%, #42a5f5 90%)',
        }}
      >
        <Toolbar>
          <IconButton
            color="inherit"
            edge="start"
            onClick={() => setDrawerOpen(!drawerOpen)}
            sx={{ mr: 2 }}
          >
            <MenuIcon />
          </IconButton>
          
          <Typography variant="h6" noWrap component="div" sx={{ flexGrow: 1, fontWeight: 700 }}>
            🛡️ Admin Control Panel
          </Typography>

          {/* Theme Toggle Button */}
          <Tooltip title={mode === 'dark' ? 'Switch to Light Mode' : 'Switch to Dark Mode'}>
            <IconButton color="inherit" onClick={toggleTheme} sx={{ mr: 1 }}>
              {mode === 'dark' ? <Brightness7 /> : <Brightness4 />}
            </IconButton>
          </Tooltip>

          <Tooltip title="Notifications">
            <IconButton color="inherit" sx={{ mr: 1 }}>
              <Badge badgeContent={3} color="error">
                <Notifications />
              </Badge>
            </IconButton>
          </Tooltip>

          <Tooltip title="Account">
            <IconButton color="inherit" onClick={handleProfileMenuOpen}>
              <AccountCircle />
            </IconButton>
          </Tooltip>

          <Menu
            anchorEl={anchorEl}
            open={Boolean(anchorEl)}
            onClose={handleProfileMenuClose}
          >
            <MenuItem disabled>
              <Typography variant="body2" color="text.secondary">
                Signed in as: {adminUsername || 'Admin'}
              </Typography>
            </MenuItem>
            <Divider />
            <MenuItem onClick={() => { navigate('/admin/profile'); handleProfileMenuClose(); }}>
              <AccountCircle sx={{ mr: 1 }} /> Profile
            </MenuItem>
            <MenuItem onClick={() => { navigate('/admin/settings'); handleProfileMenuClose(); }}>
              <Settings sx={{ mr: 1 }} /> Settings
            </MenuItem>
            <Divider />
            <MenuItem onClick={handleLogout}>
              <ExitToApp sx={{ mr: 1 }} /> Logout
            </MenuItem>
          </Menu>
        </Toolbar>
      </AppBar>

      {/* Sidebar Drawer - Match Theme */}
      <Drawer
        variant="persistent"
        open={drawerOpen}
        sx={{
          width: 280,
          flexShrink: 0,
          '& .MuiDrawer-paper': {
            width: 280,
            boxSizing: 'border-box',
            background: mode === 'dark'
              ? 'linear-gradient(180deg, #1a1a2e 0%, #16213e 100%)'
              : 'linear-gradient(180deg, #ffffff 0%, #f5f7fa 100%)',
            color: mode === 'dark' ? 'white' : theme.palette.text.primary,
            borderRight: mode === 'dark' 
              ? '1px solid rgba(255,255,255,0.1)' 
              : '1px solid rgba(0,0,0,0.12)',
            boxShadow: mode === 'dark' 
              ? '4px 0 20px rgba(0,0,0,0.5)' 
              : '2px 0 8px rgba(0,0,0,0.1)',
          },
        }}
      >
        <Toolbar />
        <Box sx={{ overflow: 'auto', mt: 2 }}>
          {/* Admin Profile Card */}
          <Box sx={{ px: 2, py: 3, textAlign: 'center' }}>
            <Avatar
              sx={{
                width: 80,
                height: 80,
                margin: '0 auto',
                background: mode === 'dark'
                  ? 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)'
                  : 'linear-gradient(135deg, #1976d2 0%, #42a5f5 100%)',
                fontSize: 32,
                fontWeight: 700,
              }}
            >
              {(adminUsername || 'A')[0].toUpperCase()}
            </Avatar>
            <Typography variant="h6" sx={{ mt: 2, fontWeight: 700 }}>
              {adminUsername || 'Admin'}
            </Typography>
            <Typography 
              variant="body2" 
              sx={{ 
                color: mode === 'dark' 
                  ? 'rgba(255,255,255,0.7)' 
                  : 'rgba(0,0,0,0.6)' 
              }}
            >
              System Administrator
            </Typography>
          </Box>

          <Divider 
            sx={{ 
              borderColor: mode === 'dark' 
                ? 'rgba(255,255,255,0.1)' 
                : 'rgba(0,0,0,0.12)', 
              mb: 2 
            }} 
          />

          {/* Navigation Menu */}
          <List>
            {menuItems.map((item, index) => (
              <ListItem key={index} disablePadding>
                <ListItemButton
                  onClick={() => navigate(item.path)}
                  sx={{
                    py: 1.5,
                    '&:hover': {
                      background: mode === 'dark'
                        ? 'rgba(255,255,255,0.1)'
                        : 'rgba(25, 118, 210, 0.08)',
                      borderLeft: `4px solid ${item.color}`,
                    },
                  }}
                >
                  <ListItemIcon sx={{ color: item.color, minWidth: 40 }}>
                    {item.icon}
                  </ListItemIcon>
                  <ListItemText
                    primary={item.text}
                    primaryTypographyProps={{
                      fontSize: 14,
                      fontWeight: 500,
                    }}
                  />
                </ListItemButton>
              </ListItem>
            ))}
          </List>

          <Divider 
            sx={{ 
              borderColor: mode === 'dark' 
                ? 'rgba(255,255,255,0.1)' 
                : 'rgba(0,0,0,0.12)', 
              my: 2 
            }} 
          />

          {/* Logout Button */}
          <Box sx={{ px: 2, pb: 2 }}>
            <Button
              fullWidth
              variant="outlined"
              startIcon={<ExitToApp />}
              onClick={handleLogout}
              sx={{
                color: mode === 'dark' ? 'white' : theme.palette.primary.main,
                borderColor: mode === 'dark' 
                  ? 'rgba(255,255,255,0.3)' 
                  : theme.palette.primary.main,
                '&:hover': {
                  borderColor: '#ff4757',
                  background: 'rgba(255,71,87,0.1)',
                  color: '#ff4757',
                },
              }}
            >
              Logout
            </Button>
          </Box>
        </Box>
      </Drawer>

      {/* Main Content Area - NO SCROLLING */}
      <Box
        component="main"
        sx={{
          flexGrow: 1,
          height: '100vh',
          overflowY: 'auto', // Single main vertical scroll
          overflowX: 'hidden',
          ml: drawerOpen ? 0 : 0,
          transition: 'margin 0.3s',
        }}
      >
        <Toolbar />
        {/* Content container - child components handle their own scrolling */}
        <Box
          sx={{
            minHeight: 'calc(100vh - 64px)',
            overflow: 'visible', // Parent doesn't scroll
            background: theme.palette.background.default,
          }}
        >
          {children || <Outlet />}
        </Box>
      </Box>
    </Box>
  );
};

export default AdminLayout;
