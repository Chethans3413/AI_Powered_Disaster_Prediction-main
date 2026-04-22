import React, { useState, useEffect, useMemo, createContext, lazy, Suspense } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import { Box, CircularProgress } from '@mui/material';
import { setupAxiosInterceptors } from './utils/errorHandler';

// Setup global axios interceptors once
setupAxiosInterceptors();

// Theme Context
export const ThemeModeContext = createContext({
  mode: 'light' as 'light' | 'dark',
  toggleTheme: () => {},
  setMode: (mode: 'light' | 'dark') => {},
});

// Components - Load immediately (small size)
import Navbar from './components/Navbar';
import Sidebar from './components/Sidebar';
import { AdminProvider } from './contexts/AdminContext';
import { GoogleMapsProvider } from './contexts/GoogleMapsContext';

// Pages - Lazy load for code splitting
const Dashboard = lazy(() => import('./pages/Dashboard'));
const ModernPredictionMap = lazy(() => import('./pages/ModernPredictionMap'));
const EmergencyServices = lazy(() => import('./pages/EmergencyServices'));
const ModernSettings = lazy(() => import('./pages/ModernSettings'));
const SafetyPage = lazy(() => import('./pages/SafetyPage'));
const SafetyDashboard = lazy(() => import('./pages/SafetyDashboard'));
const Predictions = lazy(() => import('./pages/PredictionsSimple'));
const AITrainingPanel = lazy(() => import('./pages/AITrainingPanel'));
const AgentDashboard = lazy(() => import('./pages/AgentDashboard'));
const DataAnalytics = lazy(() => import('./pages/DataAnalytics'));   // 📊 Analytics

// Admin Pages
const AdminLayout = lazy(() => import('./pages/AdminLayout'));
const AdminDashboardHome = lazy(() => import('./pages/AdminDashboardHome'));
const UserPageSettings = lazy(() => import('./pages/UserPageSettings'));
const UserPagePreview = lazy(() => import('./pages/UserPagePreview'));
const EmergencyResourcesManager = lazy(() => import('./pages/EmergencyResourcesManager'));
const UserInfoManagement = lazy(() => import('./pages/UserInfoManagement'));

// Loading component
const LoadingFallback = () => (
  <Box
    sx={{
      display: 'flex',
      justifyContent: 'center',
      alignItems: 'center',
      height: '100vh',
      width: '100%',
    }}
  >
    <CircularProgress size={60} />
  </Box>
);

