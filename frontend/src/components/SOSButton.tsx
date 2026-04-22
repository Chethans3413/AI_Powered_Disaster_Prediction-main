import React, { useState, useEffect } from 'react';
import { AlertTriangle, Phone, MapPin, Radio, Wifi } from 'lucide-react';

interface SOSButtonProps {
  onEmergency?: () => void;
}

const SOSButton: React.FC<SOSButtonProps> = ({ onEmergency }) => {
  const [isActivated, setIsActivated] = useState(false);
  const [countdown, setCountdown] = useState<number | null>(null);
  const [location, setLocation] = useState<{ lat: number; lon: number } | null>(null);
  const [sendingStatus, setSendingStatus] = useState<string>('');

  useEffect(() => {
    // Get user's location
    if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition(
        (position) => {
          setLocation({
            lat: position.coords.latitude,
            lon: position.coords.longitude,
          });
        },
        (error) => {
          console.error('Error getting location:', error);
        }
      );
    }
  }, []);

  useEffect(() => {
    if (countdown !== null && countdown > 0) {
      const timer = setTimeout(() => setCountdown(countdown - 1), 1000);
      return () => clearTimeout(timer);
    } else if (countdown === 0) {
      triggerEmergency();
    }
  }, [countdown]);

  const handleSOSPress = () => {
    // Long press detection - start countdown
    setCountdown(3);
  };

  const handleCancel = () => {
    setCountdown(null);
  };

  const triggerEmergency = async () => {
    setIsActivated(true);
    setCountdown(null);
    setSendingStatus('Sending emergency alert...');

    if (!location) {
      setSendingStatus('Unable to get location. Please enable GPS.');
      setTimeout(() => setSendingStatus(''), 3000);
      return;
    }

    try {
      // Send emergency broadcast
      const response = await fetch('http://localhost:8000/api/v1/offline/emergency', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          location: {
            latitude: location.lat,
            longitude: location.lon,
          },
          emergency_type: 'general_emergency',
          details: 'SOS emergency button pressed - immediate assistance required',
          contact_info: 'Emergency contact',
        }),
      });

      if (response.ok) {
        setSendingStatus('✅ Emergency alert sent! Help is on the way.');
        
        // Also call emergency contacts API
        const contactsResponse = await fetch(
          `http://localhost:8000/api/v1/location/emergency-contacts?latitude=${location.lat}&longitude=${location.lon}`
        );
        
        if (contactsResponse.ok) {
          const contactsData = await contactsResponse.json();
          console.log('Emergency contacts:', contactsData);
        }
        
        if (onEmergency) {
          onEmergency();
        }
      } else {
        setSendingStatus('❌ Failed to send alert. Try calling emergency services directly.');
      }
    } catch (error) {
      console.error('Error sending emergency alert:', error);
      setSendingStatus('❌ Connection error. Call emergency services: 100');
    }

    // Reset after 10 seconds
    setTimeout(() => {
      setIsActivated(false);
      setSendingStatus('');
    }, 10000);
  };

  return (
    <div className="fixed bottom-8 right-8 z-50">
      {/* SOS Button */}
      <div className="relative">
        {countdown !== null && (
          <div className="absolute inset-0 flex items-center justify-center">
            <div className="text-white text-4xl font-bold animate-pulse">
              {countdown}
            </div>
          </div>
        )}
        
        <button
          onClick={handleSOSPress}
          disabled={isActivated}
          className={`
            relative w-24 h-24 rounded-full font-bold text-white text-xl
            shadow-2xl transition-all duration-300 transform
            ${isActivated 
              ? 'bg-green-500 scale-110' 
              : 'bg-red-600 hover:bg-red-700 hover:scale-105 active:scale-95'
            }
            ${countdown !== null ? 'animate-pulse ring-4 ring-red-400' : ''}
          `}
        >
          <div className="flex flex-col items-center justify-center">
            <AlertTriangle size={32} className="mb-1" />
            <span className="text-sm">SOS</span>
          </div>
        </button>

        {countdown !== null && (
          <button
            onClick={handleCancel}
            className="absolute -top-2 -right-2 bg-gray-700 hover:bg-gray-800 text-white rounded-full w-8 h-8 flex items-center justify-center text-xs font-bold"
          >
            ✕
          </button>
        )}
      </div>

      {/* Status Message */}
      {sendingStatus && (
        <div className="absolute bottom-28 right-0 bg-gray-900 text-white px-4 py-2 rounded-lg shadow-lg max-w-xs">
          <p className="text-sm">{sendingStatus}</p>
        </div>
      )}

      {/* Quick Actions */}
      {isActivated && (
        <div className="absolute bottom-28 right-0 bg-white rounded-lg shadow-2xl p-4 w-64 animate-fade-in">
          <h3 className="font-bold text-gray-900 mb-3 flex items-center">
            <AlertTriangle className="text-red-600 mr-2" size={20} />
            Emergency Activated
          </h3>
          
          <div className="space-y-2">
            <button
              onClick={() => window.location.href = 'tel:100'}
              className="w-full flex items-center justify-start gap-2 bg-red-600 hover:bg-red-700 text-white px-4 py-2 rounded-md transition-colors"
            >
              <Phone size={18} />
              <span>Call 100</span>
            </button>
            
            <button
              className="w-full flex items-center justify-start gap-2 bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-md transition-colors"
              onClick={() => {
                // Open maps with current location
                if (location) {
                  window.open(`https://www.google.com/maps?q=${location.lat},${location.lon}`, '_blank');
                }
              }}
            >
              <MapPin size={18} />
              <span>Share Location</span>
            </button>
            
            <button
              className="w-full flex items-center justify-start gap-2 bg-purple-600 hover:bg-purple-700 text-white px-4 py-2 rounded-md transition-colors"
            >
              <Radio size={18} />
              <span>Offline Broadcast</span>
            </button>
            
            <button
              className="w-full flex items-center justify-start gap-2 bg-gray-600 hover:bg-gray-700 text-white px-4 py-2 rounded-md transition-colors"
            >
              <Wifi size={18} />
              <span>Nearby Help</span>
            </button>
          </div>

          {location && (
            <div className="mt-3 pt-3 border-t border-gray-200 text-xs text-gray-600">
              <p className="font-medium">Your Location:</p>
              <p>{location.lat.toFixed(6)}, {location.lon.toFixed(6)}</p>
            </div>
          )}
        </div>
      )}

      {/* Instructions */}
      {!isActivated && !countdown && (
        <div className="absolute bottom-28 right-0 bg-gray-800 text-white px-3 py-2 rounded-lg text-xs opacity-75 hover:opacity-100 transition-opacity max-w-xs">
          Press and hold SOS button for 3 seconds to activate emergency alert
        </div>
      )}
    </div>
  );
};

export default SOSButton;
