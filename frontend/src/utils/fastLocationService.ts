/**
 * Fast Location Service
 * Optimized for speed and accuracy (no fallbacks)
 */

export interface FastLocationResult {
  latitude: number;
  longitude: number;
  accuracy: number;
  method: 'gps' | 'network' | 'cached';
  timestamp: Date;
}

export interface LocationOptions {
  enableCache?: boolean;
  cacheMaxAge?: number; // milliseconds
  networkTimeout?: number;
  gpsTimeout?: number;
}

class FastLocationService {
  private static instance: FastLocationService;
  private cache: FastLocationResult | null = null;
  private watchId: number | null = null;

  private constructor() {}

  public static getInstance(): FastLocationService {
    if (!FastLocationService.instance) {
      FastLocationService.instance = new FastLocationService();
    }
    return FastLocationService.instance;
  }

  /**
   * Get current location with optimized speed and accuracy
   */
  public async getCurrentLocation(options: LocationOptions = {}): Promise<FastLocationResult> {
    const {
      enableCache = true,
      cacheMaxAge = 300000, // 5 minutes
      networkTimeout = 2000, // 2 seconds for network
      gpsTimeout = 6000, // 6 seconds for GPS
    } = options;

    // Check cache first if enabled
    if (enableCache && this.cache) {
      const age = Date.now() - this.cache.timestamp.getTime();
      if (age < cacheMaxAge) {
        console.log('🔄 Using cached location:', this.cache.latitude.toFixed(4), this.cache.longitude.toFixed(4));
        return { ...this.cache, method: 'cached' };
      }
    }

    if (!navigator.geolocation) {
      throw new Error('Geolocation not supported by this browser');
    }

    // First attempt: Fast network-based location
    try {
      const networkResult = await this.tryNetworkLocation(networkTimeout);
      if (networkResult) {
        this.cache = networkResult;
        return networkResult;
      }
    } catch (error) {
      console.warn('Network location failed, trying GPS...');
    }

    // Second attempt: GPS with higher accuracy
    const gpsResult = await this.tryGPSLocation(gpsTimeout);
    this.cache = gpsResult;
    return gpsResult;
  }

  /**
   * Try network-based location (faster but less accurate)
   */
  private tryNetworkLocation(timeout: number): Promise<FastLocationResult | null> {
    return new Promise((resolve, reject) => {
      const timeoutId = setTimeout(() => {
        console.log('⏱️ Network location timeout');
        resolve(null);
      }, timeout);

      navigator.geolocation.getCurrentPosition(
        (position) => {
          clearTimeout(timeoutId);
          console.log('✅ Network location obtained:', position.coords.latitude.toFixed(4), position.coords.longitude.toFixed(4));
          resolve({
            latitude: position.coords.latitude,
            longitude: position.coords.longitude,
            accuracy: position.coords.accuracy || 1000,
            method: 'network',
            timestamp: new Date()
          });
        },
        (error) => {
          clearTimeout(timeoutId);
          console.log('⚠️ Network location failed:', this.getErrorMessage(error));
          resolve(null);
        },
        {
          enableHighAccuracy: false, // Network-based
          timeout: timeout,
          maximumAge: 60000 // 1 minute cache
        }
      );
    });
  }

  /**
   * Try GPS location (slower but more accurate)
   */
  private tryGPSLocation(timeout: number): Promise<FastLocationResult> {
    return new Promise((resolve, reject) => {
      const timeoutId = setTimeout(() => {
        console.log('⏱️ GPS location timeout');
        reject(new Error('GPS location timeout'));
      }, timeout);

      navigator.geolocation.getCurrentPosition(
        (position) => {
          clearTimeout(timeoutId);
          console.log('✅ GPS location obtained:', position.coords.latitude.toFixed(4), position.coords.longitude.toFixed(4));
          resolve({
            latitude: position.coords.latitude,
            longitude: position.coords.longitude,
            accuracy: position.coords.accuracy || 50,
            method: 'gps',
            timestamp: new Date()
          });
        },
        (error) => {
          clearTimeout(timeoutId);
          console.log('⚠️ GPS location failed:', this.getErrorMessage(error));
          reject(new Error(this.getErrorMessage(error)));
        },
        {
          enableHighAccuracy: true, // GPS-based
          timeout: timeout,
          maximumAge: 300000 // 5 minutes cache
        }
      );
    });
  }

  /**
   * Start watching location for real-time updates
   */
  public startWatching(
    callback: (location: FastLocationResult) => void,
    errorCallback?: (error: Error) => void,
    options: LocationOptions = {}
  ): void {
    if (this.watchId !== null) {
      this.stopWatching();
    }

    if (!navigator.geolocation) {
      const error = new Error('Geolocation not supported');
      if (errorCallback) {
        errorCallback(error);
      }
      return;
    }

    this.watchId = navigator.geolocation.watchPosition(
      (position) => {
        const result: FastLocationResult = {
          latitude: position.coords.latitude,
          longitude: position.coords.longitude,
          accuracy: position.coords.accuracy || 100,
          method: 'gps',
          timestamp: new Date()
        };
        this.cache = result;
        callback(result);
      },
      (error) => {
        console.warn('⚠️ Watch location error:', this.getErrorMessage(error));
        if (errorCallback) {
          errorCallback(new Error(this.getErrorMessage(error)));
        }
      },
      {
        enableHighAccuracy: true,
        timeout: 10000,
        maximumAge: 0
      }
    );
  }

  /**
   * Stop watching location
   */
  public stopWatching(): void {
    if (this.watchId !== null) {
      navigator.geolocation.clearWatch(this.watchId);
      this.watchId = null;
    }
  }

  /**
   * Clear cached location
   */
  public clearCache(): void {
    this.cache = null;
  }

  /**
   * Get human-readable error message
   */
  private getErrorMessage(error: GeolocationPositionError): string {
    switch (error.code) {
      case error.PERMISSION_DENIED:
        return 'Location permission denied';
      case error.POSITION_UNAVAILABLE:
        return 'Location unavailable';
      case error.TIMEOUT:
        return 'Location request timed out';
      default:
        return 'Unknown location error';
    }
  }

  /**
   * Check if location service is available
   */
  public static isSupported(): boolean {
    return 'geolocation' in navigator;
  }

  /**
   * Request location permission (returns true if granted)
   */
  public async requestPermission(): Promise<boolean> {
    if (!navigator.permissions) {
      return true; // Assume permission if API not available
    }

    try {
      const result = await navigator.permissions.query({ name: 'geolocation' });
      return result.state === 'granted' || result.state === 'prompt';
    } catch (error) {
      console.warn('Could not check location permission:', error);
      return true; // Assume permission if check fails
    }
  }
}

// Export singleton instance
export const fastLocationService = FastLocationService.getInstance();

// Export convenience functions
export const getCurrentLocationFast = (options?: LocationOptions) => 
  fastLocationService.getCurrentLocation(options);

export const startLocationWatching = (
  callback: (location: FastLocationResult) => void, 
  errorCallback?: (error: Error) => void,
  options?: LocationOptions
) => fastLocationService.startWatching(callback, errorCallback, options);

export const stopLocationWatching = () => 
  fastLocationService.stopWatching();

export const clearLocationCache = () => 
  fastLocationService.clearCache();

export default fastLocationService;