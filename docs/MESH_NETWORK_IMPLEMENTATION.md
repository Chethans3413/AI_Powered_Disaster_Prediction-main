# Emergency Mesh Network - Implementation Guide

## Overview
Complete Bluetooth Low Energy (BLE) mesh and WiFi Direct implementation for offline emergency communication during disaster scenarios.

## Architecture

### Components

#### 1. **mesh_protocol.py**
Core protocol implementation:
- Message structure with TTL-based routing
- Priority-based message queuing (CRITICAL > HIGH > MEDIUM > LOW)
- Duplicate detection using message ID cache
- Cryptographic signing and encryption (AES-128)
- Routing table for multi-hop mesh topology
- Message types: EMERGENCY, LOCATION, HELP_REQUEST, STATUS_UPDATE, ALERT_BROADCAST

#### 2. **ble_mesh.py**
Bluetooth Low Energy mesh networking:
- BLE advertising and scanning for device discovery
- GATT-based communication between mesh nodes
- Flooding-based message relay protocol
- Power-optimized duty cycling (10% scan duty cycle)
- Auto-connect to nearby devices based on RSSI
- Message relay with TTL decrement

#### 3. **wifi_direct.py**
WiFi Direct P2P high-bandwidth communication:
- Group owner election based on battery, signal strength, processing power
- TCP socket communication over WiFi Direct link
- Large file transfers (images, videos)
- Automatic group formation and dissolution
- Fallback when BLE capacity is insufficient

#### 4. **offline_sync.py**
Store-and-forward offline message queue:
- Priority-based message queue (CRITICAL messages first)
- Persistent queue storage to disk (survives app restart)
- Exponential backoff retry strategy
- Network connectivity monitoring
- Automatic sync when network restored

## Features Implemented

### ✅ BLE Mesh Networking
- **Device Discovery**: Continuous BLE scanning with configurable duty cycle
- **Mesh Formation**: Automatic connection to nearby devices
- **Message Relay**: TTL-based flooding with duplicate detection
- **Power Optimization**: Adaptive scan intervals based on activity

### ✅ WiFi Direct P2P
- **Group Owner Election**: Score-based election (battery 40%, signal 30%, capability 30%)
- **High-Bandwidth Transfer**: TCP sockets for large data
- **Peer Discovery**: Automatic peer finding
- **Group Management**: Create, join, dissolve groups

### ✅ Offline Communication
- **Message Queue**: Persistent priority-based queue
- **Store-and-Forward**: Guaranteed delivery when network restored
- **Retry Logic**: Exponential backoff (1min, 2min, 4min, 8min, 16min, 32min, 60min)
- **Network Monitoring**: Automatic online/offline detection

### ✅ Security
- **Message Signing**: SHA-256 HMAC signatures
- **Encryption**: AES-128 encryption for sensitive payloads
- **Anonymization**: Optional anonymous broadcasting

## API Endpoints

### Emergency Communication
```http
POST /api/v1/mesh/emergency-broadcast
{
  "message": "Earthquake detected, evacuate immediately",
  "latitude": 37.7749,
  "longitude": -122.4194,
  "priority": "critical"
}
```

### Location Sharing
```http
POST /api/v1/mesh/share-location
{
  "latitude": 37.7749,
  "longitude": -122.4194,
  "status": "safe"
}
```

### Help Request
```http
POST /api/v1/mesh/help-request
{
  "message": "Trapped in building, need rescue",
  "latitude": 37.7749,
  "longitude": -122.4194
}
```

### Network Status
```http
GET /api/v1/mesh/network-status
```

Response:
```json
{
  "is_online": false,
  "ble_status": "scanning",
  "wifi_direct_status": "group_owner",
  "mesh_protocol_active": true,
  "connected_devices": 5,
  "queued_messages": 12
}
```

### BLE Device Discovery
```http
POST /api/v1/mesh/start-ble-scan?duration=30
GET /api/v1/mesh/nearby-devices
POST /api/v1/mesh/stop-ble-scan
```

### Offline Queue Management
```http
POST /api/v1/mesh/sync-offline-queue
GET /api/v1/mesh/queue-summary
```

### Statistics
```http
GET /api/v1/mesh/statistics
```

## How It Works

### Message Flow

1. **User sends emergency message**
   → API receives request
   → Creates MeshMessage with CRITICAL priority
   → Adds to offline queue (persistent)
   → Broadcasts via BLE mesh
   → Broadcasts via WiFi Direct
   → Returns success to user

2. **BLE Mesh Relay**
   → Device A broadcasts message
   → Device B receives (within BLE range)
   → Device B checks: duplicate? TTL > 0? not sender?
   → Device B decrements TTL
   → Device B rebroadcasts to all neighbors
   → Process repeats up to 10 hops

3. **Offline Queue Sync**
   → Network connectivity detected
   → Offline queue processed (CRITICAL first)
   → Messages sent via online API
   → On success: remove from queue
   → On failure: increment retry count, wait exponentially
   → Max 10 retries, then discard

### BLE Mesh Protocol

**Message Format:**
```
{
  message_id: UUID (128 bits)
  message_type: 0x01-0x07 (8 bits)
  priority: 0-3 (8 bits)
  sender_id: Device UUID (128 bits)
  payload: JSON (variable)
  latitude: Float (32 bits)
  longitude: Float (32 bits)
  timestamp: Unix epoch (32 bits)
  ttl: 0-10 (8 bits)
  hop_count: 0-10 (8 bits)
  signature: SHA-256 (256 bits)
  encrypted: Boolean (1 bit)
}
```

