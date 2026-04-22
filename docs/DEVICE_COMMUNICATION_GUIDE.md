# How Devices Communicate - Detailed Architecture

## Overview
This document explains exactly how different devices communicate in the disaster mesh network, from mobile phones to backend servers.

---

## Communication Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     CLOUD / ON-PREMISE SERVER                    │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  FastAPI Backend (Python)                                  │ │
│  │  - AI Model Training API                                   │ │
│  │  - Emergency Mesh API                                      │ │
│  │  - Message Gateway (online ↔ offline)                      │ │
│  └────────────────────────────────────────────────────────────┘ │
│           │                                   │                  │
│           │ HTTP/WebSocket                   │ HTTP REST API    │
│           ↓                                   ↓                  │
└───────────────────────────────────────────────────────────────────┘
            │                                   │
            │                                   │
  ┌─────────┴──────────┐           ┌──────────┴─────────┐
  │  Web Dashboard     │           │  Admin Portal       │
  │  (React/Browser)   │           │  (React/Browser)    │
  │  - View alerts     │           │  - Train models     │
  │  - Monitor system  │           │  - Upload datasets  │
  └────────────────────┘           └────────────────────┘

═══════════════════════════════════════════════════════════════════
              DEVICE-TO-DEVICE MESH LAYER (NO SERVER)
═══════════════════════════════════════════════════════════════════

    📱 Mobile A          📱 Mobile B          📱 Mobile C
   (Android/iOS)        (Android/iOS)        (Android/iOS)
         │                    │                    │
         │◄──BLE Mesh────────►│◄──BLE Mesh────────►│
         │   50m range        │   50m range        │
         │                    │                    │
    ┌────┴────┐          ┌────┴────┐          ┌────┴────┐
    │ BLE     │          │ BLE     │          │ BLE     │
    │ Service │          │ Service │          │ Service │
    │ UUID:   │          │ UUID:   │          │ UUID:   │
    │ 12345678│          │ 12345678│          │ 12345678│
    └─────────┘          └─────────┘          └─────────┘
```

---

## 1. Mobile Device → Mobile Device (BLE Mesh)

### How It Works

#### Step 1: Device Discovery (BLE Advertising)
```javascript
// Mobile A starts scanning
BLEManager.startDeviceScan(
  ['12345678-1234-5678-1234-56789abcdef0'], // Mesh service UUID
  { allowDuplicates: false },
  (error, device) => {
    if (device && device.name.includes('DisasterMesh')) {
      console.log('Found mesh device:', device.name);
      // Connect to it
    }
  }
);
```

**What happens:**
- Mobile A broadcasts BLE advertisements every 100ms
- Mobile B (within 50m) receives advertisement
- Mobile B sees service UUID `12345678-1234-5678-1234-56789abcdef0`
- Mobile B recognizes this as mesh network device
- Mobile B initiates GATT connection

#### Step 2: GATT Connection
```javascript
// Mobile B connects to Mobile A
const device = await mobileA.connect();
await device.discoverAllServicesAndCharacteristics();

// Subscribe to RX characteristic (receive messages)
await device.monitorCharacteristicForService(
  MESH_SERVICE_UUID,
  MESH_RX_CHAR_UUID, // 12345678-1234-5678-1234-56789abcdef1
  (error, characteristic) => {
    // This callback fires when Mobile A sends message
    const message = JSON.parse(atob(characteristic.value));
    console.log('Received:', message);
  }
);
```

**What happens:**
- BLE connection established (2-5 seconds)
- GATT service and characteristics discovered
- Mobile B subscribes to notifications on RX characteristic
- Now Mobile A can send messages to Mobile B

#### Step 3: Send Emergency Message
```javascript
// Mobile A broadcasts emergency
const message = {
  id: 'MSG-123456789',
  type: 1, // EMERGENCY
  sender: 'MOBILE-A-12345',
  payload: { message: 'Earthquake! Evacuate now!' },
  lat: 37.7749,
  lon: -122.4194,
  ttl: 10, // Will relay up to 10 times
  hops: 0
};

const base64 = btoa(JSON.stringify(message));

