import React, { useState } from 'react';
import {
  Box,
  Paper,
  Typography,
  ToggleButtonGroup,
  ToggleButton,
  Alert,
  Button,
  IconButton,
  Tooltip,
} from '@mui/material';
import {
  PhoneIphone,
  Tablet,
  Computer,
  Refresh,
  OpenInNew,
} from '@mui/icons-material';

const UserPagePreview: React.FC = () => {
  const [device, setDevice] = useState<'mobile' | 'tablet' | 'desktop'>('desktop');
  const [previewUrl, setPreviewUrl] = useState('/dashboard');

  const handleDeviceChange = (
    event: React.MouseEvent<HTMLElement>,
    newDevice: 'mobile' | 'tablet' | 'desktop' | null
  ) => {
    if (newDevice !== null) {
      setDevice(newDevice);
    }
  };

  const getIframeWidth = () => {
    switch (device) {
      case 'mobile':
        return '375px';
      case 'tablet':
        return '768px';
      case 'desktop':
        return '100%';
    }
  };

  const getIframeHeight = () => {
    return 'calc(100vh - 250px)';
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
            👁️ User Page Preview
          </Typography>
          <Typography variant="body1" color="text.secondary">
            See how users experience your application without leaving admin panel
          </Typography>
        </Box>
      </Box>

      <Alert severity="info" sx={{ mb: 3 }}>
        <strong>Preview Mode:</strong> This is a live preview of the user interface. Changes you make in settings will be reflected here after saving.
      </Alert>

      {/* Controls */}
      <Paper sx={{ p: 2, mb: 2, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <Box>
          <Typography variant="body2" color="text.secondary" sx={{ mb: 1 }}>
            Device Preview
          </Typography>
          <ToggleButtonGroup
            value={device}
            exclusive
            onChange={handleDeviceChange}
            aria-label="device preview"
            size="small"
          >
            <ToggleButton value="mobile" aria-label="mobile">
              <PhoneIphone sx={{ mr: 1 }} /> Mobile
            </ToggleButton>
            <ToggleButton value="tablet" aria-label="tablet">
              <Tablet sx={{ mr: 1 }} /> Tablet
            </ToggleButton>
            <ToggleButton value="desktop" aria-label="desktop">
              <Computer sx={{ mr: 1 }} /> Desktop
            </ToggleButton>
          </ToggleButtonGroup>
        </Box>

        <Box>
          <Tooltip title="Refresh Preview">
            <IconButton
              onClick={() => {
                const iframe = document.getElementById('user-preview-iframe') as HTMLIFrameElement;
                if (iframe) iframe.src = iframe.src;
              }}
              sx={{ mr: 1 }}
            >
              <Refresh />
            </IconButton>
          </Tooltip>
          <Tooltip title="Open in New Tab">
            <IconButton onClick={() => window.open(previewUrl, '_blank')}>
              <OpenInNew />
            </IconButton>
          </Tooltip>
        </Box>
      </Paper>

      {/* Preview Frame */}
      <Paper
        sx={{
          p: 2,
          background: '#f5f7fa',
          display: 'flex',
          justifyContent: 'center',
          alignItems: 'center',
          minHeight: getIframeHeight(),
        }}
      >
        <Box
          sx={{
            width: getIframeWidth(),
            height: getIframeHeight(),
            background: 'white',
            borderRadius: device === 'mobile' ? 6 : 2,
            boxShadow: '0 8px 32px rgba(0,0,0,0.15)',
            overflow: 'hidden',
            border: device === 'mobile' ? '8px solid #333' : 'none',
            transition: 'all 0.3s ease',
          }}
        >
          <iframe
            id="user-preview-iframe"
            src={previewUrl}
            style={{
              width: '100%',
              height: '100%',
              border: 'none',
            }}
            title="User Page Preview"
          />
        </Box>
      </Paper>

      {/* Page Selector */}
      <Paper sx={{ p: 2, mt: 2 }}>
        <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
          Quick Navigation
        </Typography>
        <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
          <Button
            size="small"
            variant={previewUrl === '/dashboard' ? 'contained' : 'outlined'}
            onClick={() => setPreviewUrl('/dashboard')}
          >
            Dashboard
          </Button>
          <Button
            size="small"
            variant={previewUrl === '/predictions' ? 'contained' : 'outlined'}
            onClick={() => setPreviewUrl('/predictions')}
          >
            Predictions
          </Button>
          <Button
            size="small"
            variant={previewUrl === '/safety' ? 'contained' : 'outlined'}
            onClick={() => setPreviewUrl('/safety')}
          >
            Safety Center
          </Button>
          <Button
            size="small"
            variant={previewUrl === '/emergency-services' ? 'contained' : 'outlined'}
            onClick={() => setPreviewUrl('/emergency-services')}
          >
            Emergency Services
          </Button>
          <Button
            size="small"
            variant={previewUrl === '/analytics' ? 'contained' : 'outlined'}
            onClick={() => setPreviewUrl('/analytics')}
          >
            Analytics
          </Button>
          <Button
            size="small"
            variant={previewUrl === '/map' ? 'contained' : 'outlined'}
            onClick={() => setPreviewUrl('/map')}
          >
            Map View
          </Button>
        </Box>
      </Paper>
    </Box>
  );
};

export default UserPagePreview;
