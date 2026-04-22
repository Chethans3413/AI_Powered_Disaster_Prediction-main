/**
 * Location Helper Utility
 * Handles geolocation with proper error handling (no fallbacks)
 */

export interface LocationResult {
  latitude: number;
  longitude: number;
  accuracy?: number;
}

export const getUserLocation = (): Promise<LocationResult> => {
  return new Promise((resolve, reject) => {
    if (!navigator.geolocation) {
      console.error('❌ Geolocation not supported by this browser');
      reject(new Error('Geolocation not supported by this browser'));
      return;
    }

    console.log('📍 Requesting user location...');

    navigator.geolocation.getCurrentPosition(
      (position) => {
        console.log('✅ Location obtained:', position.coords.latitude.toFixed(4), position.coords.longitude.toFixed(4));
        resolve({
          latitude: position.coords.latitude,
          longitude: position.coords.longitude,
          accuracy: position.coords.accuracy,
        });
      },
      (error) => {
        const errorMessage = getLocationErrorMessage(error);
        console.error('❌ Location error:', errorMessage);
        reject(new Error(errorMessage));
      },
      {
        enableHighAccuracy: true,
        timeout: 10000,
        maximumAge: 300000, // 5 minutes cache
      }
    );
  });
};

export const getLocationErrorMessage = (error: GeolocationPositionError): string => {
  switch (error.code) {
    case error.PERMISSION_DENIED:
      return 'Location permission denied. Please allow location access in your browser settings.';
    case error.POSITION_UNAVAILABLE:
      return 'Location information unavailable. Check your device settings.';
    case error.TIMEOUT:
      return 'Location request timed out. Please try again.';
    default:
      return 'Unable to determine your location.';
  }
};