// Write to TX characteristic
await device.writeCharacteristicWithResponseForService(
  MESH_SERVICE_UUID,
  MESH_TX_CHAR_UUID, // 12345678-1234-5678-1234-56789abcdef2
  base64
);
```

**What happens:**
- Mobile A encodes message as base64 JSON
- Writes to TX characteristic (sends to Mobile B)
- Mobile B receives via RX notification
- Message appears on Mobile B's screen

#### Step 4: Message Relay (Multi-Hop)
```javascript
// Mobile B receives message from Mobile A
handleReceivedMessage(message) {
  // Check if already seen (duplicate detection)
  if (this.messageCache.has(message.id)) {
    console.log('Duplicate, ignoring');
    return;
  }
  
  // Add to cache
  this.messageCache.add(message.id);
  
  // Display to user
  showAlert(message.payload.message);
  
  // Relay to neighbors if TTL > 0
  if (message.ttl > 0) {
    message.ttl -= 1; // Decrement TTL
    message.hops += 1; // Increment hop count
    
    // Send to all connected devices except sender
    this.connectedDevices.forEach(device => {
      device.writeCharacteristic(/* message */);
    });
  }
}
```

**Full Relay Chain:**
```
Mobile A (Sender)
   ↓ BLE (50m)
Mobile B (Relay 1) - TTL: 9, Hops: 1
   ↓ BLE (50m)
Mobile C (Relay 2) - TTL: 8, Hops: 2
   ↓ BLE (50m)
Mobile D (Relay 3) - TTL: 7, Hops: 3
   ↓ BLE (50m)
Mobile E (Receiver) - Displays alert

Total Range: 200m (4 hops × 50m)
```

---

## 2. Mobile Device → Backend Server (HTTP API)

### When Online

```javascript
// Mobile app sends emergency to backend
const response = await fetch('http://server.com/api/v1/mesh/emergency-broadcast', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    message: 'Fire spreading rapidly',
    latitude: 37.7749,
    longitude: -122.4194,
    priority: 'critical'
  })
});

const result = await response.json();
console.log('Backend received:', result.message_id);
```

**What happens:**
1. Mobile app makes HTTP POST to backend
2. Backend receives emergency message
3. Backend stores in database
4. Backend broadcasts via SMS/Email to all users
5. Backend also broadcasts to any BLE mesh nodes connected to server

---

## 3. Backend Server → Mobile Devices (Push)

### Via BLE Mesh Node

```python
# Backend Python code
from emergency_mesh import BLEMeshNetwork

# Backend connects to BLE adapter
ble_mesh = BLEMeshNetwork()
await ble_mesh.start_scanning()

# Backend broadcasts to nearby mobile devices
await ble_mesh.broadcast_message(message)
```

**What happens:**
- Backend server has Bluetooth adapter (USB BLE dongle)
- Server acts as another mesh node
- Server broadcasts to Mobile A (within range)
- Mobile A relays to Mobile B, C, D... (mesh propagation)

### Via WebSocket (Real-time)

```javascript
// Mobile app maintains WebSocket connection
const ws = new WebSocket('ws://server.com/ws');

ws.onmessage = (event) => {
  const alert = JSON.parse(event.data);
  if (alert.type === 'emergency') {
    showEmergencyAlert(alert.message);
  }
};
```

**What happens:**
- Mobile maintains persistent WebSocket when online
- Backend pushes real-time alerts instantly
- No polling needed

---

## 4. Offline Queue Synchronization

### When Mobile Goes Offline → Online

```javascript
class OfflineQueue {
  queue = [];
  
  // When offline, messages stored locally
  queueMessage(message) {
    this.queue.push(message);
    AsyncStorage.setItem('offline_queue', JSON.stringify(this.queue));
  }
  
  // When online detected, sync queue
  async syncQueue() {
    const queue = JSON.parse(await AsyncStorage.getItem('offline_queue'));
    
    for (const message of queue) {
      try {
        await fetch('http://server.com/api/v1/mesh/sync', {
          method: 'POST',
          body: JSON.stringify(message)
        });
        
        // Remove from queue on success
        this.removeFromQueue(message.id);
      } catch (error) {
        console.log('Sync failed, will retry');
      }
    }
  }
}
```

**What happens:**
1. Mobile goes offline (no cellular/WiFi)
2. Emergency message stored in local AsyncStorage
3. Message broadcast via BLE mesh (works offline)
4. Mobile detects network restored (every 60 seconds check)
5. Queued messages synced to backend via HTTP
6. Backend updates database and notifies other users

---

## 5. WiFi Direct (High Bandwidth)

### For Large File Transfer

```javascript
// Mobile A becomes Group Owner
WiFiDirect.createGroup();
// Group Owner IP: 192.168.49.1

// Mobile B joins group
WiFiDirect.joinGroup('DIRECT-DisasterMesh');

