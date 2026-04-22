import React, { useState, useEffect, useContext } from 'react';
import { ThemeModeContext } from '../App';
import { useTranslation } from 'react-i18next';
import {
  Container,
  Typography,
  Paper,
  Box,
  Grid,
  Card,
  CardContent,
  CardHeader,
  Switch,
  FormControlLabel,
  Slider,
  TextField,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  Button,
  Divider,
  Alert,
  Tabs,
  Tab,
  List,
  ListItem,
  ListItemText,
  ListItemSecondaryAction,
  ListItemIcon,
  Chip,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  RadioGroup,
  Radio,
  FormLabel,
  Checkbox,
  Snackbar,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
} from '@mui/material';
import {
  Notifications as NotificationsIcon,
  Map as MapIcon,
  Security as SecurityIcon,
  Palette as ThemeIcon,
  Language as LanguageIcon,
  Storage as DataIcon,
  ExpandMore as ExpandMoreIcon,
  Save as SaveIcon,
  Restore as RestoreIcon,
  LocationOn as LocationIcon,
  Send as SendIcon,
  Email as EmailIcon,
  Sms as SmsIcon,
  CheckCircle as CheckCircleIcon,
  Error as ErrorIcon,
} from '@mui/icons-material';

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

interface UserSettings {
  notifications: {
    enabled: boolean;
    emailAlerts: boolean;
    pushNotifications: boolean;
    smsAlerts: boolean;
    severityThreshold: string;
    quietHours: {
      enabled: boolean;
      start: string;
      end: string;
    };
  };
  map: {
    defaultZoom: number;
    showHeatmap: boolean;
    showMarkers: boolean;
    autoRefresh: boolean;
    refreshInterval: number;
    defaultLayer: string;
    showLegend: boolean;
  };
  predictions: {
    confidenceThreshold: number;
    autoPredict: boolean;
    predictionRadius: number;
    historicalDataDays: number;
  };
  privacy: {
    locationSharing: boolean;
    dataCollection: boolean;
    analyticsOptIn: boolean;
    anonymizeData: boolean;
  };
  display: {
    theme: string;
    language: string;
    dateFormat: string;
    timeFormat: string;
    units: string;
  };
}

const defaultSettings: UserSettings = {
  notifications: {
    enabled: true,
    emailAlerts: true,
    pushNotifications: true,
    smsAlerts: false,
    severityThreshold: 'medium',
    quietHours: {
      enabled: false,
      start: '22:00',
      end: '07:00',
    },
  },
  map: {
    defaultZoom: 10,
    showHeatmap: true,
    showMarkers: true,
    autoRefresh: true,
    refreshInterval: 30,
    defaultLayer: 'All Disasters',
    showLegend: true,
  },
  predictions: {
    confidenceThreshold: 70,
    autoPredict: true,
    predictionRadius: 50,
    historicalDataDays: 30,
  },
  privacy: {
    locationSharing: true,
    dataCollection: true,
    analyticsOptIn: true,
    anonymizeData: true,
  },
  display: {
    theme: 'light',
    language: 'en',
    dateFormat: 'MM/DD/YYYY',
    timeFormat: '12h',
    units: 'metric',
  },
};