// Create theme based on mode
const getTheme = (mode: 'light' | 'dark') => createTheme({
  palette: {
    mode,
    primary: {
      main: mode === 'dark' ? '#90caf9' : '#1976d2',
      light: mode === 'dark' ? '#b3d9ff' : '#42a5f5',
      dark: mode === 'dark' ? '#6ba6d6' : '#1565c0',
    },
    secondary: {
      main: mode === 'dark' ? '#f48fb1' : '#dc004e',
      light: mode === 'dark' ? '#ffc1e3' : '#ff5983',
      dark: mode === 'dark' ? '#bf5f82' : '#9a0036',
    },
    error: {
      main: mode === 'dark' ? '#f44336' : '#d32f2f',
      light: mode === 'dark' ? '#e57373' : '#ef5350',
      dark: mode === 'dark' ? '#d32f2f' : '#c62828',
    },
    warning: {
      main: mode === 'dark' ? '#ffa726' : '#ed6c02',
      light: mode === 'dark' ? '#ffb74d' : '#ff9800',
      dark: mode === 'dark' ? '#f57c00' : '#e65100',
    },
    success: {
      main: mode === 'dark' ? '#66bb6a' : '#2e7d32',
      light: mode === 'dark' ? '#81c784' : '#4caf50',
      dark: mode === 'dark' ? '#388e3c' : '#1b5e20',
    },
    info: {
      main: mode === 'dark' ? '#29b6f6' : '#0288d1',
      light: mode === 'dark' ? '#4fc3f7' : '#03a9f4',
      dark: mode === 'dark' ? '#0277bd' : '#01579b',
    },
    background: {
      default: mode === 'dark' ? '#0a1929' : '#f5f7fa',
      paper: mode === 'dark' ? '#132f4c' : '#ffffff',
    },
    text: {
      primary: mode === 'dark' ? '#e3f2fd' : '#1a2027',
      secondary: mode === 'dark' ? '#b2bac2' : '#3e5060',
    },
    divider: mode === 'dark' ? 'rgba(194, 224, 255, 0.08)' : 'rgba(0, 0, 0, 0.12)',
  },
  typography: {
    fontFamily: 'Roboto, Arial, sans-serif',
    h4: {
      fontWeight: 600,
    },
    h5: {
      fontWeight: 500,
    },
    h6: {
      fontWeight: 500,
    },
  },
  components: {
    MuiAppBar: {
      styleOverrides: {
        root: {
          boxShadow: mode === 'dark' 
            ? '0 4px 20px rgba(0,0,0,0.8)' 
            : '0 2px 8px rgba(0,0,0,0.1)',
          backdropFilter: mode === 'dark' ? 'blur(20px)' : 'blur(10px)',
          background: mode === 'dark'
            ? 'linear-gradient(135deg, #1a237e 0%, #0d47a1 100%)'
            : 'linear-gradient(45deg, #1976d2 30%, #42a5f5 90%)',
        },
      },
    },
    MuiCard: {
      styleOverrides: {
        root: {
          boxShadow: mode === 'dark' 
            ? '0 8px 32px rgba(0,0,0,0.6)' 
            : '0 4px 12px rgba(0,0,0,0.08)',
          borderRadius: 16,
          background: mode === 'dark' 
            ? 'linear-gradient(135deg, rgba(19, 47, 76, 0.95) 0%, rgba(19, 47, 76, 0.9) 100%)' 
            : '#ffffff',
          backdropFilter: mode === 'dark' ? 'blur(20px)' : 'none',
          border: mode === 'dark' 
            ? '1px solid rgba(144, 202, 249, 0.15)' 
            : '1px solid rgba(0, 0, 0, 0.05)',
          transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
          '&:hover': {
            boxShadow: mode === 'dark'
              ? '0 12px 40px rgba(0,0,0,0.7)'
              : '0 6px 16px rgba(0,0,0,0.12)',
            transform: 'translateY(-2px)',
          },
        },
      },
    },
    MuiPaper: {
      styleOverrides: {
        root: {
          backgroundImage: 'none',
          background: mode === 'dark' 
            ? 'rgba(19, 47, 76, 0.92)' 
            : '#ffffff',
          backdropFilter: mode === 'dark' ? 'blur(20px)' : 'none',
          border: mode === 'dark' 
            ? '1px solid rgba(144, 202, 249, 0.12)' 
            : 'none',
          boxShadow: mode === 'dark'
            ? '0 4px 24px rgba(0,0,0,0.5)'
            : '0 2px 8px rgba(0,0,0,0.08)',
        },
      },
    },
    MuiButton: {
      styleOverrides: {
        root: {
          borderRadius: 10,
          textTransform: 'none',
          fontWeight: 600,
          padding: '10px 24px',
          transition: 'all 0.2s ease-in-out',
        },
        contained: {
          boxShadow: mode === 'dark' 
            ? '0 4px 14px rgba(144, 202, 249, 0.4)' 
            : '0 3px 10px rgba(25, 118, 210, 0.2)',
          '&:hover': {
            boxShadow: mode === 'dark' 
              ? '0 6px 20px rgba(144, 202, 249, 0.5)' 
              : '0 5px 15px rgba(25, 118, 210, 0.3)',
            transform: 'translateY(-2px)',
          },
        },
        outlined: {
          borderWidth: 2,
          '&:hover': {
            borderWidth: 2,
            transform: 'translateY(-2px)',
            boxShadow: mode === 'dark'
              ? '0 4px 12px rgba(144, 202, 249, 0.2)'
              : '0 2px 8px rgba(25, 118, 210, 0.15)',
          },
        },
      },
    },
    MuiTab: {
      styleOverrides: {
        root: {
          textTransform: 'none',
          fontWeight: 500,
          fontSize: '0.95rem',
          minHeight: 64,
          transition: 'all 0.2s ease',
          '&.Mui-selected': {
            background: mode === 'dark' 
              ? 'rgba(144, 202, 249, 0.2)' 
              : 'rgba(25, 118, 210, 0.08)',
            borderRadius: '8px 8px 0 0',
            backdropFilter: mode === 'dark' ? 'blur(10px)' : 'none',
            color: mode === 'dark' ? '#90caf9' : '#1976d2',
            fontWeight: 600,
          },
        },
      },
    },
    MuiTabs: {
      styleOverrides: {
        root: {
          '& .MuiTabs-indicator': {
            height: 3,
            borderRadius: '3px 3px 0 0',
            background: mode === 'dark'
              ? 'linear-gradient(90deg, #90caf9 0%, #64b5f6 100%)'
              : 'linear-gradient(90deg, #1976d2 0%, #42a5f5 100%)',
          },
        },
      },
    },
    MuiChip: {
      styleOverrides: {
        root: {
          fontWeight: 500,
          borderRadius: 8,
        },
        filled: {
          background: mode === 'dark'
            ? 'rgba(144, 202, 249, 0.2)'
            : 'rgba(25, 118, 210, 0.1)',
        },
      },
    },
    MuiTextField: {
      styleOverrides: {
        root: {
          '& .MuiOutlinedInput-root': {
            background: mode === 'dark'
              ? 'rgba(19, 47, 76, 0.4)'
              : 'rgba(255, 255, 255, 0.9)',
            '&:hover': {
              background: mode === 'dark'
                ? 'rgba(19, 47, 76, 0.6)'
                : 'rgba(255, 255, 255, 1)',
            },
          },
        },
      },
    },
  },
});

