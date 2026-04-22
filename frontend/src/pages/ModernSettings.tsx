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
  TextField,
  Button,
  Alert,
  List,
  ListItem,
  ListItemText,
  ListItemSecondaryAction,
  Snackbar,
  Avatar,
  Chip,
  Divider,
  Stack,
  InputAdornment,
  IconButton,
  useTheme,
  alpha,
} from '@mui/material';
import {
  Notifications as NotificationsIcon,
  Security as SecurityIcon,
  Palette as ThemeIcon,
  Save as SaveIcon,
  Person as PersonIcon,
  Email as EmailIcon,
  Phone as PhoneIcon,
  CheckCircle as CheckCircleIcon,
  Brightness4,
  Brightness7,
  Visibility,
  VisibilityOff,
  AccountCircle,
  Verified,
  Edit,
} from '@mui/icons-material';

const API_BASE_URL = 'http://localhost:8000/api/v1';

interface UserProfile {
  user_id?: string;
  name: string;
  email: string;
  phone: string;
  enable_email: boolean;
  enable_sms: boolean;
  severity_threshold: string;
  created_at?: string;
}

const ModernSettings: React.FC = () => {
  const theme = useTheme();
  const { mode, toggleTheme } = useContext(ThemeModeContext);
  const { t, i18n } = useTranslation();
  
  const [isRegistered, setIsRegistered] = useState(false);
  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [showPassword, setShowPassword] = useState(false);
  const [language, setLanguage] = useState<string>(
    (typeof window !== 'undefined' && localStorage.getItem('language')) || i18n.language || 'en'
  );

  const [userProfile, setUserProfile] = useState<UserProfile>({
    name: '',
    email: '',
    phone: '',
    enable_email: true,
    enable_sms: true,
    severity_threshold: 'moderate',
  });

  useEffect(() => {
    // Check if user is already registered
    const savedProfile = localStorage.getItem('userProfile');
    if (savedProfile) {
      try {
        const profile = JSON.parse(savedProfile);
        setUserProfile(profile);
        setIsRegistered(true);
      } catch (err) {
        console.error('Error loading profile:', err);
      }
    }
  }, []);

  const handleInputChange = (field: keyof UserProfile, value: any) => {
    setUserProfile(prev => ({
      ...prev,
      [field]: value,
    }));
  };

  const validateForm = () => {
    if (!userProfile.name.trim()) {
      setError('Name is required');
      return false;
    }
    if (!userProfile.email.trim() || !userProfile.email.includes('@')) {
      setError('Valid email is required');
      return false;
    }
    if (!userProfile.phone.trim() || userProfile.phone.length < 10) {
      setError('Valid phone number is required (min 10 digits)');
      return false;
    }
    return true;
  };

  const handleRegister = async () => {
    if (!validateForm()) return;

    setLoading(true);
    setError(null);

    try {
      const response = await fetch(`${API_BASE_URL}/users/register`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(userProfile),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Registration failed');
      }

      const data = await response.json();
      const profileWithId = { ...userProfile, user_id: data.user_id, created_at: data.created_at };
      
      localStorage.setItem('userProfile', JSON.stringify(profileWithId));
      setUserProfile(profileWithId);
      setIsRegistered(true);
      setSuccess('Registration successful! You will now receive disaster alerts.');
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleUpdate = async () => {
    if (!validateForm()) return;
    if (!userProfile.user_id) {
      setError('User ID not found. Please register again.');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const response = await fetch(`${API_BASE_URL}/users/${userProfile.user_id}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(userProfile),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Update failed');
      }

      const data = await response.json();
      localStorage.setItem('userProfile', JSON.stringify(data));
      setUserProfile(data);
      setSuccess('Profile updated successfully!');
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const isDark = mode === 'dark';

  return (
    <Container maxWidth="lg" sx={{ mt: 4, mb: 4, px: { xs: 2, sm: 3 } }}>
      {/* Snackbars */}
      <Snackbar
        open={!!success}
        autoHideDuration={4000}
        onClose={() => setSuccess(null)}
        anchorOrigin={{ vertical: 'top', horizontal: 'center' }}
      >
        <Alert severity="success" onClose={() => setSuccess(null)}>
          {success}
        </Alert>
      </Snackbar>

      <Snackbar
        open={!!error}
        autoHideDuration={4000}
        onClose={() => setError(null)}
        anchorOrigin={{ vertical: 'top', horizontal: 'center' }}
      >
        <Alert severity="error" onClose={() => setError(null)}>
          {error}
        </Alert>
      </Snackbar>

      {/* Header */}
      <Box sx={{ mb: 4, textAlign: 'center' }}>
        <Typography variant="h3" fontWeight="bold" gutterBottom>
          {isRegistered ? 'Your Profile & Settings' : 'Welcome to Disaster Alert System'}
        </Typography>
        <Typography variant="body1" color="text.secondary">
          {isRegistered 
            ? 'Manage your profile and notification preferences'
            : 'Register to receive real-time disaster alerts and stay safe'}
        </Typography>
      </Box>

      <Grid container spacing={3}>
        {/* User Profile Card */}
        <Grid item xs={12} md={8}>
          <Card
            elevation={4}
            sx={{
              background: isDark
                ? `linear-gradient(135deg, ${alpha(theme.palette.primary.dark, 0.2)} 0%, ${alpha(theme.palette.primary.main, 0.1)} 100%)`
                : `linear-gradient(135deg, ${alpha(theme.palette.primary.light, 0.1)} 0%, #ffffff 100%)`,
              backdropFilter: 'blur(20px)',
              border: `1px solid ${alpha(theme.palette.divider, 0.1)}`,
            }}
          >
            <CardHeader
              avatar={
                <Avatar
                  sx={{
                    width: 56,
                    height: 56,
                    bgcolor: theme.palette.primary.main,
                    fontSize: '1.8rem',
                  }}
                >
                  {userProfile.name.charAt(0).toUpperCase() || <PersonIcon />}
                </Avatar>
              }
              title={
                <Typography variant="h5" fontWeight="600">
                  {isRegistered ? 'Profile Information' : 'Create Your Account'}
                </Typography>
              }
              subheader={
                isRegistered ? (
                  <Chip
                    icon={<CheckCircleIcon />}
                    label="Registered"
                    color="success"
                    size="small"
                    sx={{ mt: 0.5 }}
                  />
                ) : (
                  <Typography variant="body2" color="text.secondary">
                    Fill in your details to get started
                  </Typography>
                )
              }
              sx={{
                background: isDark
                  ? alpha(theme.palette.background.paper, 0.6)
                  : alpha(theme.palette.primary.main, 0.05),
                borderBottom: `1px solid ${alpha(theme.palette.divider, 0.1)}`,
              }}
            />
            
            <CardContent sx={{ p: 3 }}>
              <Stack spacing={3}>
                {/* Name */}
                <TextField
                  fullWidth
                  label="Full Name"
                  value={userProfile.name}
                  onChange={(e) => handleInputChange('name', e.target.value)}
                  disabled={loading}
                  InputProps={{
                    startAdornment: (
                      <InputAdornment position="start">
                        <PersonIcon />
                      </InputAdornment>
                    ),
                  }}
                  variant="outlined"
                  required
                />

                {/* Email */}
                <TextField
                  fullWidth
                  label="Email Address"
                  type="email"
                  value={userProfile.email}
                  onChange={(e) => handleInputChange('email', e.target.value)}
                  disabled={loading}
                  InputProps={{
                    startAdornment: (
                      <InputAdornment position="start">
                        <EmailIcon />
                      </InputAdornment>
                    ),
                  }}
                  variant="outlined"
                  required
                />

                {/* Phone */}
                <TextField
                  fullWidth
                  label="Phone Number"
                  type="tel"
                  value={userProfile.phone}
                  onChange={(e) => handleInputChange('phone', e.target.value)}
                  disabled={loading}
                  InputProps={{
                    startAdornment: (
                      <InputAdornment position="start">
                        <PhoneIcon />
                      </InputAdornment>
                    ),
                  }}
                  placeholder="+91 1234567890"
                  variant="outlined"
                  required
                />

                <Divider sx={{ my: 2 }} />

                {/* Notification Preferences */}
                <Typography variant="h6" fontWeight="600">
                  Notification Preferences
                </Typography>

                <Stack spacing={2}>
                  <Box
                    sx={{
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'center',
                      p: 2,
                      bgcolor: alpha(theme.palette.background.paper, isDark ? 0.4 : 0.8),
                      borderRadius: 2,
                      border: `1px solid ${alpha(theme.palette.divider, 0.1)}`,
                    }}
                  >
                    <Box>
                      <Typography variant="body1" fontWeight="600">
                        Email Alerts
                      </Typography>
                      <Typography variant="caption" color="text.secondary">
                        Receive disaster alerts via email
                      </Typography>
                    </Box>
                    <Switch
                      checked={userProfile.enable_email}
                      onChange={(e) => handleInputChange('enable_email', e.target.checked)}
                      color="primary"
                    />
                  </Box>

                  <Box
                    sx={{
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'center',
                      p: 2,
                      bgcolor: alpha(theme.palette.background.paper, isDark ? 0.4 : 0.8),
                      borderRadius: 2,
                      border: `1px solid ${alpha(theme.palette.divider, 0.1)}`,
                    }}
                  >
                    <Box>
                      <Typography variant="body1" fontWeight="600">
                        SMS Alerts
                      </Typography>
                      <Typography variant="caption" color="text.secondary">
                        Receive text message alerts
                      </Typography>
                    </Box>
                    <Switch
                      checked={userProfile.enable_sms}
                      onChange={(e) => handleInputChange('enable_sms', e.target.checked)}
                      color="primary"
                    />
                  </Box>

                  <TextField
                    fullWidth
                    select
                    label="Alert Severity Threshold"
                    value={userProfile.severity_threshold}
                    onChange={(e) => handleInputChange('severity_threshold', e.target.value)}
                    SelectProps={{
                      native: true,
                    }}
                    helperText="Only receive alerts at or above this severity level"
                  >
                    <option value="low">Low - All alerts</option>
                    <option value="moderate">Moderate - Important alerts</option>
                    <option value="high">High - Critical alerts only</option>
                  </TextField>
                </Stack>

                {/* Action Button */}
                <Button
                  fullWidth
                  variant="contained"
                  size="large"
                  onClick={isRegistered ? handleUpdate : handleRegister}
                  disabled={loading}
                  startIcon={isRegistered ? <SaveIcon /> : <Verified />}
                  sx={{
                    mt: 2,
                    py: 1.5,
                    fontSize: '1.1rem',
                    fontWeight: 600,
                    background: `linear-gradient(135deg, ${theme.palette.primary.main} 0%, ${theme.palette.primary.dark} 100%)`,
                    boxShadow: 4,
                    '&:hover': {
                      boxShadow: 6,
                    },
                  }}
                >
                  {loading ? 'Processing...' : isRegistered ? 'Update Profile' : 'Register Now'}
                </Button>

                {isRegistered && userProfile.created_at && (
                  <Typography variant="caption" color="text.secondary" sx={{ textAlign: 'center', mt: 1 }}>
                    Registered on {new Date(userProfile.created_at).toLocaleDateString()}
                  </Typography>
                )}
              </Stack>
            </CardContent>
          </Card>
        </Grid>

        {/* Quick Settings Sidebar */}
        <Grid item xs={12} md={4}>
          <Stack spacing={3}>
            {/* Theme Card */}
            <Card elevation={4}>
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                  <ThemeIcon sx={{ mr: 1, color: 'primary.main' }} />
                  <Typography variant="h6" fontWeight="600">
                    Appearance & Language
                  </Typography>
                </Box>
                <Box
                  sx={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    p: 2,
                    bgcolor: alpha(theme.palette.background.paper, isDark ? 0.6 : 0.9),
                    borderRadius: 2,
                    mb: 2,
                  }}
                >
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                    {isDark ? <Brightness4 /> : <Brightness7 />}
                    <Typography variant="body2">
                      {isDark ? 'Dark Mode' : 'Light Mode'}
                    </Typography>
                  </Box>
                  <Switch checked={isDark} onChange={toggleTheme} />
                </Box>

                <Box sx={{ mt: 1 }}>
                  <Typography variant="subtitle2" gutterBottom>
                    Language
                  </Typography>
                  <TextField
                    fullWidth
                    select
                    label="Language"
                    size="small"
                    value={language}
                    onChange={(e) => {
                      const newLang = e.target.value;
                      setLanguage(newLang);
                      if (typeof window !== 'undefined') {
                        localStorage.setItem('language', newLang);
                      }
                      i18n.changeLanguage(newLang);
                    }}
                    SelectProps={{
                      native: true,
                    }}
                  >
                    <option value="en">English</option>
                    <option value="hi">हिन्दी (Hindi)</option>
                    <option value="ta">தமிழ் (Tamil)</option>
                    <option value="te">తెలుగు (Telugu)</option>
                    <option value="bn">বাংলা (Bengali)</option>
                    <option value="mr">मराठी (Marathi)</option>
                    <option value="gu">ગુજરાતી (Gujarati)</option>
                    <option value="kn">ಕನ್ನಡ (Kannada)</option>
                    <option value="ml">മലയാളം (Malayalam)</option>
                    <option value="pa">ਪੰਜਾਬੀ (Punjabi)</option>
                    <option value="or">ଓଡ଼ିଆ (Odia)</option>
                    <option value="ur">اردو (Urdu)</option>
                    <option value="as">অসমীয়া (Assamese)</option>
                    <option value="es">Español (Spanish)</option>
                    <option value="fr">Français (French)</option>
                    <option value="de">Deutsch (German)</option>
                    <option value="zh">中文 (Chinese)</option>
                    <option value="ja">日本語 (Japanese)</option>
                  </TextField>
                </Box>
              </CardContent>
            </Card>

            {/* Security Info */}
            <Card elevation={4}>
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                  <SecurityIcon sx={{ mr: 1, color: 'success.main' }} />
                  <Typography variant="h6" fontWeight="600">
                    Privacy & Security
                  </Typography>
                </Box>
                <List dense>
                  <ListItem>
                    <ListItemText
                      primary="Data Encryption"
                      secondary="Your data is encrypted"
                      primaryTypographyProps={{ variant: 'body2', fontWeight: 600 }}
                      secondaryTypographyProps={{ variant: 'caption' }}
                    />
                    <CheckCircleIcon color="success" fontSize="small" />
                  </ListItem>
                  <ListItem>
                    <ListItemText
                      primary="Secure Notifications"
                      secondary="End-to-end encryption"
                      primaryTypographyProps={{ variant: 'body2', fontWeight: 600 }}
                      secondaryTypographyProps={{ variant: 'caption' }}
                    />
                    <CheckCircleIcon color="success" fontSize="small" />
                  </ListItem>
                  <ListItem>
                    <ListItemText
                      primary="Location Privacy"
                      secondary="Used only for alerts"
                      primaryTypographyProps={{ variant: 'body2', fontWeight: 600 }}
                      secondaryTypographyProps={{ variant: 'caption' }}
                    />
                    <CheckCircleIcon color="success" fontSize="small" />
                  </ListItem>
                </List>
              </CardContent>
            </Card>

            {/* Features Info */}
            {isRegistered && (
              <Card elevation={4} sx={{ bgcolor: alpha(theme.palette.success.main, 0.1) }}>
                <CardContent>
                  <Box sx={{ textAlign: 'center' }}>
                    <CheckCircleIcon color="success" sx={{ fontSize: 48, mb: 1 }} />
                    <Typography variant="h6" fontWeight="600" gutterBottom>
                      You're All Set!
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      You'll receive real-time alerts for disasters in your area
                    </Typography>
                  </Box>
                </CardContent>
              </Card>
            )}
          </Stack>
        </Grid>
      </Grid>

      {/* Info Banner */}
      {!isRegistered && (
        <Card
          elevation={2}
          sx={{
            mt: 4,
            background: `linear-gradient(135deg, ${alpha(theme.palette.info.main, 0.1)} 0%, ${alpha(theme.palette.info.dark, 0.05)} 100%)`,
          }}
        >
          <CardContent>
            <Typography variant="h6" gutterBottom fontWeight="600">
              Why Register?
            </Typography>
            <Grid container spacing={2}>
              <Grid item xs={12} sm={4}>
                <Box sx={{ textAlign: 'center' }}>
                  <NotificationsIcon color="primary" sx={{ fontSize: 40, mb: 1 }} />
                  <Typography variant="body2" fontWeight="600">
                    Real-time Alerts
                  </Typography>
                  <Typography variant="caption" color="text.secondary">
                    Get instant notifications
                  </Typography>
                </Box>
              </Grid>
              <Grid item xs={12} sm={4}>
                <Box sx={{ textAlign: 'center' }}>
                  <SecurityIcon color="success" sx={{ fontSize: 40, mb: 1 }} />
                  <Typography variant="body2" fontWeight="600">
                    Stay Safe
                  </Typography>
                  <Typography variant="caption" color="text.secondary">
                    Location-based warnings
                  </Typography>
                </Box>
              </Grid>
              <Grid item xs={12} sm={4}>
                <Box sx={{ textAlign: 'center' }}>
                  <AccountCircle color="warning" sx={{ fontSize: 40, mb: 1 }} />
                  <Typography variant="body2" fontWeight="600">
                    Personalized
                  </Typography>
                  <Typography variant="caption" color="text.secondary">
                    Customize your alerts
                  </Typography>
                </Box>
              </Grid>
            </Grid>
          </CardContent>
        </Card>
      )}
    </Container>
  );
};

export default ModernSettings;
