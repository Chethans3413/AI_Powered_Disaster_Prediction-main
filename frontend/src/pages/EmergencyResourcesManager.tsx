import React, { useState, useEffect } from 'react';
import {
  Box,
  Paper,
  Typography,
  Grid,
  Card,
  CardContent,
  Button,
  IconButton,
  TextField,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Tabs,
  Tab,
  Chip,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  ListItemSecondaryAction,
  Divider,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  Alert,
  Autocomplete,
  Stack,
  Tooltip,
  Badge,
} from '@mui/material';
import {
  Add,
  Edit,
  Delete,
  LocationOn,
  Phone,
  LocalHospital,
  Map,
  People,
  Save,
  Cancel,
  Visibility,
  VisibilityOff,
  DragIndicator,
  Warning,
  CheckCircle,
  Download,
  Upload,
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

interface Location {
  id: string;
  name: string;
  latitude: number;
  longitude: number;
  district: string;
  state: string;
}

interface Camp {
  id: string;
  locationId: string;
  name: string;
  capacity: number;
  currentOccupancy: number;
  contactPhone: string;
  facilities: string[];
  status: 'active' | 'inactive' | 'full' | 'closed';
  address: string;
}

interface Contact {
  id: string;
  locationId: string;
  name: string;
  phone: string;
  type: 'ambulance' | 'fire' | 'police' | 'disaster' | 'hospital' | 'other';
  priority: number;
  description: string;
  isActive: boolean;
}

interface SafetyContent {
  id: string;
  locationId: string;
  disasterType: string;
  title: string;
  content: string;
  isPublished: boolean;
  publishAt?: string | null;
  expiresAt?: string | null;
  regions?: string[];
}

const EmergencyResourcesManager: React.FC = () => {
  const [activeTab, setActiveTab] = useState(0);
  const [selectedLocation, setSelectedLocation] = useState<string>('all');
  const [locations, setLocations] = useState<Location[]>([
    {
      id: 'loc1',
      name: 'Downtown Delhi',
      latitude: 28.6139,
      longitude: 77.2090,
      district: 'Central Delhi',
      state: 'Delhi',
    },
    {
      id: 'loc2',
      name: 'South Mumbai',
      latitude: 18.9220,
      longitude: 72.8347,
      district: 'Mumbai',
      state: 'Maharashtra',
    },
  ]);

  const [camps, setCamps] = useState<Camp[]>([
    {
      id: 'camp1',
      locationId: 'loc1',
      name: 'Central Relief Camp',
      capacity: 500,
      currentOccupancy: 120,
      contactPhone: '+91-11-2345-6789',
      facilities: ['medical', 'food', 'shelter', 'water'],
      status: 'active',
      address: 'Near Central Park, Delhi',
    },
  ]);

  const [contacts, setContacts] = useState<Contact[]>([
    {
      id: 'contact1',
      locationId: 'loc1',
      name: 'Emergency Ambulance Service',
      phone: '102',
      type: 'ambulance',
      priority: 1,
      description: '24/7 Emergency Medical Response',
      isActive: true,
    },
    {
      id: 'contact2',
      locationId: 'loc1',
      name: 'Fire Department',
      phone: '101',
      type: 'fire',
      priority: 2,
      description: 'Fire and Rescue Services',
      isActive: true,
    },
  ]);

  const [safetyContents, setSafetyContents] = useState<SafetyContent[]>([
    {
      id: 'safety1',
      locationId: 'loc1',
      disasterType: 'earthquake',
      title: 'Earthquake Safety - Downtown Delhi',
      content: 'Drop, Cover, and Hold On...',
      isPublished: true,
    },
  ]);

  const [openDialog, setOpenDialog] = useState(false);
  const [dialogType, setDialogType] = useState<'location' | 'camp' | 'contact' | 'safety'>('location');
  const [editingItem, setEditingItem] = useState<any>(null);
  const [saveSuccess, setSaveSuccess] = useState(false);
  const [uploadError, setUploadError] = useState<string>('');

  useEffect(() => {
    const loadAll = async () => {
      try {
        const [locs, campsRes, contactsRes, safetyRes] = await Promise.all([
          adminAPI.getLocations(),
          adminAPI.getCamps(),
          adminAPI.getContacts(),
          adminAPI.getSafetyContent(),
        ]);

        setLocations(
          (locs || []).map((l: any) => ({
            id: l.id,
            name: l.name,
            latitude: l.latitude,
            longitude: l.longitude,
            district: l.district,
            state: l.state,
          }))
        );

        setCamps(
          (campsRes || []).map((c: any) => ({
            id: c.id,
            locationId: c.location_id,
            name: c.name,
            capacity: Number(c.capacity) || 0,
            currentOccupancy: Number(c.current_occupancy) || 0,
            contactPhone: c.contact_phone,
            facilities: Array.isArray(c.facilities) ? c.facilities : [],
            status: (c.status as any) || 'active',
            address: c.address,
          }))
        );

        setContacts(
          (contactsRes || []).map((ct: any) => ({
            id: ct.id,
            locationId: ct.location_id,
            name: ct.name,
            phone: ct.phone,
            type: ct.type,
            priority: Number(ct.priority) || 1,
            description: ct.description || '',
            isActive: Boolean(ct.is_active),
          }))
        );

        setSafetyContents(
          (safetyRes || []).map((s: any) => ({
            id: s.id,
            locationId: s.location_id,
            disasterType: s.disaster_type,
            title: s.title,
            content: s.content,
            isPublished: Boolean(s.is_published),
            publishAt: s.publish_at || null,
            expiresAt: s.expires_at || null,
            regions: Array.isArray(s.regions) ? s.regions : [],
          }))
        );
      } catch (e) {
        // Keep local seed data if backend empty/unavailable
      }
    };

    loadAll();
  }, []);

  // Filter data by location
  const filteredCamps = selectedLocation === 'all'
    ? camps
    : camps.filter(camp => camp.locationId === selectedLocation);

  const filteredContacts = selectedLocation === 'all'
    ? contacts
    : contacts.filter(contact => contact.locationId === selectedLocation);

  const filteredSafety = selectedLocation === 'all'
    ? safetyContents
    : safetyContents.filter(content => content.locationId === selectedLocation);

  // Form state
  const [formData, setFormData] = useState<any>({});

  const handleOpenDialog = (type: 'location' | 'camp' | 'contact' | 'safety', item: any = null) => {
    setDialogType(type);
    setEditingItem(item);
    
    // Initialize form data based on type
    if (item) {
      if (type === 'safety') {
        setFormData({
          ...item,
          // Convert ISO timestamps to datetime-local (YYYY-MM-DDTHH:MM)
          publishAt: item.publishAt ? String(item.publishAt).slice(0, 16) : '',
          expiresAt: item.expiresAt ? String(item.expiresAt).slice(0, 16) : '',
          regions: Array.isArray(item.regions) ? item.regions : [],
        });
      } else {
        setFormData({ ...item });
      }
    } else {
      // Default values for new items
      switch (type) {
        case 'location':
          setFormData({
            name: '',
            latitude: '',
            longitude: '',
            district: '',
            state: '',
          });
          break;
        case 'camp':
          setFormData({
            locationId: selectedLocation !== 'all' ? selectedLocation : '',
            name: '',
            capacity: '',
            currentOccupancy: '',
            contactPhone: '',
            facilities: [],
            status: 'active',
            address: '',
          });
          break;
        case 'contact':
          setFormData({
            locationId: selectedLocation !== 'all' ? selectedLocation : '',
            name: '',
            phone: '',
            type: 'ambulance',
            priority: 1,
            description: '',
            isActive: true,
          });
          break;
        case 'safety':
          setFormData({
            locationId: selectedLocation !== 'all' ? selectedLocation : '',
            disasterType: '',
            title: '',
            content: '',
            isPublished: false,
            publishAt: '',
            expiresAt: '',
            regions: [],
          });
          break;
      }
    }
    setOpenDialog(true);
  };

  const handleCloseDialog = () => {
    setOpenDialog(false);
    setEditingItem(null);
    setFormData({});
  };

  const handleFormChange = (field: string, value: any) => {
    setFormData((prev: any) => ({ ...prev, [field]: value }));
  };

  const handleSave = () => {
    // TODO: API call to save data
    console.log('Saving:', dialogType, formData);
    
    if (!editingItem) {
      // CREATE: Add new item
      const newId = Date.now().toString();
      switch (dialogType) {
        case 'location':
          (async () => {
            const payload = {
              id: newId,
              name: formData.name || '',
              district: formData.district || '',
              state: formData.state || '',
              latitude: Number(formData.latitude) || 0,
              longitude: Number(formData.longitude) || 0,
            };
            try { await adminAPI.createLocation(payload as any); } catch {}
            setLocations([...locations, { ...payload } as any]);
          })();
          break;
        case 'camp':
          (async () => {
            const payload = {
              id: newId,
              location_id: formData.locationId,
              name: formData.name || '',
              address: formData.address || '',
              capacity: Number(formData.capacity) || 0,
              current_occupancy: Number(formData.currentOccupancy) || 0,
              contact_phone: formData.contactPhone || '',
              facilities: Array.isArray(formData.facilities) ? formData.facilities : [],
              status: formData.status || 'active',
            };
            try { await adminAPI.createCamp(payload as any); } catch {}
            setCamps([...camps, {
              id: payload.id,
              locationId: payload.location_id,
              name: payload.name,
              capacity: payload.capacity,
              currentOccupancy: payload.current_occupancy,
              contactPhone: payload.contact_phone,
              facilities: payload.facilities,
              status: payload.status as any,
              address: payload.address,
            }]);
          })();
          break;
        case 'contact':
          (async () => {
            const payload = {
              id: newId,
              location_id: formData.locationId,
              name: formData.name || '',
              phone: formData.phone || '',
              type: formData.type || 'other',
              description: formData.description || '',
              priority: Number(formData.priority) || 1,
              is_active: Boolean(formData.isActive !== false),
            };
            try { await adminAPI.createContact(payload as any); } catch {}
            setContacts([...contacts, {
              id: payload.id,
              locationId: payload.location_id,
              name: payload.name,
              phone: payload.phone,
              type: payload.type,
              priority: payload.priority,
              description: payload.description,
              isActive: payload.is_active,
            }]);
          })();
          break;
        case 'safety':
          (async () => {
            const payload = {
              id: newId,
              location_id: formData.locationId,
              disaster_type: formData.disasterType || '',
              title: formData.title || '',
              content: formData.content || '',
              is_published: Boolean(formData.isPublished),
              publish_at: formData.publishAt ? new Date(formData.publishAt).toISOString() : null,
              expires_at: formData.expiresAt ? new Date(formData.expiresAt).toISOString() : null,
              regions: Array.isArray(formData.regions) ? formData.regions : [],
            };
            try { await adminAPI.createSafetyContent(payload as any); } catch {}
            setSafetyContents([...safetyContents, {
              id: payload.id,
              locationId: payload.location_id,
              disasterType: payload.disaster_type,
              title: payload.title,
              content: payload.content,
              isPublished: payload.is_published,
              publishAt: payload.publish_at,
              expiresAt: payload.expires_at,
              regions: payload.regions,
            }]);
          })();
          break;
      }
    } else {
      // UPDATE: Edit existing item
      switch (dialogType) {
        case 'location':
          (async () => {
            const payload = {
              id: editingItem.id,
              name: formData.name || '',
              district: formData.district || '',
              state: formData.state || '',
              latitude: Number(formData.latitude) || 0,
              longitude: Number(formData.longitude) || 0,
            };
            try { await adminAPI.updateLocation(editingItem.id, payload as any); } catch {}
            setLocations(locations.map(loc => 
              loc.id === editingItem.id ? { ...payload } as any : loc
            ));
          })();
          break;
        case 'camp':
          (async () => {
            const payload = {
              id: editingItem.id,
              location_id: formData.locationId,
              name: formData.name || '',
              address: formData.address || '',
              capacity: Number(formData.capacity) || 0,
              current_occupancy: Number(formData.currentOccupancy) || 0,
              contact_phone: formData.contactPhone || '',
              facilities: Array.isArray(formData.facilities) ? formData.facilities : [],
              status: formData.status || 'active',
            };
            try { await adminAPI.updateCamp(editingItem.id, payload as any); } catch {}
            setCamps(camps.map(camp => 
              camp.id === editingItem.id ? {
                id: payload.id,
                locationId: payload.location_id,
                name: payload.name,
                capacity: payload.capacity,
                currentOccupancy: payload.current_occupancy,
                contactPhone: payload.contact_phone,
                facilities: payload.facilities,
                status: payload.status as any,
                address: payload.address,
              } : camp
            ));
          })();
          break;
        case 'contact':
          (async () => {
            const payload = {
              id: editingItem.id,
              location_id: formData.locationId,
              name: formData.name || '',
              phone: formData.phone || '',
              type: formData.type || 'other',
              description: formData.description || '',
              priority: Number(formData.priority) || 1,
              is_active: Boolean(formData.isActive !== false),
            };
            try { await adminAPI.updateContact(editingItem.id, payload as any); } catch {}
            setContacts(contacts.map(contact => 
              contact.id === editingItem.id ? {
                id: payload.id,
                locationId: payload.location_id,
                name: payload.name,
                phone: payload.phone,
                type: payload.type,
                priority: payload.priority,
                description: payload.description,
                isActive: payload.is_active,
              } : contact
            ));
          })();
          break;
        case 'safety':
          (async () => {
            const payload = {
              id: editingItem.id,
              location_id: formData.locationId,
              disaster_type: formData.disasterType || '',
              title: formData.title || '',
              content: formData.content || '',
              is_published: Boolean(formData.isPublished),
              publish_at: formData.publishAt ? new Date(formData.publishAt).toISOString() : null,
              expires_at: formData.expiresAt ? new Date(formData.expiresAt).toISOString() : null,
              regions: Array.isArray(formData.regions) ? formData.regions : [],
            };
            try { await adminAPI.updateSafetyContent(editingItem.id, payload as any); } catch {}
            setSafetyContents(safetyContents.map(content => 
              content.id === editingItem.id ? {
                id: payload.id,
                locationId: payload.location_id,
                disasterType: payload.disaster_type,
                title: payload.title,
                content: payload.content,
                isPublished: payload.is_published,
                publishAt: payload.publish_at,
                expiresAt: payload.expires_at,
                regions: payload.regions,
              } : content
            ));
          })();
          break;
      }
    }
    
    setSaveSuccess(true);
    setTimeout(() => setSaveSuccess(false), 3000);
    handleCloseDialog();
  };

  const handleDelete = (type: 'location' | 'camp' | 'contact' | 'safety', id: string) => {
    // Show confirmation dialog
    if (!window.confirm(`Are you sure you want to delete this ${type}? This action cannot be undone.`)) {
      return;
    }

    // TODO: API call to delete data
    console.log('Deleting:', type, id);
    (async () => {
      try {
        if (type === 'location') await adminAPI.deleteLocation(id);
        if (type === 'camp') await adminAPI.deleteCamp(id);
        if (type === 'contact') await adminAPI.deleteContact(id);
        if (type === 'safety') await adminAPI.deleteSafetyContent(id);
      } catch {}
    })();
    
    switch (type) {
      case 'location':
        setLocations(locations.filter(loc => loc.id !== id));
        // Also delete associated camps, contacts, and safety content
        setCamps(camps.filter(camp => camp.locationId !== id));
        setContacts(contacts.filter(contact => contact.locationId !== id));
        setSafetyContents(safetyContents.filter(content => content.locationId !== id));
        break;
      case 'camp':
        setCamps(camps.filter(camp => camp.id !== id));
        break;
      case 'contact':
        setContacts(contacts.filter(contact => contact.id !== id));
        break;
      case 'safety':
        setSafetyContents(safetyContents.filter(content => content.id !== id));
        break;
    }
    
    setSaveSuccess(true);
    setTimeout(() => setSaveSuccess(false), 3000);
  };

  const handleExportToCSV = () => {
    let csvContent = '';
    let filename = '';

    if (activeTab === 0) {
      // Export Relief Camps
      const filteredCamps = selectedLocation === 'all' ? camps : camps.filter(c => c.locationId === selectedLocation);
      const csvHeader = ['Name', 'Location', 'Address', 'Capacity', 'Current Occupancy', 'Status', 'Contact Phone', 'Facilities'];
      const csvRows = filteredCamps.map(camp => [
        camp.name,
        getLocationName(camp.locationId),
        camp.address,
        camp.capacity.toString(),
        camp.currentOccupancy.toString(),
        camp.status,
        camp.contactPhone,
        camp.facilities.join('; ')
      ]);
      csvContent = [csvHeader.join(','), ...csvRows.map(row => row.map(cell => `"${cell}"`).join(','))].join('\n');
      filename = `relief_camps_${selectedLocation === 'all' ? 'all_locations' : getLocationName(selectedLocation).replace(/\s+/g, '_')}_${new Date().toISOString().split('T')[0]}.csv`;
    } else if (activeTab === 1) {
      // Export Emergency Contacts
      const filteredContacts = selectedLocation === 'all' ? contacts : contacts.filter(c => c.locationId === selectedLocation);
      const csvHeader = ['Name', 'Location', 'Phone', 'Type', 'Description', 'Priority', 'Active'];
      const csvRows = filteredContacts.map(contact => [
        contact.name,
        getLocationName(contact.locationId),
        contact.phone,
        contact.type,
        contact.description,
        contact.priority.toString(),
        contact.isActive ? 'Yes' : 'No'
      ]);
      csvContent = [csvHeader.join(','), ...csvRows.map(row => row.map(cell => `"${cell}"`).join(','))].join('\n');
      filename = `emergency_contacts_${selectedLocation === 'all' ? 'all_locations' : getLocationName(selectedLocation).replace(/\s+/g, '_')}_${new Date().toISOString().split('T')[0]}.csv`;
    } else if (activeTab === 2) {
      // Export Safety Content
      const filteredSafety = selectedLocation === 'all' ? safetyContents : safetyContents.filter(c => c.locationId === selectedLocation);
      const csvHeader = ['Title', 'Location', 'Disaster Type', 'Content', 'Published'];
      const csvRows = filteredSafety.map(content => [
        content.title,
        getLocationName(content.locationId),
        content.disasterType,
        content.content,
        content.isPublished ? 'Yes' : 'No'
      ]);
      csvContent = [csvHeader.join(','), ...csvRows.map(row => row.map(cell => `"${cell}"`).join(','))].join('\n');
      filename = `safety_content_${selectedLocation === 'all' ? 'all_locations' : getLocationName(selectedLocation).replace(/\s+/g, '_')}_${new Date().toISOString().split('T')[0]}.csv`;
    } else if (activeTab === 3) {
      // Export Locations
      const csvHeader = ['Name', 'District', 'State', 'Latitude', 'Longitude'];
      const csvRows = locations.map(location => [
        location.name,
        location.district,
        location.state,
        location.latitude.toString(),
        location.longitude.toString()
      ]);
      csvContent = [csvHeader.join(','), ...csvRows.map(row => row.map(cell => `"${cell}"`).join(','))].join('\n');
      filename = `locations_${new Date().toISOString().split('T')[0]}.csv`;
    }

    // Create blob and download
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    const url = URL.createObjectURL(blob);
    
    link.setAttribute('href', url);
    link.setAttribute('download', filename);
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
        
        if (activeTab === 0) {
          // Import Relief Camps
          const importedCamps: Camp[] = [];
          dataLines.forEach((line, index) => {
            const values = line.match(/(".*?"|[^",\s]+)(?=\s*,|\s*$)/g)?.map(val => val.replace(/^"|"$/g, '').trim()) || [];
            if (values.length >= 7) {
              // Find location by name
              const locationName = values[1];
              const location = locations.find(loc => loc.name === locationName);
              
              const newCamp: Camp = {
                id: `imported_camp_${Date.now()}_${index}`,
                name: values[0] || '',
                locationId: location?.id || locations[0]?.id || '',
                address: values[2] || '',
                capacity: parseInt(values[3]) || 0,
                currentOccupancy: parseInt(values[4]) || 0,
                status: values[5] as 'active' | 'inactive' | 'full' | 'closed' || 'active',
                contactPhone: values[6] || '',
                facilities: values[7] ? values[7].split(';').map(f => f.trim()) : [],
              };
              importedCamps.push(newCamp);
            }
          });
          if (importedCamps.length > 0) {
            setCamps([...camps, ...importedCamps]);
            setSaveSuccess(true);
            setTimeout(() => setSaveSuccess(false), 3000);
            setUploadError('');
          }
        } else if (activeTab === 1) {
          // Import Emergency Contacts
          const importedContacts: Contact[] = [];
          dataLines.forEach((line, index) => {
            const values = line.match(/(".*?"|[^",\s]+)(?=\s*,|\s*$)/g)?.map(val => val.replace(/^"|"$/g, '').trim()) || [];
            if (values.length >= 6) {
              const locationName = values[1];
              const location = locations.find(loc => loc.name === locationName);
              
              const newContact: Contact = {
                id: `imported_contact_${Date.now()}_${index}`,
                name: values[0] || '',
                locationId: location?.id || locations[0]?.id || '',
                phone: values[2] || '',
                type: values[3] as 'ambulance' | 'fire' | 'police' | 'disaster' | 'hospital' | 'other' || 'other',
                description: values[4] || '',
                priority: parseInt(values[5]) || 1,
                isActive: values[6]?.toLowerCase() === 'yes',
              };
              importedContacts.push(newContact);
            }
          });
          if (importedContacts.length > 0) {
            setContacts([...contacts, ...importedContacts]);
            setSaveSuccess(true);
            setTimeout(() => setSaveSuccess(false), 3000);
            setUploadError('');
          }
        } else if (activeTab === 2) {
          // Import Safety Content
          const importedSafety: SafetyContent[] = [];
          dataLines.forEach((line, index) => {
            const values = line.match(/(".*?"|[^",\s]+)(?=\s*,|\s*$)/g)?.map(val => val.replace(/^"|"$/g, '').trim()) || [];
            if (values.length >= 4) {
              const locationName = values[1];
              const location = locations.find(loc => loc.name === locationName);
              
              const newSafety: SafetyContent = {
                id: `imported_safety_${Date.now()}_${index}`,
                title: values[0] || '',
                locationId: location?.id || locations[0]?.id || '',
                disasterType: values[2] || 'general',
                content: values[3] || '',
                isPublished: values[4]?.toLowerCase() === 'yes',
              };
              importedSafety.push(newSafety);
            }
          });
          if (importedSafety.length > 0) {
            setSafetyContents([...safetyContents, ...importedSafety]);
            setSaveSuccess(true);
            setTimeout(() => setSaveSuccess(false), 3000);
            setUploadError('');
          }
        } else if (activeTab === 3) {
          // Import Locations
          const importedLocations: Location[] = [];
          dataLines.forEach((line, index) => {
            const values = line.match(/(".*?"|[^",\s]+)(?=\s*,|\s*$)/g)?.map(val => val.replace(/^"|"$/g, '').trim()) || [];
            if (values.length >= 5) {
              const newLocation: Location = {
                id: `imported_location_${Date.now()}_${index}`,
                name: values[0] || '',
                district: values[1] || '',
                state: values[2] || '',
                latitude: parseFloat(values[3]) || 0,
                longitude: parseFloat(values[4]) || 0,
              };
              importedLocations.push(newLocation);
            }
          });
          if (importedLocations.length > 0) {
            setLocations([...locations, ...importedLocations]);
            setSaveSuccess(true);
            setTimeout(() => setSaveSuccess(false), 3000);
            setUploadError('');
          }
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

  const getLocationName = (locationId: string) => {
    const location = locations.find(loc => loc.id === locationId);
    return location ? location.name : 'Unknown';
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'active':
        return 'success';
      case 'inactive':
        return 'default';
      case 'full':
        return 'warning';
      case 'closed':
        return 'error';
      default:
        return 'default';
    }
  };

  const getContactTypeIcon = (type: string) => {
    switch (type) {
      case 'ambulance':
        return '🚑';
      case 'fire':
        return '🚒';
      case 'police':
        return '👮';
      case 'disaster':
        return '⚠️';
      case 'hospital':
        return '🏥';
      default:
        return '📞';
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
            🆘 Emergency Resources Manager
          </Typography>
          <Typography variant="body1" color="text.secondary">
            Manage relief camps, emergency contacts, and safety content by location
          </Typography>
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
                  <MenuItem key={location.id} value={location.id}>
                    📍 {location.name} ({location.district}, {location.state})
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
                {filteredCamps.length}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Relief Camps
              </Typography>
            </Box>
          </Grid>
          <Grid item xs={6} md={3}>
            <Box sx={{ textAlign: 'center', p: 2, borderRadius: 2, background: '#f5f7fa' }}>
              <Typography variant="h4" fontWeight={700} color="error.main">
                {filteredContacts.length}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Emergency Contacts
              </Typography>
            </Box>
          </Grid>
          <Grid item xs={6} md={3}>
            <Box sx={{ textAlign: 'center', p: 2, borderRadius: 2, background: '#f5f7fa' }}>
              <Typography variant="h4" fontWeight={700} color="info.main">
                {filteredSafety.length}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Safety Contents
              </Typography>
            </Box>
          </Grid>
        </Grid>
      </Paper>

      {/* Tabs */}
      <Paper sx={{ mb: 3 }}>
        <Tabs
          value={activeTab}
          onChange={(e, newValue) => setActiveTab(newValue)}
          variant="scrollable"
          scrollButtons="auto"
        >
          <Tab icon={<Map />} label="Relief Camps" />
          <Tab icon={<Phone />} label="Emergency Contacts" />
          <Tab icon={<LocalHospital />} label="Safety Content" />
          <Tab icon={<LocationOn />} label="Locations" />
        </Tabs>
      </Paper>

      {/* Tab 1: Relief Camps */}
      <TabPanel value={activeTab} index={0}>
        <Box sx={{ mb: 2, display: 'flex', justifyContent: 'space-between' }}>
          <Typography variant="h6" fontWeight={600}>
            Relief Camps ({filteredCamps.length})
          </Typography>
          <Box sx={{ display: 'flex', gap: 1 }}>
            <Button
              variant="outlined"
              component="label"
              size="small"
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
              Import
              <input
                type="file"
                accept=".csv"
                hidden
                onChange={handleImportCSV}
              />
            </Button>
            <Button
              variant="outlined"
              size="small"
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
              Export
            </Button>
            <Button
              variant="contained"
              startIcon={<Add />}
              onClick={() => handleOpenDialog('camp')}
              sx={{ background: 'linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)' }}
            >
              Add Camp
            </Button>
          </Box>
        </Box>

        <Grid container spacing={3}>
          {filteredCamps.map((camp) => (
            <Grid item xs={12} md={6} key={camp.id}>
              <Card>
                <CardContent>
                  <Box sx={{ display: 'flex', justifyContent: 'between', alignItems: 'start', mb: 2 }}>
                    <Box sx={{ flexGrow: 1 }}>
                      <Typography variant="h6" fontWeight={600} gutterBottom>
                        {camp.name}
                      </Typography>
                      <Chip
                        label={camp.status.toUpperCase()}
                        color={getStatusColor(camp.status) as any}
                        size="small"
                        sx={{ mr: 1 }}
                      />
                      <Chip
                        label={`📍 ${getLocationName(camp.locationId)}`}
                        size="small"
                        variant="outlined"
                      />
                    </Box>
                    <Box>
                      <IconButton size="small" onClick={() => handleOpenDialog('camp', camp)}>
                        <Edit />
                      </IconButton>
                      <IconButton size="small" color="error" onClick={() => handleDelete('camp', camp.id)}>
                        <Delete />
                      </IconButton>
                    </Box>
                  </Box>

                  <Divider sx={{ my: 2 }} />

                  <Grid container spacing={2}>
                    <Grid item xs={6}>
                      <Typography variant="body2" color="text.secondary">
                        Capacity
                      </Typography>
                      <Typography variant="h6" fontWeight={600}>
                        {camp.currentOccupancy}/{camp.capacity}
                      </Typography>
                    </Grid>
                    <Grid item xs={6}>
                      <Typography variant="body2" color="text.secondary">
                        Availability
                      </Typography>
                      <Typography variant="h6" fontWeight={600} color="success.main">
                        {Math.round(((camp.capacity - camp.currentOccupancy) / camp.capacity) * 100)}%
                      </Typography>
                    </Grid>
                  </Grid>

                  <Box sx={{ mt: 2 }}>
                    <Typography variant="body2" color="text.secondary" gutterBottom>
                      Contact
                    </Typography>
                    <Typography variant="body1">
                      📞 {camp.contactPhone}
                    </Typography>
                  </Box>

                  <Box sx={{ mt: 2 }}>
                    <Typography variant="body2" color="text.secondary" gutterBottom>
                      Address
                    </Typography>
                    <Typography variant="body2">{camp.address}</Typography>
                  </Box>

                  <Box sx={{ mt: 2 }}>
                    <Typography variant="body2" color="text.secondary" gutterBottom>
                      Facilities
                    </Typography>
                    <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
                      {camp.facilities.map((facility, idx) => (
                        <Chip key={idx} label={facility} size="small" />
                      ))}
                    </Box>
                  </Box>
                </CardContent>
              </Card>
            </Grid>
          ))}
        </Grid>
      </TabPanel>

      {/* Tab 2: Emergency Contacts */}
      <TabPanel value={activeTab} index={1}>
        <Box sx={{ mb: 2, display: 'flex', justifyContent: 'space-between' }}>
          <Typography variant="h6" fontWeight={600}>
            Emergency Contacts ({filteredContacts.length})
          </Typography>
          <Box sx={{ display: 'flex', gap: 1 }}>
            <Button
              variant="outlined"
              component="label"
              size="small"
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
              Import
              <input
                type="file"
                accept=".csv"
                hidden
                onChange={handleImportCSV}
              />
            </Button>
            <Button
              variant="outlined"
              size="small"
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
              Export
            </Button>
            <Button
              variant="contained"
              startIcon={<Add />}
              onClick={() => handleOpenDialog('contact')}
              sx={{ background: 'linear-gradient(135deg, #fa709a 0%, #fee140 100%)' }}
            >
              Add Contact
            </Button>
          </Box>
        </Box>

        <Paper>
          <List>
            {filteredContacts
              .sort((a, b) => a.priority - b.priority)
              .map((contact, index) => (
                <React.Fragment key={contact.id}>
                  <ListItem>
                    <ListItemIcon>
                      <DragIndicator sx={{ cursor: 'grab' }} />
                    </ListItemIcon>
                    <ListItemIcon sx={{ fontSize: 32 }}>
                      {getContactTypeIcon(contact.type)}
                    </ListItemIcon>
                    <ListItemText
                      primary={
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                          <Typography variant="h6" fontWeight={600}>
                            {contact.name}
                          </Typography>
                          <Chip
                            label={`Priority ${contact.priority}`}
                            size="small"
                            color="primary"
                            variant="outlined"
                          />
                          <Chip
                            label={`📍 ${getLocationName(contact.locationId)}`}
                            size="small"
                            variant="outlined"
                          />
                          {!contact.isActive && (
                            <Chip label="Inactive" size="small" color="default" />
                          )}
                        </Box>
                      }
                      secondary={
                        <Box sx={{ mt: 1 }}>
                          <Typography variant="body1" fontWeight={600} color="primary">
                            📞 {contact.phone}
                          </Typography>
                          <Typography variant="body2" color="text.secondary">
                            {contact.description}
                          </Typography>
                        </Box>
                      }
                    />
                    <ListItemSecondaryAction>
                      <IconButton edge="end" onClick={() => handleOpenDialog('contact', contact)}>
                        <Edit />
                      </IconButton>
                      <IconButton edge="end" color="error" onClick={() => handleDelete('contact', contact.id)}>
                        <Delete />
                      </IconButton>
                    </ListItemSecondaryAction>
                  </ListItem>
                  {index < filteredContacts.length - 1 && <Divider />}
                </React.Fragment>
              ))}
          </List>
        </Paper>
      </TabPanel>

      {/* Tab 3: Safety Content */}
      <TabPanel value={activeTab} index={2}>
        <Box sx={{ mb: 2, display: 'flex', justifyContent: 'space-between' }}>
          <Typography variant="h6" fontWeight={600}>
            Safety Content ({filteredSafety.length})
          </Typography>
          <Box sx={{ display: 'flex', gap: 1 }}>
            <Button
              variant="outlined"
              component="label"
              size="small"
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
              Import
              <input
                type="file"
                accept=".csv"
                hidden
                onChange={handleImportCSV}
              />
            </Button>
            <Button
              variant="outlined"
              size="small"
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
              Export
            </Button>
            <Button
              variant="contained"
              startIcon={<Add />}
              onClick={() => handleOpenDialog('safety')}
              sx={{ background: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)' }}
            >
              Add Safety Content
            </Button>
          </Box>
        </Box>

        <Grid container spacing={3}>
          {filteredSafety.map((content) => (
            <Grid item xs={12} md={6} key={content.id}>
              <Card>
                <CardContent>
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'start', mb: 2 }}>
                    <Box sx={{ flexGrow: 1 }}>
                      <Typography variant="h6" fontWeight={600} gutterBottom>
                        {content.title}
                      </Typography>
                      <Stack direction="row" spacing={1}>
                        <Chip
                          label={content.disasterType}
                          size="small"
                          color="warning"
                        />
                        <Chip
                          label={`📍 ${getLocationName(content.locationId)}`}
                          size="small"
                          variant="outlined"
                        />
                        {content.isPublished ? (
                          <Chip
                            icon={<CheckCircle />}
                            label="Published"
                            size="small"
                            color="success"
                          />
                        ) : (
                          <Chip label="Draft" size="small" color="default" />
                        )}
                      </Stack>
                    </Box>
                    <Box>
                      <IconButton size="small" onClick={() => handleOpenDialog('safety', content)}>
                        <Edit />
                      </IconButton>
                      <IconButton size="small" color="error" onClick={() => handleDelete('safety', content.id)}>
                        <Delete />
                      </IconButton>
                    </Box>
                  </Box>

                  <Typography variant="body2" color="text.secondary" sx={{ mt: 2 }}>
                    {content.content.substring(0, 150)}...
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
          ))}
        </Grid>
      </TabPanel>

      {/* Tab 4: Locations */}
      <TabPanel value={activeTab} index={3}>
        <Box sx={{ mb: 2, display: 'flex', justifyContent: 'space-between' }}>
          <Typography variant="h6" fontWeight={600}>
            Locations ({locations.length})
          </Typography>
          <Box sx={{ display: 'flex', gap: 1 }}>
            <Button
              variant="outlined"
              component="label"
              size="small"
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
              Import
              <input
                type="file"
                accept=".csv"
                hidden
                onChange={handleImportCSV}
              />
            </Button>
            <Button
              variant="outlined"
              size="small"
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
              Export
            </Button>
            <Button
              variant="contained"
              startIcon={<Add />}
              onClick={() => handleOpenDialog('location')}
              sx={{ background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' }}
            >
              Add Location
            </Button>
          </Box>
        </Box>

        <Grid container spacing={3}>
          {locations.map((location) => {
            const locationCamps = camps.filter(c => c.locationId === location.id);
            const locationContacts = contacts.filter(c => c.locationId === location.id);
            const locationSafety = safetyContents.filter(s => s.locationId === location.id);

            return (
              <Grid item xs={12} md={6} key={location.id}>
                <Card>
                  <CardContent>
                    <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'start', mb: 2 }}>
                      <Box sx={{ flexGrow: 1 }}>
                        <Typography variant="h6" fontWeight={600} gutterBottom>
                          📍 {location.name}
                        </Typography>
                        <Typography variant="body2" color="text.secondary">
                          {location.district}, {location.state}
                        </Typography>
                        <Typography variant="caption" color="text.secondary" display="block" sx={{ mt: 1 }}>
                          {location.latitude.toFixed(4)}°N, {location.longitude.toFixed(4)}°E
                        </Typography>
                      </Box>
                      <Box>
                        <IconButton size="small" onClick={() => handleOpenDialog('location', location)}>
                          <Edit />
                        </IconButton>
                        <IconButton size="small" color="error" onClick={() => handleDelete('location', location.id)}>
                          <Delete />
                        </IconButton>
                      </Box>
                    </Box>

                    <Divider sx={{ my: 2 }} />

                    <Grid container spacing={2}>
                      <Grid item xs={4}>
                        <Box sx={{ textAlign: 'center' }}>
                          <Typography variant="h5" fontWeight={700} color="success.main">
                            {locationCamps.length}
                          </Typography>
                          <Typography variant="caption" color="text.secondary">
                            Camps
                          </Typography>
                        </Box>
                      </Grid>
                      <Grid item xs={4}>
                        <Box sx={{ textAlign: 'center' }}>
                          <Typography variant="h5" fontWeight={700} color="error.main">
                            {locationContacts.length}
                          </Typography>
                          <Typography variant="caption" color="text.secondary">
                            Contacts
                          </Typography>
                        </Box>
                      </Grid>
                      <Grid item xs={4}>
                        <Box sx={{ textAlign: 'center' }}>
                          <Typography variant="h5" fontWeight={700} color="info.main">
                            {locationSafety.length}
                          </Typography>
                          <Typography variant="caption" color="text.secondary">
                            Safety Tips
                          </Typography>
                        </Box>
                      </Grid>
                    </Grid>
                  </CardContent>
                </Card>
              </Grid>
            );
          })}
        </Grid>
      </TabPanel>

      {/* Dialog for Add/Edit */}
      <Dialog open={openDialog} onClose={handleCloseDialog} maxWidth="md" fullWidth>
        <DialogTitle>
          {editingItem ? 'Edit' : 'Add'} {dialogType === 'camp' ? 'Relief Camp' : dialogType === 'contact' ? 'Emergency Contact' : dialogType === 'safety' ? 'Safety Content' : 'Location'}
        </DialogTitle>
        <DialogContent sx={{ mt: 2 }}>
          
          {/* Location Form */}
          {dialogType === 'location' && (
            <Grid container spacing={2}>
              <Grid item xs={12}>
                <TextField
                  fullWidth
                  label="Location Name"
                  value={formData.name || ''}
                  onChange={(e) => handleFormChange('name', e.target.value)}
                  placeholder="e.g., Downtown Delhi"
                  required
                />
              </Grid>
              <Grid item xs={12} md={6}>
                <TextField
                  fullWidth
                  label="Latitude"
                  type="number"
                  value={formData.latitude || ''}
                  onChange={(e) => handleFormChange('latitude', parseFloat(e.target.value))}
                  placeholder="28.6139"
                  required
                  inputProps={{ step: 0.0001 }}
                />
              </Grid>
              <Grid item xs={12} md={6}>
                <TextField
                  fullWidth
                  label="Longitude"
                  type="number"
                  value={formData.longitude || ''}
                  onChange={(e) => handleFormChange('longitude', parseFloat(e.target.value))}
                  placeholder="77.2090"
                  required
                  inputProps={{ step: 0.0001 }}
                />
              </Grid>
              <Grid item xs={12} md={6}>
                <TextField
                  fullWidth
                  label="District"
                  value={formData.district || ''}
                  onChange={(e) => handleFormChange('district', e.target.value)}
                  placeholder="Central Delhi"
                  required
                />
              </Grid>
              <Grid item xs={12} md={6}>
                <TextField
                  fullWidth
                  label="State"
                  value={formData.state || ''}
                  onChange={(e) => handleFormChange('state', e.target.value)}
                  placeholder="Delhi"
                  required
                />
              </Grid>
            </Grid>
          )}

          {/* Relief Camp Form */}
          {dialogType === 'camp' && (
            <Grid container spacing={2}>
              <Grid item xs={12}>
                <FormControl fullWidth required>
                  <InputLabel>Location</InputLabel>
                  <Select
                    value={formData.locationId || ''}
                    label="Location"
                    onChange={(e) => handleFormChange('locationId', e.target.value)}
                  >
                    {locations.map((location) => (
                      <MenuItem key={location.id} value={location.id}>
                        📍 {location.name}
                      </MenuItem>
                    ))}
                  </Select>
                </FormControl>
              </Grid>
              <Grid item xs={12}>
                <TextField
                  fullWidth
                  label="Camp Name"
                  value={formData.name || ''}
                  onChange={(e) => handleFormChange('name', e.target.value)}
                  placeholder="e.g., Central Relief Camp"
                  required
                />
              </Grid>
              <Grid item xs={12} md={6}>
                <TextField
                  fullWidth
                  label="Total Capacity"
                  type="number"
                  value={formData.capacity || ''}
                  onChange={(e) => handleFormChange('capacity', e.target.value)}
                  placeholder="500"
                  required
                />
              </Grid>
              <Grid item xs={12} md={6}>
                <TextField
                  fullWidth
                  label="Current Occupancy"
                  type="number"
                  value={formData.currentOccupancy || ''}
                  onChange={(e) => handleFormChange('currentOccupancy', e.target.value)}
                  placeholder="120"
                  required
                />
              </Grid>
              <Grid item xs={12} md={6}>
                <TextField
                  fullWidth
                  label="Contact Phone"
                  value={formData.contactPhone || ''}
                  onChange={(e) => handleFormChange('contactPhone', e.target.value)}
                  placeholder="+91-11-2345-6789"
                  required
                />
              </Grid>
              <Grid item xs={12} md={6}>
                <FormControl fullWidth required>
                  <InputLabel>Status</InputLabel>
                  <Select
                    value={formData.status || 'active'}
                    label="Status"
                    onChange={(e) => handleFormChange('status', e.target.value)}
                  >
                    <MenuItem value="active">Active</MenuItem>
                    <MenuItem value="inactive">Inactive</MenuItem>
                    <MenuItem value="full">Full</MenuItem>
                    <MenuItem value="closed">Closed</MenuItem>
                  </Select>
                </FormControl>
              </Grid>
              <Grid item xs={12}>
                <Autocomplete
                  multiple
                  options={['medical', 'food', 'shelter', 'water', 'electricity', 'sanitation', 'clothing']}
                  value={formData.facilities || []}
                  onChange={(e, newValue) => handleFormChange('facilities', newValue)}
                  renderInput={(params) => (
                    <TextField {...params} label="Facilities" placeholder="Select facilities" />
                  )}
                  renderTags={(value, getTagProps) =>
                    value.map((option, index) => (
                      <Chip label={option} {...getTagProps({ index })} />
                    ))
                  }
                />
              </Grid>
              <Grid item xs={12}>
                <TextField
                  fullWidth
                  label="Address"
                  value={formData.address || ''}
                  onChange={(e) => handleFormChange('address', e.target.value)}
                  placeholder="123 Main Street, Near Park"
                  multiline
                  rows={2}
                  required
                />
              </Grid>
            </Grid>
          )}

          {/* Emergency Contact Form */}
          {dialogType === 'contact' && (
            <Grid container spacing={2}>
              <Grid item xs={12}>
                <FormControl fullWidth required>
                  <InputLabel>Location</InputLabel>
                  <Select
                    value={formData.locationId || ''}
                    label="Location"
                    onChange={(e) => handleFormChange('locationId', e.target.value)}
                  >
                    {locations.map((location) => (
                      <MenuItem key={location.id} value={location.id}>
                        📍 {location.name}
                      </MenuItem>
                    ))}
                  </Select>
                </FormControl>
              </Grid>
              <Grid item xs={12}>
                <TextField
                  fullWidth
                  label="Contact Name"
                  value={formData.name || ''}
                  onChange={(e) => handleFormChange('name', e.target.value)}
                  placeholder="e.g., Emergency Ambulance Service"
                  required
                />
              </Grid>
              <Grid item xs={12} md={6}>
                <TextField
                  fullWidth
                  label="Phone Number"
                  value={formData.phone || ''}
                  onChange={(e) => handleFormChange('phone', e.target.value)}
                  placeholder="102 or +91-11-1234-5678"
                  required
                />
              </Grid>
              <Grid item xs={12} md={6}>
                <FormControl fullWidth required>
                  <InputLabel>Type</InputLabel>
                  <Select
                    value={formData.type || 'ambulance'}
                    label="Type"
                    onChange={(e) => handleFormChange('type', e.target.value)}
                  >
                    <MenuItem value="ambulance">🚑 Ambulance</MenuItem>
                    <MenuItem value="fire">🚒 Fire Department</MenuItem>
                    <MenuItem value="police">👮 Police</MenuItem>
                    <MenuItem value="disaster">⚠️ Disaster Response</MenuItem>
                    <MenuItem value="hospital">🏥 Hospital</MenuItem>
                    <MenuItem value="other">📞 Other</MenuItem>
                  </Select>
                </FormControl>
              </Grid>
              <Grid item xs={12} md={6}>
                <TextField
                  fullWidth
                  label="Priority"
                  type="number"
                  value={formData.priority || 1}
                  onChange={(e) => handleFormChange('priority', e.target.value)}
                  placeholder="1"
                  helperText="Lower number = higher priority"
                  required
                  inputProps={{ min: 1 }}
                />
              </Grid>
              <Grid item xs={12} md={6}>
                <FormControl fullWidth>
                  <InputLabel>Status</InputLabel>
                  <Select
                    value={formData.isActive ? 'active' : 'inactive'}
                    label="Status"
                    onChange={(e) => handleFormChange('isActive', e.target.value === 'active')}
                  >
                    <MenuItem value="active">Active</MenuItem>
                    <MenuItem value="inactive">Inactive</MenuItem>
                  </Select>
                </FormControl>
              </Grid>
              <Grid item xs={12}>
                <TextField
                  fullWidth
                  label="Description"
                  value={formData.description || ''}
                  onChange={(e) => handleFormChange('description', e.target.value)}
                  placeholder="Brief description of the service"
                  multiline
                  rows={3}
                />
              </Grid>
            </Grid>
          )}

          {/* Safety Content Form */}
          {dialogType === 'safety' && (
            <Grid container spacing={2}>
              <Grid item xs={12}>
                <FormControl fullWidth required>
                  <InputLabel>Location</InputLabel>
                  <Select
                    value={formData.locationId || ''}
                    label="Location"
                    onChange={(e) => handleFormChange('locationId', e.target.value)}
                  >
                    {locations.map((location) => (
                      <MenuItem key={location.id} value={location.id}>
                        📍 {location.name}
                      </MenuItem>
                    ))}
                  </Select>
                </FormControl>
              </Grid>
              <Grid item xs={12} md={6}>
                <FormControl fullWidth required>
                  <InputLabel>Disaster Type</InputLabel>
                  <Select
                    value={formData.disasterType || ''}
                    label="Disaster Type"
                    onChange={(e) => handleFormChange('disasterType', e.target.value)}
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
              <Grid item xs={12} md={6}>
                <FormControl fullWidth>
                  <InputLabel>Status</InputLabel>
                  <Select
                    value={formData.isPublished ? 'published' : 'draft'}
                    label="Status"
                    onChange={(e) => handleFormChange('isPublished', e.target.value === 'published')}
                  >
                    <MenuItem value="published">Published</MenuItem>
                    <MenuItem value="draft">Draft</MenuItem>
                  </Select>
                </FormControl>
              </Grid>
              <Grid item xs={12} md={6}>
                <TextField
                  fullWidth
                  label="Publish At"
                  type="datetime-local"
                  value={formData.publishAt || ''}
                  onChange={(e) => handleFormChange('publishAt', e.target.value)}
                  InputLabelProps={{ shrink: true }}
                />
              </Grid>
              <Grid item xs={12} md={6}>
                <TextField
                  fullWidth
                  label="Expires At"
                  type="datetime-local"
                  value={formData.expiresAt || ''}
                  onChange={(e) => handleFormChange('expiresAt', e.target.value)}
                  InputLabelProps={{ shrink: true }}
                />
              </Grid>
              <Grid item xs={12}>
                <Autocomplete
                  multiple
                  freeSolo
                  options={(locations || []).flatMap(l => [l.name, l.district, l.state]).filter(Boolean)}
                  value={formData.regions || []}
                  onChange={(e, newValue) => handleFormChange('regions', newValue)}
                  renderInput={(params) => (
                    <TextField {...params} label="Regions (targeting)" placeholder="Add region names (e.g., district, state)" />
                  )}
                  renderTags={(value, getTagProps) =>
                    value.map((option: string, index: number) => (
                      <Chip label={option} {...getTagProps({ index })} />
                    ))
                  }
                />
              </Grid>
              <Grid item xs={12}>
                <TextField
                  fullWidth
                  label="Title"
                  value={formData.title || ''}
                  onChange={(e) => handleFormChange('title', e.target.value)}
                  placeholder="e.g., Earthquake Safety Tips"
                  required
                />
              </Grid>
              <Grid item xs={12}>
                <TextField
                  fullWidth
                  label="Content"
                  value={formData.content || ''}
                  onChange={(e) => handleFormChange('content', e.target.value)}
                  placeholder="Enter safety guidelines and tips..."
                  multiline
                  rows={6}
                  required
                />
              </Grid>
            </Grid>
          )}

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
            disabled={!formData.name && !formData.title}
          >
            Save
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default EmergencyResourcesManager;