const App: React.FC = () => {
  const [themeMode, setThemeMode] = useState<'light' | 'dark'>(() => {
    // Load theme from localStorage or default to light
    const savedTheme = localStorage.getItem('theme');
    return (savedTheme === 'dark' || savedTheme === 'light') ? savedTheme : 'light';
  });
  
  // Responsive sidebar - open on desktop, closed on mobile
  const [sidebarOpen, setSidebarOpen] = useState(() => {
    return window.innerWidth >= 900; // Open by default on desktop
  });

  // Save theme to localStorage when it changes
  useEffect(() => {
    localStorage.setItem('theme', themeMode);
  }, [themeMode]);

  // Handle responsive sidebar on window resize
  useEffect(() => {
    const handleResize = () => {
      if (window.innerWidth >= 900) {
        setSidebarOpen(true); // Auto-open on desktop
      } else {
        setSidebarOpen(false); // Auto-close on mobile
      }
    };

    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  // Memoize theme object
  const theme = useMemo(() => getTheme(themeMode), [themeMode]);

  const handleSidebarToggle = () => {
    setSidebarOpen(!sidebarOpen);
  };

  const toggleTheme = () => {
    setThemeMode(prev => prev === 'light' ? 'dark' : 'light');
  };

  const themeModeValue = {
    mode: themeMode,
    toggleTheme,
    setMode: setThemeMode,
  };

  return (
    <ThemeModeContext.Provider value={themeModeValue}>
    <AdminProvider>
    <GoogleMapsProvider>
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Router future={{ v7_startTransition: true, v7_relativeSplatPath: true }}>
        <Suspense fallback={<LoadingFallback />}>
          <Routes>
            {/* Admin Routes - Completely separate interface with AdminLayout */}
            <Route path="/admin/*" element={<AdminLayout />}>
              <Route index element={<Navigate to="/admin/dashboard" replace />} />
              <Route path="dashboard" element={<AdminDashboardHome />} />
              <Route path="user-settings" element={<UserPageSettings />} />
              <Route path="preview" element={<UserPagePreview />} />
              <Route path="emergency-resources" element={<EmergencyResourcesManager />} />
              <Route path="user-info" element={<UserInfoManagement />} />
              <Route path="ai-training" element={<AITrainingPanel />} />
              <Route path="agents" element={<AgentDashboard />} />
              <Route path="analytics" element={<DataAnalytics />} />   {/* 📊 Analytics */}
            </Route>

            {/* Backward compatibility - redirect old admin route */}
            <Route path="/admin-dashboard" element={<Navigate to="/admin/dashboard" replace />} />
            
            {/* User Routes - Main App with Layout */}
            <Route path="/*" element={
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
                    pt: '64px', // Fixed navbar height
                    pl: { 
                      xs: 0, // Mobile: sidebar overlays, no padding
                      sm: 0, // Tablet: sidebar overlays, no padding
                      md: sidebarOpen ? '240px' : 0 // Desktop: sidebar pushes content
                    },
                    transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
                    height: '100vh',
                    overflow: 'auto',
                    width: '100%',
                    minHeight: 0, // Allow flex shrinking
                    display: 'flex',
                    flexDirection: 'column',
                  }}
                >
                  <Box sx={{ 
                    flexGrow: 1, 
                    width: '100%', 
                    maxWidth: '100%',
                    overflow: 'auto',
                    minHeight: 0,
                  }}>
                    <Routes>
                      <Route path="/" element={<SafetyDashboard />} />
                      <Route path="/home" element={<SafetyDashboard />} />
                      <Route path="/dashboard" element={<Dashboard />} />
                      <Route path="/safety-dashboard" element={<SafetyDashboard />} />
                      <Route path="/map" element={<ModernPredictionMap />} />
                      <Route path="/emergency" element={<EmergencyServices />} />
                      <Route path="/safety" element={<SafetyPage />} />
                      <Route path="/analytics" element={<Navigate to="/predictions" replace />} />
                      <Route path="/predictions" element={<Predictions />} />
                      <Route path="/settings" element={<ModernSettings />} />
                    </Routes>
                  </Box>
                </Box>
              </Box>
            } />
          </Routes>
        </Suspense>
      </Router>
    </ThemeProvider>
    </GoogleMapsProvider>
    </AdminProvider>
    </ThemeModeContext.Provider>
  );
};

export default App;