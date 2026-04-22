import { BleManager, Device, Characteristic } from 'react-native-ble-plx';
import { PermissionsAndroid, Platform } from 'react-native';

// BLE Mesh Network Service UUIDs
const MESH_SERVICE_UUID = '12345678-1234-5678-1234-56789abcdef0';
const TX_CHARACTERISTIC_UUID = '12345678-1234-5678-1234-56789abcdef1';
const RX_CHARACTERISTIC_UUID = '12345678-1234-5678-1234-56789abcdef2';

export interface MeshMessage {
  id: string;
  type: 'emergency' | 'location' | 'help';
  priority: number;
  ttl: number;
  senderId: string;
  timestamp: number;
  payload: any;
}

class BLEMeshService {
  private manager: BleManager;
  private connectedDevices: Map<string, Device> = new Map();
  private messageCache: Set<string> = new Set();
  private isScanning: boolean = false;
  private messageCallback?: (message: MeshMessage) => void;

  constructor() {
    this.manager = new BleManager();
  }

  async requestPermissions(): Promise<boolean> {
    if (Platform.OS === 'android') {
      if (Platform.Version >= 31) {
        const granted = await PermissionsAndroid.requestMultiple([
          PermissionsAndroid.PERMISSIONS.BLUETOOTH_SCAN,
          PermissionsAndroid.PERMISSIONS.BLUETOOTH_CONNECT,
          PermissionsAndroid.PERMISSIONS.BLUETOOTH_ADVERTISE,
          PermissionsAndroid.PERMISSIONS.ACCESS_FINE_LOCATION,
        ]);
        return Object.values(granted).every(
          status => status === PermissionsAndroid.RESULTS.GRANTED
        );
      } else {
        const granted = await PermissionsAndroid.requestMultiple([
          PermissionsAndroid.PERMISSIONS.BLUETOOTH,
          PermissionsAndroid.PERMISSIONS.BLUETOOTH_ADMIN,
          PermissionsAndroid.PERMISSIONS.ACCESS_FINE_LOCATION,
        ]);
        return Object.values(granted).every(
          status => status === PermissionsAndroid.RESULTS.GRANTED
        );
      }
    }
    return true;
  }

  async initialize(): Promise<void> {
    const hasPermissions = await this.requestPermissions();
    if (!hasPermissions) {
      throw new Error('Bluetooth permissions not granted');
    }

    const state = await this.manager.state();
    if (state !== 'PoweredOn') {
      throw new Error('Bluetooth is not enabled');
    }

    console.log('BLE Mesh Service initialized');
  }

  setMessageCallback(callback: (message: MeshMessage) => void): void {
    this.messageCallback = callback;
  }

  async startScanning(): Promise<void> {
    if (this.isScanning) {
      return;
    }

    this.isScanning = true;
    console.log('Starting BLE scan for mesh devices...');

    this.manager.startDeviceScan(
      [MESH_SERVICE_UUID],
      { allowDuplicates: false },
      async (error, device) => {
        if (error) {
          console.error('Scan error:', error);
          return;
        }

        if (device && device.id && !this.connectedDevices.has(device.id)) {
          console.log('Found mesh device:', device.name || device.id);
          await this.connectToDevice(device);
        }
      }
    );
  }

  stopScanning(): void {
    if (this.isScanning) {
      this.manager.stopDeviceScan();
      this.isScanning = false;
      console.log('Stopped BLE scanning');
    }
  }

  private async connectToDevice(device: Device): Promise<void> {
    try {
      console.log(`Connecting to device: ${device.id}`);
      const connected = await device.connect();
      await connected.discoverAllServicesAndCharacteristics();

      this.connectedDevices.set(device.id, connected);

      // Subscribe to RX characteristic for incoming messages
      await connected.monitorCharacteristicForService(
        MESH_SERVICE_UUID,
        RX_CHARACTERISTIC_UUID,
        (error, characteristic) => {
          if (error) {
            console.error('Monitor error:', error);
            return;
          }
          if (characteristic?.value) {
            this.handleIncomingMessage(characteristic);
          }
        }
      );

      console.log(`Connected to device: ${device.id}`);
    } catch (error) {
      console.error(`Failed to connect to ${device.id}:`, error);
    }
  }

  private handleIncomingMessage(characteristic: Characteristic): void {
    try {
      const base64Value = characteristic.value!;
      const jsonString = Buffer.from(base64Value, 'base64').toString('utf-8');
      const message: MeshMessage = JSON.parse(jsonString);

      // Check for duplicate
      if (this.messageCache.has(message.id)) {
        return;
      }

      this.messageCache.add(message.id);
      console.log('Received message:', message);

      // Notify callback
      if (this.messageCallback) {
        this.messageCallback(message);
      }

      // Relay message if TTL > 0
      if (message.ttl > 0) {
        message.ttl--;
        this.broadcastMessage(message);
      }
    } catch (error) {
      console.error('Error handling message:', error);
    }
  }

  async broadcastMessage(message: MeshMessage): Promise<void> {
    const jsonString = JSON.stringify(message);
    const base64Value = Buffer.from(jsonString, 'utf-8').toString('base64');

    const promises = Array.from(this.connectedDevices.values()).map(
      async device => {
        try {
          await device.writeCharacteristicWithResponseForService(
            MESH_SERVICE_UUID,
            TX_CHARACTERISTIC_UUID,
            base64Value
          );
          console.log(`Broadcasted to ${device.id}`);
        } catch (error) {
          console.error(`Failed to broadcast to ${device.id}:`, error);
        }
      }
    );

    await Promise.allSettled(promises);
  }

  async sendEmergency(type: string, location?: { lat: number; lng: number }): Promise<void> {
    const message: MeshMessage = {
      id: `${Date.now()}-${Math.random().toString(36).substr(2, 9)}`,
      type: 'emergency',
      priority: 5,
      ttl: 10,
      senderId: 'mobile-device',
      timestamp: Date.now(),
      payload: {
        emergencyType: type,
        location: location,
        message: `${type} reported via mobile mesh`,
      },
    };

    this.messageCache.add(message.id);
    await this.broadcastMessage(message);
    console.log('Emergency broadcasted:', type);
  }

  getConnectedDevicesCount(): number {
    return this.connectedDevices.size;
  }

  async cleanup(): Promise<void> {
    this.stopScanning();
    
    for (const device of this.connectedDevices.values()) {
      try {
        await device.cancelConnection();
      } catch (error) {
        console.error('Error disconnecting:', error);
      }
    }
    
    this.connectedDevices.clear();
    this.messageCache.clear();
  }
}

export default new BLEMeshService();
