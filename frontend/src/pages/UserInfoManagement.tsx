import React, { useState } from 'react';
import {
  Box,
  Paper,
  Typography,
  Grid,
  Button,
  IconButton,
  TextField,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Alert,
  Chip,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
} from '@mui/material';
import {
  Add,
  Edit,
  Delete,
  Save,
  Cancel,
  NotificationsActive,
  Person,
  Phone,
  Email,
  LocationOn,
  Send,
  Download,
  Upload,
} from '@mui/icons-material';

interface UserInfo {
  id: string;
  name: string;
  email: string;
  phone: string;
  location: string;
  latitude: number;
  longitude: number;
  receiveAlerts: boolean;
  alertTypes: string[];
  isRegistered: boolean;
}

const UserInfoManagement: React.FC = () => {
  const [users, setUsers] = useState<UserInfo[]>([
    {
      id: '1',
      name: 'John Doe',
      email: 'john@example.com',
      phone: '+91-98765-43210',
      location: 'Downtown Delhi',
      latitude: 28.6139,
      longitude: 77.2090,
      receiveAlerts: true,
      alertTypes: ['earthquake', 'flood', 'fire'],
      isRegistered: false,
    },
    {
      id: '2',
      name: 'Jane Smith',
      email: 'jane@example.com',
      phone: '+91-98765-43211',
      location: 'Downtown Delhi',
      latitude: 28.6139,
      longitude: 77.2090,
      receiveAlerts: true,
      alertTypes: ['earthquake', 'flood'],
      isRegistered: false,
    },
    {
      id: '3',
      name: 'Bob Johnson',
      email: 'bob@example.com',
      phone: '+91-98765-43212',
      location: 'South Mumbai',
      latitude: 18.9220,
      longitude: 72.8347,
      receiveAlerts: true,
      alertTypes: ['cyclone', 'flood'],
      isRegistered: false,
    },
  ]);

  const [openDialog, setOpenDialog] = useState(false);
  const [editingUser, setEditingUser] = useState<UserInfo | null>(null);
  const [formData, setFormData] = useState<Partial<UserInfo>>({});
  const [saveSuccess, setSaveSuccess] = useState(false);
  const [selectedLocation, setSelectedLocation] = useState<string>('all');
  const [openNotifyDialog, setOpenNotifyDialog] = useState(false);
  const [uploadError, setUploadError] = useState<string>('');

  // Get unique locations from users
  const locations = Array.from(new Set(users.map(u => u.location))).sort();

  const handleOpenDialog = (user: UserInfo | null = null) => {
    setEditingUser(user);
    if (user) {
      setFormData({ ...user });
    } else {
      setFormData({
        name: '',
        email: '',
        phone: '',
        location: '',
        receiveAlerts: true,
        alertTypes: [],
        isRegistered: false,
      });
    }
    setOpenDialog(true);
  };

  const handleCloseDialog = () => {
    setOpenDialog(false);
    setEditingUser(null);
    setFormData({});
  };

  const handleFormChange = (field: string, value: any) => {
    setFormData((prev) => ({ ...prev, [field]: value }));
  };

  const handleSave = () => {
    // TODO: API call to save user data
    console.log('Saving user:', formData);

    if (!editingUser) {
      // CREATE: Add new user
      const newId = Date.now().toString();
      setUsers([...users, { ...formData, id: newId } as UserInfo]);
    } else {
      // UPDATE: Edit existing user
      setUsers(
        users.map((user) =>
          user.id === editingUser.id ? { ...formData, id: editingUser.id } as UserInfo : user
        )
      );
    }

    setSaveSuccess(true);
    setTimeout(() => setSaveSuccess(false), 3000);
    handleCloseDialog();
  };

  const handleDelete = (id: string) => {
    if (!window.confirm('Are you sure you want to delete this user? This action cannot be undone.')) {
      return;
    }

    // TODO: API call to delete user
    console.log('Deleting user:', id);
    setUsers(users.filter((user) => user.id !== id));

    setSaveSuccess(true);
    setTimeout(() => setSaveSuccess(false), 3000);
  };

  const handleSendTestAlert = (userId: string) => {
    // TODO: API call to send test alert
    console.log('Sending test alert to user:', userId);
    alert('Test alert sent successfully!');
  };

  const handleSendNotificationToAll = () => {
    setOpenNotifyDialog(true);
  };

  const handleConfirmSendToAll = () => {
    // Get users to notify based on filter
    const usersToNotify = filteredUsers.filter(user => user.receiveAlerts);
    
    // TODO: API call to send notifications to all users
    console.log(`Sending notifications to ${usersToNotify.length} users:`, usersToNotify);
    
    alert(
      `Notification sent successfully to ${usersToNotify.length} user(s)!\n\n` +
      `Location: ${selectedLocation === 'all' ? 'All Locations' : selectedLocation}\n` +
      `Users notified: ${usersToNotify.map(u => u.name).join(', ')}`
    );
    
    setOpenNotifyDialog(false);
  };

  const handleExportToCSV = () => {
    // Prepare CSV data
    const csvHeader = ['Name', 'Email', 'Phone', 'Location', 'Alert Status', 'Alert Types', 'Registered'];
    const csvRows = filteredUsers.map(user => [
      user.name,
      user.email,
      user.phone,
      user.location,
      user.receiveAlerts ? 'Enabled' : 'Disabled',
      user.alertTypes.join('; '),
      user.isRegistered ? 'Yes' : 'No'
    ]);

    // Create CSV content
    const csvContent = [
      csvHeader.join(','),
      ...csvRows.map(row => row.map(cell => `"${cell}"`).join(','))
    ].join('\n');

    // Create blob and download
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    const url = URL.createObjectURL(blob);
    
    link.setAttribute('href', url);
    link.setAttribute('download', `user_info_${selectedLocation === 'all' ? 'all_locations' : selectedLocation.replace(/\s+/g, '_')}_${new Date().toISOString().split('T')[0]}.csv`);
    link.style.visibility = 'hidden';
    
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  const handleImportCSV = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    const reader = new FileReader();
    reader.onload = (e) => {
      try {
        const text = e.target?.result as string;
        const lines = text.split('\n').filter(line => line.trim());
        
        if (lines.length < 2) {
          setUploadError('CSV file is empty or invalid');
          return;
        }

        // Skip header line
        const dataLines = lines.slice(1);
        const importedUsers: UserInfo[] = [];

        dataLines.forEach((line, index) => {
          // Parse CSV line (handle quoted values)
          const values = line.match(/(".*?"|[^",\s]+)(?=\s*,|\s*$)/g)?.map(val => val.replace(/^"|"$/g, '').trim()) || [];
          
          if (values.length >= 7) {
            const newUser: UserInfo = {
              id: `imported_${Date.now()}_${index}`,
              name: values[0] || '',
              email: values[1] || '',
              phone: values[2] || '',
              location: values[3] || '',
              receiveAlerts: values[4]?.toLowerCase() === 'enabled',
              alertTypes: values[5] ? values[5].split(';').map(t => t.trim()) : [],
              isRegistered: values[6]?.toLowerCase() === 'yes',
              latitude: 0,
              longitude: 0,
            };
            importedUsers.push(newUser);
          }
        });

        if (importedUsers.length > 0) {
          setUsers([...users, ...importedUsers]);
          setSaveSuccess(true);
          setTimeout(() => setSaveSuccess(false), 3000);
          setUploadError('');
        } else {
          setUploadError('No valid user data found in CSV file');
        }
      } catch (error) {
        setUploadError('Error parsing CSV file. Please check the format.');
        console.error('CSV parsing error:', error);
      }
    };

    reader.readAsText(file);
    // Reset input
    event.target.value = '';
  };

  // Filter users by location
  const filteredUsers = selectedLocation === 'all' 
    ? users 
    : users.filter(user => user.location === selectedLocation);

  // Group users by location for display
  const usersByLocation = users.reduce((acc, user) => {
    if (!acc[user.location]) {
      acc[user.location] = [];
    }
    acc[user.location].push(user);
    return acc;
  }, {} as Record<string, UserInfo[]>);

  return (
    <Box
      sx={{
        height: '100%',
        overflow: 'auto',
        p: 3,
      }}
    >
      {/* Send Notification Button - Top Bar */}
      <Box sx={{ mb: 3 }}>
        <Button
          variant="contained"
          startIcon={<Send />}
          onClick={handleSendNotificationToAll}
          fullWidth
          sx={{
            background: 'linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)',
            py: 1.5,
            fontSize: '1rem',
            fontWeight: 600,
            boxShadow: '0 4px 12px rgba(67, 233, 123, 0.3)',
            '&:hover': {
              boxShadow: '0 6px 16px rgba(67, 233, 123, 0.4)',
            },
          }}
        >
          📢 Send Notification to All Users
        </Button>
      </Box>

      {/* Header */}
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Box>
          <Typography variant="h4" fontWeight={700} gutterBottom>
            👥 User Info Management
          </Typography>
          <Typography variant="body1" color="text.secondary">
            Manage user information for sending alert notifications to non-registered users
          </Typography>
        </Box>
        <Box sx={{ display: 'flex', gap: 2 }}>
          <Button
            variant="outlined"
            component="label"
            startIcon={<Upload />}
            sx={{
              borderColor: '#43e97b',
              color: '#43e97b',
              '&:hover': {
                borderColor: '#38f9d7',
                backgroundColor: 'rgba(67, 233, 123, 0.1)',
              },
            }}
          >
            Import CSV
            <input
              type="file"
              accept=".csv"
              hidden
              onChange={handleImportCSV}
            />
          </Button>
          <Button
            variant="outlined"
            startIcon={<Download />}
            onClick={handleExportToCSV}
            sx={{
              borderColor: '#667eea',
              color: '#667eea',
              '&:hover': {
                borderColor: '#764ba2',
                backgroundColor: 'rgba(102, 126, 234, 0.1)',
              },
            }}
          >
            Export CSV
          </Button>
          <Button
            variant="contained"
            startIcon={<Add />}
            onClick={() => handleOpenDialog(null)}
            sx={{
              background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
            }}
          >
            Add User
          </Button>
        </Box>
      </Box>

      {saveSuccess && (
        <Alert severity="success" sx={{ mb: 3 }}>
          Changes saved successfully!
        </Alert>
      )}

      {uploadError && (
        <Alert severity="error" sx={{ mb: 3 }} onClose={() => setUploadError('')}>
          {uploadError}
        </Alert>
      )}

      {/* Location Filter */}
      <Paper sx={{ p: 3, mb: 3 }}>
        <Grid container spacing={2} alignItems="center">
          <Grid item xs={12}>
            <FormControl fullWidth>
              <InputLabel>Filter by Location</InputLabel>
              <Select
                value={selectedLocation}
                label="Filter by Location"
                onChange={(e) => setSelectedLocation(e.target.value)}
              >
                <MenuItem value="all">All Locations</MenuItem>
                {locations.map((location) => (
                  <MenuItem key={location} value={location}>
                    📍 {location}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
          </Grid>
        </Grid>
        
        {/* Location Stats */}
        <Grid container spacing={2} sx={{ mt: 2 }}>
          <Grid item xs={6} md={3}>
            <Box sx={{ textAlign: 'center', p: 2, borderRadius: 2, background: '#f5f7fa' }}>
              <Typography variant="h4" fontWeight={700} color="primary">
                {locations.length}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Locations
              </Typography>
            </Box>
          </Grid>
          <Grid item xs={6} md={3}>
            <Box sx={{ textAlign: 'center', p: 2, borderRadius: 2, background: '#f5f7fa' }}>
              <Typography variant="h4" fontWeight={700} color="success.main">
                {filteredUsers.length}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Users
              </Typography>
            </Box>
          </Grid>
          <Grid item xs={6} md={3}>
            <Box sx={{ textAlign: 'center', p: 2, borderRadius: 2, background: '#f5f7fa' }}>
              <Typography variant="h4" fontWeight={700} color="error.main">
                {filteredUsers.filter((u) => u.receiveAlerts).length}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Alert Enabled
              </Typography>
            </Box>
          </Grid>
          <Grid item xs={6} md={3}>
            <Box sx={{ textAlign: 'center', p: 2, borderRadius: 2, background: '#f5f7fa' }}>
              <Typography variant="h4" fontWeight={700} color="warning.main">
                {filteredUsers.filter((u) => !u.isRegistered).length}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Not Registered
              </Typography>
            </Box>
          </Grid>
        </Grid>
      </Paper>

      {/* User Table */}
      <Paper>
        <TableContainer>
          <Table>
            <TableHead>
              <TableRow sx={{ background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' }}>
                <TableCell sx={{ color: 'white', fontWeight: 600 }}>Name</TableCell>
                <TableCell sx={{ color: 'white', fontWeight: 600 }}>Email</TableCell>
                <TableCell sx={{ color: 'white', fontWeight: 600 }}>Phone</TableCell>
                <TableCell sx={{ color: 'white', fontWeight: 600 }}>Location</TableCell>
                <TableCell sx={{ color: 'white', fontWeight: 600 }}>Alert Status</TableCell>
                <TableCell sx={{ color: 'white', fontWeight: 600 }}>Registered</TableCell>
                <TableCell sx={{ color: 'white', fontWeight: 600 }}>Actions</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {filteredUsers.map((user) => (
                <TableRow key={user.id} hover>
                  <TableCell>
                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                      <Person sx={{ color: '#667eea' }} />
                      <Typography fontWeight={600}>{user.name}</Typography>
                    </Box>
                  </TableCell>
                  <TableCell>
                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                      <Email sx={{ fontSize: 18, color: 'text.secondary' }} />
                      {user.email}
                    </Box>
                  </TableCell>
                  <TableCell>
                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                      <Phone sx={{ fontSize: 18, color: 'text.secondary' }} />
                      {user.phone}
                    </Box>
                  </TableCell>
                  <TableCell>
                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                      <LocationOn sx={{ fontSize: 18, color: 'error.main' }} />
                      {user.location}
                    </Box>
                  </TableCell>
                  <TableCell>
                    {user.receiveAlerts ? (
                      <Chip
                        icon={<NotificationsActive />}
                        label="Enabled"
                        color="success"
                        size="small"
                      />
                    ) : (
                      <Chip label="Disabled" color="default" size="small" />
                    )}
                  </TableCell>
                  <TableCell>
                    {user.isRegistered ? (
                      <Chip label="Yes" color="primary" size="small" />
                    ) : (
                      <Chip label="No" color="warning" size="small" />
                    )}
                  </TableCell>
                  <TableCell>
                    <Box sx={{ display: 'flex', gap: 1 }}>
                      <IconButton size="small" color="primary" onClick={() => handleOpenDialog(user)}>
                        <Edit />
                      </IconButton>
                      <IconButton size="small" color="error" onClick={() => handleDelete(user.id)}>
                        <Delete />
                      </IconButton>
                      <IconButton
                        size="small"
                        color="success"
                        onClick={() => handleSendTestAlert(user.id)}
                      >
                        <NotificationsActive />
                      </IconButton>
                    </Box>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      </Paper>

      {/* Add/Edit Dialog */}
      <Dialog open={openDialog} onClose={handleCloseDialog} maxWidth="md" fullWidth>
        <DialogTitle>
          {editingUser ? 'Edit User' : 'Add New User'}
        </DialogTitle>
        <DialogContent sx={{ mt: 2 }}>
          <Grid container spacing={2}>
            <Grid item xs={12}>
              <TextField
                fullWidth
                label="Full Name"
                value={formData.name || ''}
                onChange={(e) => handleFormChange('name', e.target.value)}
                placeholder="e.g., John Doe"
                required
              />
            </Grid>
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                label="Email Address"
                type="email"
                value={formData.email || ''}
                onChange={(e) => handleFormChange('email', e.target.value)}
                placeholder="john@example.com"
                required
              />
            </Grid>
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                label="Phone Number"
                value={formData.phone || ''}
                onChange={(e) => handleFormChange('phone', e.target.value)}
                placeholder="+91-98765-43210"
                required
              />
            </Grid>
            <Grid item xs={12}>
              <TextField
                fullWidth
                label="Location"
                value={formData.location || ''}
                onChange={(e) => handleFormChange('location', e.target.value)}
                placeholder="e.g., Downtown Delhi"
                required
              />
            </Grid>
            <Grid item xs={12}>
              <FormControl fullWidth>
                <InputLabel>Alert Types</InputLabel>
                <Select
                  multiple
                  value={formData.alertTypes || []}
                  label="Alert Types"
                  onChange={(e) => handleFormChange('alertTypes', e.target.value)}
                  renderValue={(selected) => (
                    <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5 }}>
                      {(selected as string[]).map((value) => (
                        <Chip key={value} label={value} size="small" />
                      ))}
                    </Box>
                  )}
                >
                  <MenuItem value="earthquake">🏚️ Earthquake</MenuItem>
                  <MenuItem value="flood">🌊 Flood</MenuItem>
                  <MenuItem value="fire">🔥 Fire</MenuItem>
                  <MenuItem value="cyclone">🌀 Cyclone</MenuItem>
                  <MenuItem value="tsunami">🌊 Tsunami</MenuItem>
                  <MenuItem value="landslide">⛰️ Landslide</MenuItem>
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12}>
              <FormControl fullWidth>
                <InputLabel>Receive Alerts</InputLabel>
                <Select
                  value={formData.receiveAlerts ? 'yes' : 'no'}
                  label="Receive Alerts"
                  onChange={(e) => handleFormChange('receiveAlerts', e.target.value === 'yes')}
                >
                  <MenuItem value="yes">Yes - Send alerts to this user</MenuItem>
                  <MenuItem value="no">No - Do not send alerts</MenuItem>
                </Select>
              </FormControl>
            </Grid>
          </Grid>
        </DialogContent>
        <DialogActions>
          <Button onClick={handleCloseDialog} startIcon={<Cancel />}>
            Cancel
          </Button>
          <Button
            onClick={handleSave}
            variant="contained"
            startIcon={<Save />}
            sx={{ background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' }}
            disabled={!formData.name || !formData.email || !formData.phone}
          >
            Save
          </Button>
        </DialogActions>
      </Dialog>

      {/* Send Notification to All Confirmation Dialog */}
      <Dialog open={openNotifyDialog} onClose={() => setOpenNotifyDialog(false)} maxWidth="sm" fullWidth>
        <DialogTitle>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <NotificationsActive sx={{ color: '#43e97b', fontSize: 28 }} />
            <Typography variant="h6" fontWeight={600}>
              Send Notification to All Users
            </Typography>
          </Box>
        </DialogTitle>
        <DialogContent>
          <Box sx={{ py: 2 }}>
            <Alert severity="warning" sx={{ mb: 2 }}>
              You are about to send a notification to multiple users. Please confirm.
            </Alert>
            <Typography variant="body1" gutterBottom>
              <strong>Location Filter:</strong> {selectedLocation === 'all' ? 'All Locations' : selectedLocation}
            </Typography>
            <Typography variant="body1" gutterBottom>
              <strong>Total Users:</strong> {filteredUsers.length}
            </Typography>
            <Typography variant="body1" gutterBottom>
              <strong>Users with Alerts Enabled:</strong> {filteredUsers.filter(u => u.receiveAlerts).length}
            </Typography>
            <Typography variant="body2" color="text.secondary" sx={{ mt: 2 }}>
              Only users with "Receive Alerts" enabled will receive the notification.
            </Typography>
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setOpenNotifyDialog(false)} startIcon={<Cancel />}>
            Cancel
          </Button>
          <Button
            onClick={handleConfirmSendToAll}
            variant="contained"
            startIcon={<Send />}
            sx={{ background: 'linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)' }}
          >
            Confirm & Send
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default UserInfoManagement;
