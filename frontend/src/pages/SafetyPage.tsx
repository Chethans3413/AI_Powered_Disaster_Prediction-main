import React, { useState, useEffect } from 'react';
import {
  Shield,
  Navigation,
  Radio,
  MapPin,
  Phone,
} from 'lucide-react';
import SOSButton from '../components/SOSButton';
import { adminAPI, AdminSafetyContent } from '../services/api';

interface EmergencyContact {
  service_type: string;
  name: string;
  phone: string;
  distance_km: number;
  available: boolean;
  specialties?: string[];
}

const SafetyPage: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'content' | 'contacts' | 'offline' | 'navigation'>('content');
  const [emergencyContacts, setEmergencyContacts] = useState<EmergencyContact[]>([]);
  const [userLocation, setUserLocation] = useState<{ lat: number; lon: number } | null>(null);
  const [networkStatus, setNetworkStatus] = useState<any>(null);
  const [adminSafety, setAdminSafety] = useState<AdminSafetyContent[]>([]);
  const [userSettings, setUserSettings] = useState<any>(null);
  const [previewMode, setPreviewMode] = useState<boolean>(false);

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    setPreviewMode(params.get('preview') === '1');

    if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition(
        (position) => {
          const loc = { lat: position.coords.latitude, lon: position.coords.longitude };
          setUserLocation(loc);
          loadEmergencyContacts(loc);
          loadSafetyContentNearest(loc);
        },
        () => {
          loadSafetyContentNearest(null);
        }
      );
    } else {
      loadSafetyContentNearest(null);
    }

    (async () => {
      try {
        const resp = await adminAPI.getSettings('user_page');
        setUserSettings(resp?.settings || null);
      } catch {}
    })();

    const interval = setInterval(async () => {
      try {
        const resp = await adminAPI.getSettings('user_page');
        setUserSettings(resp?.settings || null);
      } catch {}
    }, 60000);
    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    if (activeTab === 'offline') {
      loadNetworkStatus();
    }
  }, [activeTab]);

  useEffect(() => {
    const available = getAvailableTabs();
    if (!available.find((t: TabDef) => t.id === activeTab)) {
      if (available.length > 0) setActiveTab(available[0].id as any);
    }
  }, [userSettings]);

  // If geolocation is unavailable, try loading contacts using default settings location
  useEffect(() => {
    if (!userLocation && userSettings && typeof userSettings.defaultLat === 'number' && typeof userSettings.defaultLng === 'number') {
      const defLoc = { lat: userSettings.defaultLat, lon: userSettings.defaultLng };
      loadEmergencyContacts(defLoc);
      loadSafetyContentNearest(defLoc);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [userSettings]);

  const loadEmergencyContacts = async (location: { lat: number; lon: number }) => {
    try {
      const [contacts, locations] = await Promise.all([
        adminAPI.getContacts(),
        adminAPI.getLocations(),
      ]);
      const locMap = new Map(locations.map((l: any) => [l.id, l]));
      const toRad = (d: number) => (d * Math.PI) / 180;
      const distKm = (lat1: number, lon1: number, lat2: number, lon2: number) => {
        const R = 6371;
        const dLat = toRad(lat2 - lat1);
        const dLon = toRad(lon2 - lon1);
        const a = Math.sin(dLat / 2) ** 2 + Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLon / 2) ** 2;
        return 2 * R * Math.asin(Math.sqrt(a));
      };
      const mapped = contacts
        .map((c: any) => {
          const l = locMap.get(c.location_id);
          if (!l) return null;
          const d = distKm(location.lat, location.lon, l.latitude, l.longitude);
          return {
            service_type: c.type,
            name: c.name,
            phone: c.phone,
            distance_km: d,
            available: !!c.is_active,
            specialties: c.description ? [c.description] : [],
          } as EmergencyContact;
        })
        .filter(Boolean)
        .sort((a: any, b: any) => a.distance_km - b.distance_km)
        .slice(0, 18);
      setEmergencyContacts(mapped as any);
    } catch (error) {
      console.error('Error loading contacts:', error);
    }
  };

  const loadNetworkStatus = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/v1/offline/network-status');
      const data = await response.json();
      setNetworkStatus(data);
    } catch (error) {
      console.error('Error loading network status:', error);
    }
  };

  // Tabs available based on settings
  type TabDef = { id: 'content' | 'contacts' | 'offline' | 'navigation'; name: string; icon: JSX.Element };
  const getAvailableTabs = (): TabDef[] => {
    const tabs: TabDef[] = [
      { id: 'content', name: 'Safety Content', icon: <Shield size={18} /> },
    ];
    if (!userSettings || userSettings.enableSafetyContacts !== false) tabs.push({ id: 'contacts', name: 'Emergency Contacts', icon: <Phone size={18} /> });
    if (!userSettings || userSettings.enableOfflineCommunication !== false) tabs.push({ id: 'offline', name: 'Offline Communication', icon: <Radio size={18} /> });
    if (!userSettings || userSettings.enableSafeNavigation !== false) tabs.push({ id: 'navigation', name: 'Safe Navigation', icon: <Navigation size={18} /> });
    return tabs;
  };

  // Load admin safety content for nearest location (or default)
  const loadSafetyContentNearest = async (location: { lat: number; lon: number } | null) => {
    try {
      const locations = await adminAPI.getLocations();
      let targetId: string | undefined;
      let targetLocation: any | undefined;

      const toRad = (d: number) => (d * Math.PI) / 180;
      const distKm = (lat1: number, lon1: number, lat2: number, lon2: number) => {
        const R = 6371;
        const dLat = toRad(lat2 - lat1);
        const dLon = toRad(lon2 - lon1);
        const a = Math.sin(dLat / 2) ** 2 + Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLon / 2) ** 2;
        return 2 * R * Math.asin(Math.sqrt(a));
      };

      let baseLat: number | undefined = location?.lat;
      let baseLon: number | undefined = location?.lon;
      if ((!baseLat || !baseLon) && userSettings && typeof userSettings.defaultLat === 'number' && typeof userSettings.defaultLng === 'number') {
        baseLat = userSettings.defaultLat;
        baseLon = userSettings.defaultLng;
      }

      if (typeof baseLat === 'number' && typeof baseLon === 'number' && locations && locations.length > 0) {
        let best: { idx: number; d: number } | null = null;
        for (let i = 0; i < (locations as any[]).length; i++) {
          const l = (locations as any[])[i];
          const d = distKm(baseLat, baseLon, l.latitude, l.longitude);
          if (!best || d < best.d) best = { idx: i, d };
        }
        if (best) {
          targetLocation = (locations as any[])[best.idx];
          targetId = targetLocation?.id;
        }
      }

      const items = await adminAPI.getSafetyContent(targetId);
      const now = new Date();
      const allowedRegions = targetLocation
        ? [targetLocation?.name, targetLocation?.district, targetLocation?.state]
            .filter(Boolean)
            .map((s: string) => String(s).toLowerCase())
        : [];

      const list = (items || []).filter((s: any) => {
        if (previewMode) return true;
        if (!s?.is_published) return false;
        // publish window checks
        if (s?.publish_at) {
          const pub = new Date(s.publish_at);
          if (now < pub) return false;
        }
        if (s?.expires_at) {
          const exp = new Date(s.expires_at);
          if (now > exp) return false;
        }
        // region targeting: if regions provided, must match one of allowed regions
        if (Array.isArray(s?.regions) && s.regions.length > 0 && allowedRegions.length > 0) {
          const sr = s.regions.map((r: string) => String(r).toLowerCase().trim());
          const matches = sr.some((r: string) => allowedRegions.includes(r));
          if (!matches) return false;
        }
        return true;
      });
      setAdminSafety(list as any);
    } catch (e) {
      // Keep existing content on failure
    }
  };

  const getPriorityColor = (priority: string) => {
    const colors = {
      critical: 'bg-red-100 text-red-800 border-red-300',
      high: 'bg-orange-100 text-orange-800 border-orange-300',
      medium: 'bg-yellow-100 text-yellow-800 border-yellow-300',
      low: 'bg-green-100 text-green-800 border-green-300',
    };
    return colors[priority as keyof typeof colors] || colors.medium;
  };

  return (
    <div className="min-h-screen bg-gray-50 p-4">
      {/* Header */}
      <div className="max-w-7xl mx-auto mb-6">
        <div className="bg-gradient-to-r from-blue-600 to-purple-600 rounded-lg shadow-lg p-6 text-white">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold flex items-center gap-3">
                <Shield size={36} />
                Safety & Navigation Center
              </h1>
              <p className="mt-2 text-blue-100">
                Real-time safety protocols, emergency services, and offline communication
              </p>
            </div>
            {userLocation && (
              <div className="text-right">
                <div className="flex items-center gap-2 justify-end text-sm">
                  <MapPin size={16} />
                  <span>Location Active</span>
                </div>
                <div className="text-xs text-blue-200 mt-1">
                  {userLocation.lat.toFixed(4)}, {userLocation.lon.toFixed(4)}
                </div>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Admin toggle: disable entire Safety Center */}
      {userSettings && userSettings.enableSafetyCenter === false ? (
        <div className="max-w-7xl mx-auto">
          <div className="bg-yellow-50 border border-yellow-200 text-yellow-900 p-6 rounded-lg">
            Safety Center is disabled by your administrator.
          </div>
        </div>
      ) : (
        <>
          {/* Tabs */}
          <div className="max-w-7xl mx-auto mb-6">
            <div className="bg-white rounded-lg shadow p-2 flex gap-2">
              {getAvailableTabs().map((tab: TabDef) => (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id as any)}
                  className={`
                    flex-1 flex items-center justify-center gap-2 px-4 py-3 rounded-md font-medium transition-all
                    ${activeTab === tab.id
                      ? 'bg-blue-600 text-white shadow-md'
                      : 'text-gray-600 hover:bg-gray-100'
                    }
                  `}
                >
                  {tab.icon}
                  <span className="hidden md:inline">{tab.name}</span>
                </button>
              ))}
            </div>
          </div>

      {/* Content */}
      <div className="max-w-7xl mx-auto">
        {activeTab === 'content' && (
          <div className="space-y-4">
            <div className="bg-white rounded-lg shadow p-6">
              <h3 className="font-bold text-lg mb-4 flex items-center gap-2">
                <Shield className="text-purple-600" />
                Admin Safety Content
              </h3>
              {adminSafety.length === 0 ? (
                <div className="text-sm text-gray-600">No safety content published yet.</div>
              ) : (
                <div className="space-y-4">
                  {adminSafety.slice(0, 12).map((s, idx) => (
                    <div key={s.id || idx} className="border-l-4 border-purple-500 pl-4 py-2">
                      <div className="flex items-center gap-2">
                        <span className="text-xs uppercase bg-purple-100 text-purple-800 px-2 py-0.5 rounded">{s.disaster_type}</span>
                        <div className="font-bold text-purple-900">{s.title}</div>
                      </div>
                      <p className="text-gray-600 text-sm mt-1">{(s.content || '').slice(0, 200)}{s.content && s.content.length > 200 ? '...' : ''}</p>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        )}

        {activeTab === 'contacts' && (
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="font-bold text-2xl mb-6">Nearby Emergency Services</h2>
            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
              {emergencyContacts.map((contact, idx) => (
                <div key={idx} className="border-2 border-gray-200 rounded-lg p-4 hover:border-blue-500 transition-colors">
                  <div className="flex items-start justify-between mb-3">
                    <div>
                      <div className="font-bold text-lg">{contact.name}</div>
                      <div className="text-sm text-gray-600">{contact.service_type}</div>
                    </div>
                    <div className={`px-2 py-1 rounded text-xs font-bold ${
                      contact.available ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                    }`}>
                      {contact.available ? 'Available' : 'Busy'}
                    </div>
                  </div>
                  
                  <div className="space-y-2 text-sm">
                    <div className="flex items-center gap-2 text-gray-600">
                      <MapPin size={16} />
                      <span>{contact.distance_km.toFixed(1)} km away</span>
                    </div>
                    
                    <a
                      href={`tel:${contact.phone}`}
                      className="flex items-center justify-center gap-2 bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-md font-medium transition-colors"
                    >
                      <Phone size={16} />
                      {contact.phone}
                    </a>
                  </div>

                  {contact.specialties && contact.specialties.length > 0 && (
                    <div className="mt-3 pt-3 border-t border-gray-200">
                      <div className="text-xs text-gray-600 mb-1">Specialties:</div>
                      <div className="flex flex-wrap gap-1">
                        {contact.specialties.slice(0, 3).map((spec, i) => (
                          <span key={i} className="text-xs bg-gray-100 px-2 py-1 rounded">
                            {spec}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}

        {activeTab === 'offline' && (
          <div className="space-y-6">
            {/* Network Status */}
            <div className="bg-white rounded-lg shadow p-6">
              <h2 className="font-bold text-2xl mb-6 flex items-center gap-2">
                <Radio />
                Offline Mesh Network
              </h2>
              
              {networkStatus && (
                <div className="grid md:grid-cols-4 gap-4 mb-6">
                  <div className="bg-blue-50 p-4 rounded-lg">
                    <div className="text-2xl font-bold text-blue-900">{networkStatus.connected_devices}</div>
                    <div className="text-sm text-gray-600">Connected Devices</div>
                  </div>
                  <div className="bg-green-50 p-4 rounded-lg">
                    <div className="text-2xl font-bold text-green-900">{networkStatus.messages_sent}</div>
                    <div className="text-sm text-gray-600">Messages Sent</div>
                  </div>
                  <div className="bg-purple-50 p-4 rounded-lg">
                    <div className="text-2xl font-bold text-purple-900">{networkStatus.messages_received}</div>
                    <div className="text-sm text-gray-600">Messages Received</div>
                  </div>
                  <div className="bg-orange-50 p-4 rounded-lg">
                    <div className="text-2xl font-bold text-orange-900 uppercase">{networkStatus.network_health}</div>
                    <div className="text-sm text-gray-600">Network Status</div>
                  </div>
                </div>
              )}

              <div className="space-y-4">
                <button className="w-full bg-blue-600 hover:bg-blue-700 text-white px-6 py-3 rounded-lg font-medium transition-colors">
                  Scan for Nearby Devices
                </button>
                
                <button className="w-full bg-purple-600 hover:bg-purple-700 text-white px-6 py-3 rounded-lg font-medium transition-colors">
                  Create Wi-Fi Direct Group
                </button>
                
                <button className="w-full bg-green-600 hover:bg-green-700 text-white px-6 py-3 rounded-lg font-medium transition-colors">
                  Share Location Offline
                </button>
              </div>

              <div className="mt-6 p-4 bg-yellow-50 border border-yellow-200 rounded-lg">
                <p className="text-sm text-yellow-900">
                  <strong>Note:</strong> Offline communication works via Bluetooth and Wi-Fi Direct 
                  when internet is unavailable. Keep your device's Bluetooth and Wi-Fi enabled.
                </p>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'navigation' && (
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="font-bold text-2xl mb-6 flex items-center gap-2">
              <Navigation />
              Safe Navigation & Routing
            </h2>
            <div className="text-center py-12">
              <Navigation size={64} className="mx-auto text-gray-400 mb-4" />
              <p className="text-gray-600">Navigation features coming soon...</p>
              <p className="text-sm text-gray-500 mt-2">
                Get real-time safe route guidance with traffic and hazard detection
              </p>
            </div>
          </div>
        )}
      </div>

      </>
      )}

      {/* SOS Button */}
      {(!userSettings || userSettings.enableSOSButton !== false) && (
        <SOSButton onEmergency={() => {
          setActiveTab('contacts');
          if (userLocation) {
            loadEmergencyContacts(userLocation);
          }
        }} />
      )}
    </div>
  );
};

export default SafetyPage;