const Settings: React.FC = () => {
  const { t, i18n } = useTranslation();
  const { mode: themeMode, setMode: setThemeMode } = useContext(ThemeModeContext);
  const [tabValue, setTabValue] = useState(0);
  const [settings, setSettings] = useState<UserSettings>(defaultSettings);
  const [unsavedChanges, setUnsavedChanges] = useState(false);
  const [snackbarOpen, setSnackbarOpen] = useState(false);
  const [snackbarMessage, setSnackbarMessage] = useState('');
  const [contactDialogOpen, setContactDialogOpen] = useState(false);
  const [contactInfo, setContactInfo] = useState({
    email: '',
    phone: '',
    name: '',
  });
  const [testingNotifications, setTestingNotifications] = useState(false);
  const [notificationStatus, setNotificationStatus] = useState<any>(null);
  const [testResults, setTestResults] = useState<any>(null);

  const handleTabChange = (event: React.SyntheticEvent, newValue: number) => {
    setTabValue(newValue);
  };

  const updateSettings = (section: keyof UserSettings, field: string, value: any) => {
    setSettings(prev => ({
      ...prev,
      [section]: {
        ...prev[section],
        [field]: value,
      },
    }));
    setUnsavedChanges(true);
  };

  const updateNestedSettings = (section: keyof UserSettings, subsection: string, field: string, value: any) => {
    setSettings(prev => ({
      ...prev,
      [section]: {
        ...prev[section],
        [subsection]: {
          ...(prev[section] as any)[subsection],
          [field]: value,
        },
      },
    }));
    setUnsavedChanges(true);
  };

  const saveSettings = () => {
    // In a real app, this would save to backend
    localStorage.setItem('disasterAppSettings', JSON.stringify(settings));
    setUnsavedChanges(false);
    setSnackbarMessage('Settings saved successfully!');
    setSnackbarOpen(true);
  };

  const resetSettings = () => {
    setSettings(defaultSettings);
    setUnsavedChanges(true);
  };

  const handleContactInfoSubmit = async () => {
    // Save contact info to localStorage
    localStorage.setItem('disasterAppContactInfo', JSON.stringify(contactInfo));
    
    // Also register with backend API
    try {
      const response = await fetch('http://localhost:8000/api/v1/users/register', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          name: contactInfo.name,
          email: contactInfo.email,
          phone: contactInfo.phone,
          enable_email: settings.notifications.emailAlerts,
          enable_sms: settings.notifications.smsAlerts,
          severity_threshold: settings.notifications.severityThreshold
        }),
      });
      
      if (response.ok) {
        const data = await response.json();
        console.log('User registered with backend:', data);
        setSnackbarMessage('Contact information saved and registered for disaster alerts!');
      } else {
        console.error('Failed to register with backend');
        setSnackbarMessage('Contact information saved locally (backend registration pending)');
      }
    } catch (error) {
      console.error('Error registering with backend:', error);
      setSnackbarMessage('Contact information saved locally (backend unavailable)');
    }
    
    setContactDialogOpen(false);
    setSnackbarOpen(true);
  };

  const handleEnableNotifications = (type: 'email' | 'sms', enabled: boolean) => {
    if (enabled) {
      // Check if contact info exists
      const savedContact = localStorage.getItem('disasterAppContactInfo');
      if (!savedContact) {
        // Show dialog to collect contact info
        setContactDialogOpen(true);
      } else {
        // Update settings directly
        if (type === 'email') {
          updateSettings('notifications', 'emailAlerts', true);
        } else {
          updateSettings('notifications', 'smsAlerts', true);
        }
      }
    } else {
      // Disable directly
      if (type === 'email') {
        updateSettings('notifications', 'emailAlerts', false);
      } else {
        updateSettings('notifications', 'smsAlerts', false);
      }
    }
  };

  const testNotifications = async () => {
    setTestingNotifications(true);
    setTestResults(null);

    try {
      const savedContact = localStorage.getItem('disasterAppContactInfo');
      if (!savedContact) {
        setSnackbarMessage('Please add your contact information first');
        setSnackbarOpen(true);
        setTestingNotifications(false);
        return;
      }

      const contact = JSON.parse(savedContact);
      const testPayload: any = {};

      if (settings.notifications.emailAlerts && contact.email) {
        testPayload.email = contact.email;
      }
      if (settings.notifications.smsAlerts && contact.phone) {
        testPayload.phone = contact.phone;
      }

      const response = await fetch('http://localhost:8000/api/v1/notifications/test', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(testPayload),
      });

      if (!response.ok) {
        throw new Error('Failed to send test notifications');
      }

      const results = await response.json();
      setTestResults(results);
      setSnackbarMessage('Test notifications sent! Check your email/phone.');
      setSnackbarOpen(true);
    } catch (error) {
      console.error('Error testing notifications:', error);
      setSnackbarMessage('Failed to send test notifications. Check backend connection.');
      setSnackbarOpen(true);
    } finally {
      setTestingNotifications(false);
    }
  };

  const fetchNotificationStatus = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/v1/notifications/status');
      if (response.ok) {
        const status = await response.json();
        setNotificationStatus(status);
      }
    } catch (error) {
      console.error('Error fetching notification status:', error);
    }
  };

  useEffect(() => {
    // Load settings from localStorage on mount
    const savedSettings = localStorage.getItem('disasterAppSettings');
    if (savedSettings) {
      try {
        setSettings(JSON.parse(savedSettings));
      } catch (error) {
        console.error('Error loading saved settings:', error);
      }
    }

    // Load contact info
    const savedContact = localStorage.getItem('disasterAppContactInfo');
    if (savedContact) {
      try {
        setContactInfo(JSON.parse(savedContact));
      } catch (error) {
        console.error('Error loading contact info:', error);
      }
    }

    // Fetch backend notification status
    fetchNotificationStatus();
  }, []);

  return (
    <>
    <Container maxWidth="lg" sx={{ mt: 4, mb: 4, px: { xs: 2, sm: 3, md: 4 }, width: '100%' }}>
      <Paper 
        elevation={0}
        sx={{ 
          p: 4, 
          borderRadius: 3,
          background: (theme) => theme.palette.mode === 'dark' 
            ? 'rgba(30, 30, 30, 0.9)' 
            : '#ffffff',
        }}
      >
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 4 }}>
          <Box>
            <Typography variant="h4" gutterBottom sx={{ fontWeight: 600, mb: 0.5 }}>
              {t('settings.title')}
            </Typography>
            <Typography variant="body2" color="text.secondary">
              {t('settings.subtitle')}
            </Typography>
          </Box>
          <Box>
            <Button
              variant="outlined"
              startIcon={<RestoreIcon />}
              onClick={resetSettings}
              sx={{ mr: 2 }}
            >
              {t('settings.reset')}
            </Button>
            <Button
              variant="contained"
              startIcon={<SaveIcon />}
              onClick={saveSettings}
              disabled={!unsavedChanges}
            >
              {t('settings.save')}
            </Button>
          </Box>
        </Box>

        {unsavedChanges && (
          <Alert severity="warning" sx={{ mb: 2 }}>
            {t('settings.unsaved')}
          </Alert>
        )}

        <Tabs 
          value={tabValue} 
          onChange={handleTabChange} 
          sx={{ 
            borderBottom: 1, 
            borderColor: 'divider',
            mb: 2,
            width: '100%',
            '& .MuiTabs-flexContainer': {
              gap: { xs: 0.5, sm: 1, md: 2 },
            },
            '& .MuiTab-root': {
              minHeight: { xs: 60, sm: 72 },
              py: { xs: 1.5, sm: 2 },
              px: { xs: 1.5, sm: 2, md: 3 },
              minWidth: { xs: 'auto', sm: 140, md: 160 },
              fontSize: { xs: '0.8rem', sm: '0.875rem', md: '0.95rem' },
            },
          }}
          variant="scrollable"
          scrollButtons="auto"
          allowScrollButtonsMobile
        >
          <Tab label={t('settings.tabs.notifications')} icon={<NotificationsIcon />} iconPosition="start" />
          <Tab label={t('settings.tabs.privacy')} icon={<SecurityIcon />} iconPosition="start" />
          <Tab label={t('settings.tabs.appearance')} icon={<ThemeIcon />} iconPosition="start" />
        </Tabs>

        {/* Notifications Tab */}
        <TabPanel value={tabValue} index={0}>
          <Grid container spacing={3}>
            <Grid item xs={12} md={6}>
              <Card elevation={0}>
                <CardHeader 
                  title="Alert Settings" 
                  sx={{ 
                    background: (theme) => theme.palette.mode === 'dark' 
                      ? 'rgba(25, 118, 210, 0.1)' 
                      : 'rgba(25, 118, 210, 0.05)',
                    borderBottom: 1,
                    borderColor: 'divider',
                  }}
                />
                <CardContent sx={{ pt: 2 }}>
                  <List>
                    <ListItem>
                      <ListItemText primary="Enable Notifications" secondary="Receive disaster alerts and updates" />
                      <ListItemSecondaryAction>
                        <Switch
                          checked={settings.notifications.enabled}
                          onChange={(e) => updateSettings('notifications', 'enabled', e.target.checked)}
                        />
                      </ListItemSecondaryAction>
                    </ListItem>
                    
                    <ListItem>
                      <ListItemText primary="Email Alerts" secondary="Receive alerts via email" />
                      <ListItemSecondaryAction>
                        <Switch
                          checked={settings.notifications.emailAlerts}
                          onChange={(e) => handleEnableNotifications('email', e.target.checked)}
                          disabled={!settings.notifications.enabled}
                        />
                      </ListItemSecondaryAction>
                    </ListItem>
                    
                    <ListItem>
                      <ListItemText primary="Push Notifications" secondary="Browser push notifications" />
                      <ListItemSecondaryAction>
                        <Switch
                          checked={settings.notifications.pushNotifications}
                          onChange={(e) => updateSettings('notifications', 'pushNotifications', e.target.checked)}
                          disabled={!settings.notifications.enabled}
                        />
                      </ListItemSecondaryAction>
                    </ListItem>
                    
                    <ListItem>
                      <ListItemText primary="SMS Alerts" secondary="Text message alerts for critical events" />
                      <ListItemSecondaryAction>
                        <Switch
                          checked={settings.notifications.smsAlerts}
                          onChange={(e) => handleEnableNotifications('sms', e.target.checked)}
                          disabled={!settings.notifications.enabled}
                        />
                      </ListItemSecondaryAction>
                    </ListItem>
                  </List>
                </CardContent>
              </Card>
            </Grid>

            <Grid item xs={12} md={6}>
              <Card elevation={0}>
                <CardHeader 
                  title="Alert Preferences" 
                  sx={{ 
                    background: (theme) => theme.palette.mode === 'dark' 
                      ? 'rgba(25, 118, 210, 0.1)' 
                      : 'rgba(25, 118, 210, 0.05)',
                    borderBottom: 1,
                    borderColor: 'divider',
                  }}
                />
                <CardContent sx={{ pt: 2 }}>
                  {/* Contact Info Display */}
                  {contactInfo.email || contactInfo.phone ? (
                    <Alert severity="success" sx={{ mb: 3 }}>
                      <Typography variant="subtitle2" gutterBottom>
                        Contact Information Saved
                      </Typography>
                      {contactInfo.email && (
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 0.5 }}>
                          <EmailIcon fontSize="small" />
                          <Typography variant="body2">{contactInfo.email}</Typography>
                        </Box>
                      )}
                      {contactInfo.phone && (
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                          <SmsIcon fontSize="small" />
                          <Typography variant="body2">{contactInfo.phone}</Typography>
                        </Box>
                      )}
                      <Button 
                        size="small" 
                        onClick={() => setContactDialogOpen(true)}
                        sx={{ mt: 1 }}
                      >
                        Update Contact Info
                      </Button>
                    </Alert>
                  ) : (
                    <Alert severity="warning" sx={{ mb: 3 }}>
                      <Typography variant="body2">
                        Add your contact information to receive email and SMS alerts
                      </Typography>
                      <Button 
                        size="small" 
                        onClick={() => setContactDialogOpen(true)}
                        sx={{ mt: 1 }}
                      >
                        Add Contact Info
                      </Button>
                    </Alert>
                  )}

                  <Box sx={{ mb: 3 }}>
                    <FormControl fullWidth>
                      <InputLabel>Minimum Severity</InputLabel>
                      <Select
                        value={settings.notifications.severityThreshold}
                        label="Minimum Severity"
                        onChange={(e) => updateSettings('notifications', 'severityThreshold', e.target.value)}
                      >
                        <MenuItem value="low">Low</MenuItem>
                        <MenuItem value="medium">Medium</MenuItem>
                        <MenuItem value="high">High</MenuItem>
                        <MenuItem value="critical">Critical Only</MenuItem>
                      </Select>
                    </FormControl>
                  </Box>

                  <Accordion>
                    <AccordionSummary expandIcon={<ExpandMoreIcon />}>
                      <Typography>Quiet Hours</Typography>
                    </AccordionSummary>
                    <AccordionDetails>
                      <FormControlLabel
                        control={
                          <Switch
                            checked={settings.notifications.quietHours.enabled}
                            onChange={(e) => updateNestedSettings('notifications', 'quietHours', 'enabled', e.target.checked)}
                          />
                        }
                        label="Enable Quiet Hours"
                        sx={{ mb: 2 }}
                      />
                      {settings.notifications.quietHours.enabled && (
                        <Box sx={{ display: 'flex', gap: 2 }}>
                          <TextField
                            label="Start Time"
                            type="time"
                            value={settings.notifications.quietHours.start}
                            onChange={(e) => updateNestedSettings('notifications', 'quietHours', 'start', e.target.value)}
                            InputLabelProps={{ shrink: true }}
                          />
                          <TextField
                            label="End Time"
                            type="time"
                            value={settings.notifications.quietHours.end}
                            onChange={(e) => updateNestedSettings('notifications', 'quietHours', 'end', e.target.value)}
                            InputLabelProps={{ shrink: true }}
                          />
                        </Box>
                      )}
                    </AccordionDetails>
                  </Accordion>

                  {/* Test Notifications Section */}
                  <Box sx={{ mt: 3 }}>
                    <Divider sx={{ mb: 2 }} />
                    <Typography variant="subtitle2" gutterBottom sx={{ mb: 2 }}>
                      Test Notifications
                    </Typography>
                    
                    {/* Backend Status */}
                    {notificationStatus && (
                      <Alert severity="info" sx={{ mb: 2 }}>
                        <Typography variant="caption" display="block" gutterBottom>
                          <strong>Email:</strong> {notificationStatus.email.configured ? '✅ Configured' : '❌ Not configured'}
                          {notificationStatus.email.configured && ` (${notificationStatus.email.smtp_host})`}
                        </Typography>
                        <Typography variant="caption" display="block">
                          <strong>SMS:</strong> {
                            notificationStatus.sms.twilio || notificationStatus.sms.fast2sms || notificationStatus.sms.textlocal
                              ? '✅ Configured'
                              : '❌ Not configured'
                          }
                          {notificationStatus.sms.twilio && ' (Twilio)'}
                          {notificationStatus.sms.fast2sms && ' (Fast2SMS)'}
                          {notificationStatus.sms.textlocal && ' (Textlocal)'}
                        </Typography>
                      </Alert>
                    )}

                    <Button
                      fullWidth
                      variant="contained"
                      startIcon={testingNotifications ? <SendIcon /> : <SendIcon />}
                      onClick={testNotifications}
                      disabled={testingNotifications || (!settings.notifications.emailAlerts && !settings.notifications.smsAlerts) || (!contactInfo.email && !contactInfo.phone)}
                      sx={{ mb: 2 }}
                    >
                      {testingNotifications ? 'Sending Test...' : 'Send Test Notification'}
                    </Button>

                    {/* Test Results */}
                    {testResults && (
                      <Box sx={{ mt: 2 }}>
                        {testResults.email && (
                          <Alert 
                            severity={testResults.email.success ? 'success' : 'error'} 
                            icon={testResults.email.success ? <CheckCircleIcon /> : <ErrorIcon />}
                            sx={{ mb: 1 }}
                          >
                            <Typography variant="body2">
                              <strong>Email:</strong> {testResults.email.success ? 'Sent successfully!' : `Failed - ${testResults.email.error}`}
                            </Typography>
                            {testResults.email.success && (
                              <Typography variant="caption">
                                Sent to: {testResults.email.to}
                              </Typography>
                            )}
                          </Alert>
                        )}
                        {testResults.sms && (
                          <Alert 
                            severity={testResults.sms.success ? 'success' : 'error'}
                            icon={testResults.sms.success ? <CheckCircleIcon /> : <ErrorIcon />}
                          >
                            <Typography variant="body2">
                              <strong>SMS:</strong> {testResults.sms.success ? 'Sent successfully!' : `Failed - ${testResults.sms.error}`}
                            </Typography>
                            {testResults.sms.success && (
                              <Typography variant="caption">
                                Sent to: {testResults.sms.to} via {testResults.sms.provider}
                              </Typography>
                            )}
                          </Alert>
                        )}
                      </Box>
                    )}
                  </Box>
                </CardContent>
              </Card>
            </Grid>
          </Grid>
        </TabPanel>

        {/* Privacy Tab */}
        <TabPanel value={tabValue} index={1}>
          <Grid container spacing={3}>
            <Grid item xs={12}>
              <Card elevation={0}>
                <CardHeader 
                  title="Privacy & Data Settings" 
                  sx={{ 
                    background: (theme) => theme.palette.mode === 'dark' 
                      ? 'rgba(25, 118, 210, 0.1)' 
                      : 'rgba(25, 118, 210, 0.05)',
                    borderBottom: 1,
                    borderColor: 'divider',
                  }}
                />
                <CardContent sx={{ pt: 2 }}>
                  <List>
                    <ListItem>
                      <ListItemIcon>
                        <LocationIcon />
                      </ListItemIcon>
                      <ListItemText 
                        primary="Location Sharing" 
                        secondary="Allow the app to access your location for accurate predictions" 
                      />
                      <ListItemSecondaryAction>
                        <Switch
                          checked={settings.privacy.locationSharing}
                          onChange={(e) => updateSettings('privacy', 'locationSharing', e.target.checked)}
                        />
                      </ListItemSecondaryAction>
                    </ListItem>
                    
                    <ListItem>
                      <ListItemIcon>
                        <DataIcon />
                      </ListItemIcon>
                      <ListItemText 
                        primary="Data Collection" 
                        secondary="Allow collection of usage data to improve the service" 
                      />
                      <ListItemSecondaryAction>
                        <Switch
                          checked={settings.privacy.dataCollection}
                          onChange={(e) => updateSettings('privacy', 'dataCollection', e.target.checked)}
                        />
                      </ListItemSecondaryAction>
                    </ListItem>
                    
                    <ListItem>
                      <ListItemText 
                        primary="Analytics Opt-in" 
                        secondary="Share anonymous usage analytics to help improve predictions" 
                      />
                      <ListItemSecondaryAction>
                        <Switch
                          checked={settings.privacy.analyticsOptIn}
                          onChange={(e) => updateSettings('privacy', 'analyticsOptIn', e.target.checked)}
                        />
                      </ListItemSecondaryAction>
                    </ListItem>
                    
                    <ListItem>
                      <ListItemText 
                        primary="Anonymize Data" 
                        secondary="Remove personal identifiers from collected data" 
                      />
                      <ListItemSecondaryAction>
                        <Switch
                          checked={settings.privacy.anonymizeData}
                          onChange={(e) => updateSettings('privacy', 'anonymizeData', e.target.checked)}
                        />
                      </ListItemSecondaryAction>
                    </ListItem>
                  </List>

                  <Alert severity="info" sx={{ mt: 2 }}>
                    Your privacy is important to us. Data is only used to provide better disaster predictions and emergency services.
                  </Alert>
                </CardContent>
              </Card>
            </Grid>
          </Grid>
        </TabPanel>

        {/* Appearance Tab */}
        <TabPanel value={tabValue} index={2}>
          <Grid container spacing={3}>
            <Grid item xs={12} md={6}>
              <Card elevation={0}>
                <CardHeader 
                  title="Theme & Language" 
                  sx={{ 
                    background: (theme) => theme.palette.mode === 'dark' 
                      ? 'rgba(25, 118, 210, 0.1)' 
                      : 'rgba(25, 118, 210, 0.05)',
                    borderBottom: 1,
                    borderColor: 'divider',
                  }}
                />
                <CardContent sx={{ pt: 2 }}>
                  <Box sx={{ mb: 3 }}>
                    <FormLabel component="legend">{t('theme.theme')}</FormLabel>
                    <RadioGroup
                      value={themeMode}
                      onChange={(e) => {
                        const newMode = e.target.value as 'light' | 'dark';
                        setThemeMode(newMode);
                        updateSettings('display', 'theme', newMode);
                      }}
                    >
                      <FormControlLabel value="light" control={<Radio />} label={t('theme.light')} />
                      <FormControlLabel value="dark" control={<Radio />} label={t('theme.dark')} />
                      <FormControlLabel value="auto" control={<Radio />} label={t('theme.auto')} />
                    </RadioGroup>
                  </Box>

                  <Box sx={{ mb: 3 }}>
                    <FormControl fullWidth>
                      <InputLabel>{t('theme.language')}</InputLabel>
                      <Select
                        value={settings.display.language}
                        label={t('theme.language')}
                        onChange={(e) => {
                          const newLang = e.target.value;
                          updateSettings('display', 'language', newLang);
                          localStorage.setItem('language', newLang);
                          i18n.changeLanguage(newLang);
                          setSnackbarMessage(t('settings.saved'));
                          setSnackbarOpen(true);
                        }}
                      >
                        <MenuItem value="en">English</MenuItem>
                        <MenuItem value="hi">हिन्दी (Hindi)</MenuItem>
                        <MenuItem value="ta">தமிழ் (Tamil)</MenuItem>
                        <MenuItem value="te">తెలుగు (Telugu)</MenuItem>
                        <MenuItem value="bn">বাংলা (Bengali)</MenuItem>
                        <MenuItem value="mr">मराठी (Marathi)</MenuItem>
                        <MenuItem value="gu">ગુજરાતી (Gujarati)</MenuItem>
                        <MenuItem value="kn">ಕನ್ನಡ (Kannada)</MenuItem>
                        <MenuItem value="ml">മലയാളം (Malayalam)</MenuItem>
                        <MenuItem value="pa">ਪੰਜਾਬੀ (Punjabi)</MenuItem>
                        <MenuItem value="or">ଓଡ଼ିଆ (Odia)</MenuItem>
                        <MenuItem value="ur">اردو (Urdu)</MenuItem>
                        <MenuItem value="as">অসমীয়া (Assamese)</MenuItem>
                        <MenuItem value="es">Español (Spanish)</MenuItem>
                        <MenuItem value="fr">Français (French)</MenuItem>
                        <MenuItem value="de">Deutsch (German)</MenuItem>
                        <MenuItem value="zh">中文 (Chinese)</MenuItem>
                        <MenuItem value="ja">日本語 (Japanese)</MenuItem>
                      </Select>
                    </FormControl>
                  </Box>
                </CardContent>
              </Card>
            </Grid>

            <Grid item xs={12} md={6}>
              <Card elevation={0}>
                <CardHeader 
                  title="Format Settings" 
                  sx={{ 
                    background: (theme) => theme.palette.mode === 'dark' 
                      ? 'rgba(25, 118, 210, 0.1)' 
                      : 'rgba(25, 118, 210, 0.05)',
                    borderBottom: 1,
                    borderColor: 'divider',
                  }}
                />
                <CardContent sx={{ pt: 2 }}>
                  <Box sx={{ mb: 3 }}>
                    <FormControl fullWidth>
                      <InputLabel>Date Format</InputLabel>
                      <Select
                        value={settings.display.dateFormat}
                        label="Date Format"
                        onChange={(e) => updateSettings('display', 'dateFormat', e.target.value)}
                      >
                        <MenuItem value="MM/DD/YYYY">MM/DD/YYYY</MenuItem>
                        <MenuItem value="DD/MM/YYYY">DD/MM/YYYY</MenuItem>
                        <MenuItem value="YYYY-MM-DD">YYYY-MM-DD</MenuItem>
                      </Select>
                    </FormControl>
                  </Box>

                  <Box sx={{ mb: 3 }}>
                    <FormControl fullWidth>
                      <InputLabel>Time Format</InputLabel>
                      <Select
                        value={settings.display.timeFormat}
                        label="Time Format"
                        onChange={(e) => updateSettings('display', 'timeFormat', e.target.value)}
                      >
                        <MenuItem value="12h">12 Hour</MenuItem>
                        <MenuItem value="24h">24 Hour</MenuItem>
                      </Select>
                    </FormControl>
                  </Box>

                  <Box sx={{ mb: 3 }}>
                    <FormControl fullWidth>
                      <InputLabel>Units</InputLabel>
                      <Select
                        value={settings.display.units}
                        label="Units"
                        onChange={(e) => updateSettings('display', 'units', e.target.value)}
                      >
                        <MenuItem value="metric">Metric (°C, km, m/s)</MenuItem>
                        <MenuItem value="imperial">Imperial (°F, miles, mph)</MenuItem>
                      </Select>
                    </FormControl>
                  </Box>
                </CardContent>
              </Card>
            </Grid>
          </Grid>
        </TabPanel>
      </Paper>

      {/* Contact Information Dialog */}
      <Dialog open={contactDialogOpen} onClose={() => setContactDialogOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <NotificationsIcon color="primary" />
            <Typography variant="h6">Enable Disaster Alerts</Typography>
          </Box>
        </DialogTitle>
        <DialogContent>
          <Alert severity="info" sx={{ mb: 3 }}>
            To receive disaster alerts via email and SMS, please provide your contact information. 
            Your data will be encrypted and used only for emergency notifications.
          </Alert>
          <Box sx={{ pt: 1 }}>
            <TextField
              fullWidth
              label="Full Name"
              value={contactInfo.name}
              onChange={(e) => setContactInfo({ ...contactInfo, name: e.target.value })}
              sx={{ mb: 2 }}
              required
            />
            <TextField
              fullWidth
              label="Email Address"
              type="email"
              value={contactInfo.email}
              onChange={(e) => setContactInfo({ ...contactInfo, email: e.target.value })}
              sx={{ mb: 2 }}
              required
              helperText="We'll send disaster warnings and safety tips to this email"
            />
            <TextField
              fullWidth
              label="Phone Number"
              type="tel"
              value={contactInfo.phone}
              onChange={(e) => setContactInfo({ ...contactInfo, phone: e.target.value })}
              required
              helperText="Format: +1234567890 (with country code)"
            />
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setContactDialogOpen(false)}>Skip for Now</Button>
          <Button 
            onClick={handleContactInfoSubmit} 
            variant="contained"
            disabled={!contactInfo.name || !contactInfo.email || !contactInfo.phone}
          >
            Save & Enable Alerts
          </Button>
        </DialogActions>
      </Dialog>

      {/* Success Snackbar */}
      <Snackbar
        open={snackbarOpen}
        autoHideDuration={6000}
        onClose={() => setSnackbarOpen(false)}
        message={snackbarMessage}
      />
    </Container>
    </>
  );
};

export default Settings;