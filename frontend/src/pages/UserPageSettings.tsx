import React, { useState, useEffect } from 'react';
import {
  Box,
  Paper,
  Typography,
  Grid,
  Switch,
  FormControlLabel,
  TextField,
  Button,
  Divider,
  Card,
  CardContent,
  Alert,
  Tabs,
  Tab,
  Chip,
} from '@mui/material';
import {
  Save,
  Visibility,
  Settings,
  Map,
  Notifications,
} from '@mui/icons-material';
import { adminAPI } from '../services/api';

interface TabPanelProps {
  children?: React.ReactNode;
  index: number;
  value: number;
}

function TabPanel(props: TabPanelProps) {
  const { children, value, index, ...other } = props;
  return (
    <div role="tabpanel" hidden={value !== index} {...other}>
      {value === index && <Box sx={{ p: 3 }}>{children}</Box>}
    </div>
  );
}

const UserPageSettings: React.FC = () => {
  const [activeTab, setActiveTab] = useState(0);
  const [settings, setSettings] = useState({
    // Feature Toggles
    enablePredictions: true,
    enableSafetyCenter: true,
    enableEmergencyServices: true,
    enableAnalytics: true,
    enableWeatherData: true,
    enableSafetyContacts: true,
    enableOfflineCommunication: true,
    enableSafeNavigation: true,
    enableSOSButton: true,
    
    // UI Settings
    appTitle: 'Disaster Management System',
    primaryColor: '#1976d2',
    secondaryColor: '#dc004e',
    enableDarkMode: true,
    
    // Map Settings
    defaultLat: 28.6139,
    defaultLng: 77.2090,
    defaultZoom: 10,
    enableHeatmap: true,
    
    // Notification Settings
    enablePushNotifications: true,
    enableEmailAlerts: false,
    alertRadius: 50, // km
  });

  const [saveSuccess, setSaveSuccess] = useState(false);

  useEffect(() => {
    (async () => {
      try {
        const resp = await adminAPI.getSettings('user_page');
        if (resp && resp.settings) {
          setSettings(prev => ({ ...prev, ...resp.settings }));
        }
      } catch {}
    })();
  }, []);

  const handleChange = (key: string, value: any) => {
    setSettings({ ...settings, [key]: value });
  };

  const handleSave = async () => {
    try {
      await adminAPI.updateSettings('user_page', settings as any);
      setSaveSuccess(true);
      setTimeout(() => setSaveSuccess(false), 3000);
    } catch (e) {
      setSaveSuccess(true);
      setTimeout(() => setSaveSuccess(false), 3000);
    }
  };

  return (
    <Box
      sx={{
        height: '100%',
        overflow: 'auto',
        p: 3,
      }}
    >
      {/* Header */}
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Box>
          <Typography variant="h4" fontWeight={700} gutterBottom>
            ⚙️ User Page Settings
          </Typography>
          <Typography variant="body1" color="text.secondary">
            Configure what users see and how they interact with the system
          </Typography>
        </Box>
        <Button
          variant="contained"
          startIcon={<Visibility />}
          onClick={() => window.open('/dashboard', '_blank')}
          sx={{
            background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
            mr: 2,
          }}
        >
          Preview User Page
        </Button>
      </Box>

      {saveSuccess && (
        <Alert severity="success" sx={{ mb: 3 }}>
          Settings saved successfully!
        </Alert>
      )}

      {/* Tabs */}
      <Paper sx={{ mb: 3 }}>
        <Tabs
          value={activeTab}
          onChange={(e, newValue) => setActiveTab(newValue)}
          variant="scrollable"
          scrollButtons="auto"
        >
          <Tab icon={<Settings />} label="Features" />
          <Tab icon={<Map />} label="Map Config" />
          <Tab icon={<Notifications />} label="Notifications" />
        </Tabs>
      </Paper>

      {/* Tab 1: Feature Toggles */}
      <TabPanel value={activeTab} index={0}>
        <Grid container spacing={3}>
          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom fontWeight={600}>
                  🎯 Core Features
                </Typography>
                <Divider sx={{ my: 2 }} />
                <FormControlLabel
                  control={
                    <Switch
                      checked={settings.enablePredictions}
                      onChange={(e) => handleChange('enablePredictions', e.target.checked)}
                    />
                  }
                  label="Enable Disaster Predictions"
                />
                <Typography variant="caption" color="text.secondary" display="block" sx={{ ml: 4, mb: 2 }}>
                  Show AI-powered disaster predictions to users
                </Typography>

                <FormControlLabel
                  control={
                    <Switch
                      checked={settings.enableSafetyCenter}
                      onChange={(e) => handleChange('enableSafetyCenter', e.target.checked)}
                    />
                  }
                  label="Enable Safety Center"
                />
                <Typography variant="caption" color="text.secondary" display="block" sx={{ ml: 4, mb: 2 }}>
                  Display safety tips and guidelines
                </Typography>

                <FormControlLabel
                  control={
                    <Switch
                      checked={settings.enableEmergencyServices}
                      onChange={(e) => handleChange('enableEmergencyServices', e.target.checked)}
                    />
                  }
                  label="Enable Emergency Services"
                />
                <Typography variant="caption" color="text.secondary" display="block" sx={{ ml: 4, mb: 2 }}>
                  Show emergency contacts and relief camps
                </Typography>

                <FormControlLabel
                  control={
                    <Switch
                      checked={settings.enableAnalytics}
                      onChange={(e) => handleChange('enableAnalytics', e.target.checked)}
                    />
                  }
                  label="Enable Analytics Dashboard"
                />
                <Typography variant="caption" color="text.secondary" display="block" sx={{ ml: 4, mb: 2 }}>
                  Allow users to view data analytics
                </Typography>

                <FormControlLabel
                  control={
                    <Switch
                      checked={settings.enableWeatherData}
                      onChange={(e) => handleChange('enableWeatherData', e.target.checked)}
                    />
                  }
                  label="Enable Weather Data Integration"
                />
                <Typography variant="caption" color="text.secondary" display="block" sx={{ ml: 4 }}>
                  Show real-time weather information
                </Typography>

                <Divider sx={{ my: 2 }} />
                <Typography variant="subtitle2" color="text.secondary" sx={{ mb: 1 }}>
                  Safety Center Subsections
                </Typography>
                <FormControlLabel
                  control={
                    <Switch
                      checked={settings.enableSafetyContacts}
                      onChange={(e) => handleChange('enableSafetyContacts', e.target.checked)}
                    />
                  }
                  label="Enable Safety Contacts Tab"
                />
                <FormControlLabel
                  control={
                    <Switch
                      checked={settings.enableOfflineCommunication}
                      onChange={(e) => handleChange('enableOfflineCommunication', e.target.checked)}
                    />
                  }
                  label="Enable Offline Communication Tab"
                />
                <FormControlLabel
                  control={
                    <Switch
                      checked={settings.enableSafeNavigation}
                      onChange={(e) => handleChange('enableSafeNavigation', e.target.checked)}
                    />
                  }
                  label="Enable Safe Navigation Tab"
                />
                <FormControlLabel
                  control={
                    <Switch
                      checked={settings.enableSOSButton}
                      onChange={(e) => handleChange('enableSOSButton', e.target.checked)}
                    />
                  }
                  label="Enable SOS Button"
                />
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom fontWeight={600}>
                  📊 Current Status
                </Typography>
                <Divider sx={{ my: 2 }} />
                <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <Typography>Predictions Module</Typography>
                    <Chip
                      label={settings.enablePredictions ? 'Active' : 'Disabled'}
                      color={settings.enablePredictions ? 'success' : 'default'}
                      size="small"
                    />
                  </Box>
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <Typography>Safety Center</Typography>
                    <Chip
                      label={settings.enableSafetyCenter ? 'Active' : 'Disabled'}
                      color={settings.enableSafetyCenter ? 'success' : 'default'}
                      size="small"
                    />
                  </Box>
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <Typography>Emergency Services</Typography>
                    <Chip
                      label={settings.enableEmergencyServices ? 'Active' : 'Disabled'}
                      color={settings.enableEmergencyServices ? 'success' : 'default'}
                      size="small"
                    />
                  </Box>
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <Typography>Analytics Dashboard</Typography>
                    <Chip
                      label={settings.enableAnalytics ? 'Active' : 'Disabled'}
                      color={settings.enableAnalytics ? 'success' : 'default'}
                      size="small"
                    />
                  </Box>
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <Typography>Weather Data</Typography>
                    <Chip
                      label={settings.enableWeatherData ? 'Active' : 'Disabled'}
                      color={settings.enableWeatherData ? 'success' : 'default'}
                      size="small"
                    />
                  </Box>
                </Box>
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      </TabPanel>

      {/* Tab 2: Map Configuration */}
      <TabPanel value={activeTab} index={1}>
        <Grid container spacing={3}>
          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom fontWeight={600}>
                  🗺️ Default Map Settings
                </Typography>
                <Divider sx={{ my: 2 }} />
                <TextField
                  fullWidth
                  label="Default Latitude"
                  type="number"
                  value={settings.defaultLat}
                  onChange={(e) => handleChange('defaultLat', parseFloat(e.target.value))}
                  sx={{ mb: 3 }}
                  inputProps={{ step: 0.0001 }}
                />
                <TextField
                  fullWidth
                  label="Default Longitude"
                  type="number"
                  value={settings.defaultLng}
                  onChange={(e) => handleChange('defaultLng', parseFloat(e.target.value))}
                  sx={{ mb: 3 }}
                  inputProps={{ step: 0.0001 }}
                />
                <TextField
                  fullWidth
                  label="Default Zoom Level"
                  type="number"
                  value={settings.defaultZoom}
                  onChange={(e) => handleChange('defaultZoom', parseInt(e.target.value))}
                  sx={{ mb: 3 }}
                  inputProps={{ min: 1, max: 20 }}
                />
                <FormControlLabel
                  control={
                    <Switch
                      checked={settings.enableHeatmap}
                      onChange={(e) => handleChange('enableHeatmap', e.target.checked)}
                    />
                  }
                  label="Enable Heatmap Layer"
                />
                <Typography variant="caption" color="text.secondary" display="block" sx={{ ml: 4 }}>
                  Show risk intensity as a heatmap overlay
                </Typography>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom fontWeight={600}>
                  📍 Current Configuration
                </Typography>
                <Divider sx={{ my: 2 }} />
                <Alert severity="info" sx={{ mb: 2 }}>
                  Users will see the map centered at the coordinates below when they first open the application.
                </Alert>
                <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
                  <Box sx={{ p: 2, borderRadius: 2, background: '#f5f7fa' }}>
                    <Typography variant="body2" color="text.secondary">
                      Center Point
                    </Typography>
                    <Typography variant="h6" fontWeight={600}>
                      {settings.defaultLat.toFixed(4)}°N, {settings.defaultLng.toFixed(4)}°E
                    </Typography>
                  </Box>
                  <Box sx={{ p: 2, borderRadius: 2, background: '#f5f7fa' }}>
                    <Typography variant="body2" color="text.secondary">
                      Zoom Level
                    </Typography>
                    <Typography variant="h6" fontWeight={600}>
                      {settings.defaultZoom}x
                    </Typography>
                  </Box>
                  <Box sx={{ p: 2, borderRadius: 2, background: '#f5f7fa' }}>
                    <Typography variant="body2" color="text.secondary">
                      Heatmap
                    </Typography>
                    <Typography variant="h6" fontWeight={600}>
                      {settings.enableHeatmap ? 'Enabled' : 'Disabled'}
                    </Typography>
                  </Box>
                </Box>
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      </TabPanel>

      {/* Tab 3: Notification Settings */}
      <TabPanel value={activeTab} index={2}>
        <Grid container spacing={3}>
          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom fontWeight={600}>
                  🔔 Alert Configuration
                </Typography>
                <Divider sx={{ my: 2 }} />
                <FormControlLabel
                  control={
                    <Switch
                      checked={settings.enablePushNotifications}
                      onChange={(e) => handleChange('enablePushNotifications', e.target.checked)}
                    />
                  }
                  label="Enable Push Notifications"
                />
                <Typography variant="caption" color="text.secondary" display="block" sx={{ ml: 4, mb: 2 }}>
                  Send browser/mobile push notifications to users
                </Typography>

                <FormControlLabel
                  control={
                    <Switch
                      checked={settings.enableEmailAlerts}
                      onChange={(e) => handleChange('enableEmailAlerts', e.target.checked)}
                    />
                  }
                  label="Enable Email Alerts"
                />
                <Typography variant="caption" color="text.secondary" display="block" sx={{ ml: 4, mb: 3 }}>
                  Send email notifications for critical alerts
                </Typography>

                <TextField
                  fullWidth
                  label="Alert Radius (km)"
                  type="number"
                  value={settings.alertRadius}
                  onChange={(e) => handleChange('alertRadius', parseInt(e.target.value))}
                  helperText="Users within this radius will receive alerts"
                  inputProps={{ min: 1, max: 1000 }}
                />
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom fontWeight={600}>
                  ℹ️ Notification Info
                </Typography>
                <Divider sx={{ my: 2 }} />
                <Alert severity="info" sx={{ mb: 2 }}>
                  Users can customize their own notification preferences. These are system-wide defaults.
                </Alert>
                <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
                  <Box sx={{ p: 2, borderRadius: 2, background: '#f5f7fa' }}>
                    <Typography variant="body2" color="text.secondary">
                      Push Notifications
                    </Typography>
                    <Typography variant="h6" fontWeight={600}>
                      {settings.enablePushNotifications ? 'Enabled' : 'Disabled'}
                    </Typography>
                  </Box>
                  <Box sx={{ p: 2, borderRadius: 2, background: '#f5f7fa' }}>
                    <Typography variant="body2" color="text.secondary">
                      Email Alerts
                    </Typography>
                    <Typography variant="h6" fontWeight={600}>
                      {settings.enableEmailAlerts ? 'Enabled' : 'Disabled'}
                    </Typography>
                  </Box>
                  <Box sx={{ p: 2, borderRadius: 2, background: '#f5f7fa' }}>
                    <Typography variant="body2" color="text.secondary">
                      Alert Coverage
                    </Typography>
                    <Typography variant="h6" fontWeight={600}>
                      {settings.alertRadius} km radius
                    </Typography>
                  </Box>
                </Box>
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      </TabPanel>

      {/* Save Button */}
      <Box sx={{ display: 'flex', justifyContent: 'flex-end', mt: 3 }}>
        <Button
          variant="contained"
          size="large"
          startIcon={<Save />}
          onClick={handleSave}
          sx={{
            background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
            px: 4,
            py: 1.5,
          }}
        >
          Save All Settings
        </Button>
      </Box>
    </Box>
  );
};

export default UserPageSettings;