// Mobile B sends large image
const socket = new Socket();
socket.connect(8888, '192.168.49.1');
socket.write(imageData); // 5MB image
```

**What happens:**
- BLE max throughput: ~20 KB/s
- WiFi Direct throughput: 10-50 MB/s
- Used for images, videos, large datasets
- Automatic group formation when needed

---

## Complete Message Flow Example

### Scenario: Earthquake Alert

```
1. Seismic Sensor → Backend Server (HTTP)
   POST /api/v1/predictions
   { "type": "earthquake", "magnitude": 7.2 }

2. Backend AI Model → Prediction
   Model predicts high probability (95% confidence)

3. Backend → All Mobile Devices (Multiple Channels)
   
   a) HTTP/WebSocket → Online mobiles
      - Instant push notification
   
   b) SMS Gateway → All registered users
      - Text message sent
   
   c) BLE Mesh → Nearby mobile devices
      - Backend broadcasts via BLE adapter
      - Mobile A receives and displays alert
      - Mobile A relays to Mobile B, C, D...
   
   d) Email → All users
      - HTML email with map

4. Mobile A → Nearby Devices (Peer-to-Peer)
   Mobile A's BLE service broadcasts:
   {
     type: 'EMERGENCY',
     message: 'EARTHQUAKE 7.2 - EVACUATE',
     lat: 37.7749,
     lon: -122.4194,
     ttl: 10
   }
   
   Mobile B, C, D, E all receive and relay
   
5. Mobile Devices → Backend (Acknowledgment)
   Each mobile sends:
   POST /api/v1/mesh/acknowledgment
   { "message_id": "...", "status": "received" }
```

---

## Key Differences: With Server vs Without Server

### WITH Backend Server (Online Mode)
```
Mobile A → HTTP → Backend → Database
                          ↓
                    SMS Gateway → All users
                          ↓
                    Email Server → All users
                          ↓
                    WebSocket → Online mobiles
                          ↓
                    BLE Mesh → Nearby mobiles
```

### WITHOUT Backend Server (Offline Mode)
```
Mobile A → BLE → Mobile B → BLE → Mobile C → BLE → Mobile D
             (50m)        (50m)         (50m)

All devices act independently
Messages relayed device-to-device
No internet required
No cellular required
No backend server required
```

---

## Implementation Files

### Backend (Python)
- `emergency_mesh/mesh_protocol.py` - Message format, routing logic
- `emergency_mesh/ble_mesh.py` - BLE scanning, GATT server
- `emergency_mesh/wifi_direct.py` - WiFi Direct groups
- `backend/app/api/emergency_mesh.py` - HTTP API endpoints

### Mobile (React Native / JavaScript)
- `src/services/BLEMeshService.js` - BLE scanning, message relay
- `src/screens/EmergencyScreen.js` - UI for emergency broadcasts
- Uses `react-native-ble-plx` library for BLE operations

### Communication Protocols
- **BLE GATT**: Service UUID `12345678-1234-5678-1234-56789abcdef0`
- **HTTP REST**: `POST /api/v1/mesh/emergency-broadcast`
- **WebSocket**: `ws://server.com/ws` (real-time push)
- **WiFi Direct**: TCP port 8888 (peer-to-peer)

---

## Testing Communication

### Test BLE Mesh (2 Phones)
1. Install app on Phone A and Phone B
2. Enable Bluetooth on both
3. Launch app on both phones
4. Phone A: Press "Send Emergency"
5. Phone B: Should receive alert within 2 seconds
6. Check app logs to see relay hops

### Test Multi-Hop (3+ Phones)
1. Install on Phones A, B, C
2. Place Phone B between A and C (out of direct range)
3. Phone A: Send emergency
4. Phone B: Relays message
5. Phone C: Receives via relay
6. Verify hop count = 2

### Test Backend Integration
```bash
# Start backend
python -m uvicorn backend.main:app --reload

# Send emergency from mobile
# Check backend logs
# Verify message stored in database
```

---

## Summary

**Device Communication Methods:**
1. ✅ **Mobile ↔ Mobile**: BLE mesh (50m range, 10 hops = 500m)
2. ✅ **Mobile → Backend**: HTTP REST API (when online)
3. ✅ **Backend → Mobile**: WebSocket push (real-time)
4. ✅ **Backend ↔ Mobile**: BLE mesh (if server has BLE adapter)
5. ✅ **Mobile ↔ Mobile**: WiFi Direct (high bandwidth, 200m range)

**Key Point**: The mesh network can work **completely independently** of the backend server. Each mobile device discovers neighbors, relays messages, and maintains local queue. Backend is optional enhancement for online features.