**Routing Algorithm:**
1. Receive message via BLE notification
2. Check message_id in cache (duplicate detection)
3. If duplicate → discard
4. If new → add to cache
5. If TTL > 0 → decrement TTL, relay to all neighbors
6. If TTL == 0 → process locally, don't relay

### WiFi Direct Group Formation

**Election Process:**
1. All devices broadcast capabilities:
   - Battery level (0-100%)
   - Signal strength (RSSI)
   - Processing power
   - Network throughput

2. Each device computes suitability score:
   ```
   score = (battery/100 * 0.4) + 
           ((rssi+100)/100 * 0.3) + 
           (capability_score * 0.3)
   ```

3. Device with highest score becomes Group Owner

4. Group Owner creates WiFi Direct group:
   - Generates SSID: `DIRECT-<name>`
   - Generates passphrase
   - Starts TCP server on port 8888

5. Clients connect to group and establish TCP connections

## Usage Examples

### Python Client Example
```python
import aiohttp
import asyncio

async def send_emergency():
    async with aiohttp.ClientSession() as session:
        data = {
            "message": "Fire spreading rapidly",
            "latitude": 37.7749,
            "longitude": -122.4194,
            "priority": "critical"
        }
        
        async with session.post(
            "http://localhost:8000/api/v1/mesh/emergency-broadcast",
            json=data
        ) as response:
            result = await response.json()
            print(f"Broadcast sent: {result['message_id']}")

asyncio.run(send_emergency())
```

### JavaScript/React Example
```javascript
async function broadcastEmergency(message, lat, lon) {
  const response = await fetch('/api/v1/mesh/emergency-broadcast', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      message: message,
      latitude: lat,
      longitude: lon,
      priority: 'critical'
    })
  });
  
  const result = await response.json();
  console.log('Broadcast ID:', result.message_id);
}
```

## Installation

### Backend Dependencies
```bash
pip install bleak==0.22.3 cryptography==43.0.3
```

### Platform Requirements

**Linux:**
```bash
# Install BlueZ (Bluetooth stack)
sudo apt-get install bluetooth bluez
sudo systemctl start bluetooth
```

**Windows:**
- Built-in Bluetooth support
- No additional setup required

**macOS:**
- Built-in Bluetooth support
- May require Xcode command line tools

## Testing

### Unit Tests
```bash
# Test mesh protocol
python -m pytest tests/test_mesh_protocol.py

# Test BLE mesh
python -m pytest tests/test_ble_mesh.py

# Test WiFi Direct
python -m pytest tests/test_wifi_direct.py

# Test offline sync
python -m pytest tests/test_offline_sync.py
```

### Integration Tests
```bash
# Test full mesh network
python -m pytest tests/test_mesh_integration.py
```

### Manual Testing
```bash
# Start backend
python -m uvicorn backend.main:app --reload

# In another terminal, test emergency broadcast
curl -X POST http://localhost:8000/api/v1/mesh/emergency-broadcast \
  -H "Content-Type: application/json" \
  -d '{"message":"Test emergency","latitude":37.7749,"longitude":-122.4194,"priority":"critical"}'

# Check network status
curl http://localhost:8000/api/v1/mesh/network-status

# View statistics
curl http://localhost:8000/api/v1/mesh/statistics
```

## Performance Characteristics

### BLE Mesh
- **Range**: 10-50 meters per hop
- **Hops**: Up to 10 hops (100-500m total range)
- **Latency**: 100-500ms per hop
- **Throughput**: ~20 KB/s per connection
- **Power**: Low (optimized duty cycle)

### WiFi Direct
- **Range**: 50-200 meters
- **Latency**: 10-50ms
- **Throughput**: 10-50 MB/s
- **Power**: High (use sparingly)

### Offline Queue
- **Capacity**: 1000 messages (configurable)
- **Persistence**: Disk storage (survives restart)
- **Retry**: Exponential backoff up to 10 attempts
- **Priority**: CRITICAL messages always processed first

## Troubleshooting

### BLE Not Working
1. Check Bluetooth is enabled
2. Verify permissions (location permission on Android)
3. Check `bleak` library installed
4. View logs: `logger.setLevel(logging.DEBUG)`

### WiFi Direct Not Connecting
1. Ensure devices on same network
2. Check firewall not blocking port 8888
3. Verify WiFi Direct supported (not all devices support it)

### Messages Not Relaying
1. Check TTL > 0
2. Verify not duplicate (check message cache)
3. Ensure devices within range
4. Check BLE scanning active

## Future Enhancements

### Planned Features
- [ ] Mesh network visualization
- [ ] Voice message support
- [ ] Image/video sharing over WiFi Direct
- [ ] LoRa (Long Range) mesh for rural areas
- [ ] Satellite communication fallback
- [ ] Multi-language support for messages
- [ ] End-to-end encryption (E2EE)
- [ ] Message acknowledgments
- [ ] Delivery receipts

### Patent Coverage
All mesh networking features are covered under patent claims:
- **Claim 2**: Offline Emergency Communication Method
- **Claim 7**: BLE mesh routing algorithm
- **Claim 10**: WiFi Direct group formation
- **Claim 13**: BLE message format
- **Claim 14**: Power optimization
- **Claim 26**: Online/offline integration

## License
Proprietary - See PATENT_APPLICATION.md

## Support
For issues or questions, contact: [Your Contact Info]

---

**Implementation Status**: ✅ Complete and Ready for Testing
**Last Updated**: November 16, 2025
**Version**: 1.0.0
