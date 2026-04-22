import React, { createContext, useContext, useState, useEffect, useRef, ReactNode } from 'react';
import { LoadScript } from '@react-google-maps/api';
import { GOOGLE_MAPS_CONFIG, getGoogleMapsApiKey } from '../config/maps.config';

interface GoogleMapsContextType {
  isLoaded: boolean;
  loadError: Error | null;
}

const GoogleMapsContext = createContext<GoogleMapsContextType | undefined>(undefined);

export const useGoogleMaps = () => {
  const context = useContext(GoogleMapsContext);
  if (!context) {
    throw new Error('useGoogleMaps must be used within GoogleMapsProvider');
  }
  return context;
};

interface GoogleMapsProviderProps {
  children: ReactNode;
}

// Global singleton state (persists across all component remounts)
let globalMapsLoaded = false;
let globalLoadError: Error | null = null;
let hasAttemptedLoadScript = false; // Track if we've ever attempted to mount LoadScript

export const GoogleMapsProvider: React.FC<GoogleMapsProviderProps> = ({ children }) => {
  // ALL HOOKS MUST BE CALLED FIRST - NO EARLY RETURNS BEFORE ALL HOOKS
  const [isLoaded, setIsLoaded] = useState(() => {
    // Check if already loaded in browser
    if (typeof window !== 'undefined' && window.google && window.google.maps) {
      globalMapsLoaded = true;
      return true;
    }
    return globalMapsLoaded;
  });
  const [loadError, setLoadError] = useState<Error | null>(globalLoadError);

  // Check for already loaded maps on mount and periodically
  useEffect(() => {
    if (typeof window !== 'undefined' && window.google && window.google.maps && !isLoaded) {
      globalMapsLoaded = true;
      setIsLoaded(true);
    }
    
    // Periodic check in case script loads after initial mount
    const interval = setInterval(() => {
      if (typeof window !== 'undefined' && window.google && window.google.maps && !isLoaded) {
        globalMapsLoaded = true;
        setIsLoaded(true);
      }
    }, 500); // Check every 500ms
    
    return () => clearInterval(interval);
  }, [isLoaded]);

  // Callback handlers (not hooks, can be defined after hooks)
  const handleLoad = () => {
    if (!globalMapsLoaded) {
      globalMapsLoaded = true;
      setIsLoaded(true);
    }
  };

  const handleError = (error: Error) => {
    if (!globalLoadError) {
      globalLoadError = error;
      setLoadError(error);
    }
  };

  // NOW we can do conditional returns AFTER all hooks are called
  // Multiple checks to prevent duplicate LoadScript mounting
  const scriptExists = typeof window !== 'undefined' && 
    document.querySelector('script[src*="maps.googleapis.com"]');
  const mapsAlreadyLoaded = typeof window !== 'undefined' && 
    window.google && window.google.maps;
  
  // If maps are already loaded, provide context immediately
  if (mapsAlreadyLoaded) {
    // Update state if needed
    if (!isLoaded) {
      globalMapsLoaded = true;
      setIsLoaded(true);
    }
    
    return (
      <GoogleMapsContext.Provider value={{ isLoaded: true, loadError: null }}>
        {children}
      </GoogleMapsContext.Provider>
    );
  }

  // If script exists but maps aren't loaded yet, script is loading - wait for it
  // But also check if LoadScript is actually in the React tree
  if (scriptExists) {
    return (
      <GoogleMapsContext.Provider value={{ isLoaded, loadError }}>
        {children}
      </GoogleMapsContext.Provider>
    );
  }

  // Always mount LoadScript if maps aren't loaded yet
  // LoadScript component handles its own deduplication internally
  return (
    <LoadScript
      key="google-maps-global-loader-singleton"
      googleMapsApiKey={getGoogleMapsApiKey()}
      libraries={GOOGLE_MAPS_CONFIG.libraries}
      onLoad={handleLoad}
      onError={handleError}
    >
      <GoogleMapsContext.Provider value={{ isLoaded, loadError }}>
        {children}
      </GoogleMapsContext.Provider>
    </LoadScript>
  );
};

