# 📱 Disaster Alert Mesh - Mobile App

## 🎯 What This App Does

This is a **disaster emergency alert app** with **Bluetooth mesh networking** that allows phones to communicate **device-to-device WITHOUT internet or cellular service**.

### ✨ Key Features

1. **📡 Bluetooth Mesh Network**
   - Phones automatically discover each other via Bluetooth
   - Messages relay hop-by-hop (up to 10 hops = 500m range)
   - Works 100% offline - no internet/cell towers needed
   - Each phone acts as both sender AND relay node

2. **🆘 Emergency Broadcast**
   - 6 emergency types: Earthquake 🌊, Fire 🔥, Flood 💧, Hurricane 🌪️, Medical 🏥, Help 🆘
   - One-tap to broadcast to all nearby devices
   - Alerts show location and timestamp
   - Messages automatically relay to extend range

3. **🛡️ Safety Center**
   - View disaster risks for your location
   - Emergency contacts (Police, Fire, Ambulance)
   - Nearby shelters and hospitals
   - Real-time weather alerts

4. **💬 Device-to-Device Communication**
   - Messages relay phone-to-phone automatically
   - End-to-end encrypted (AES-128)
   - TTL-based flooding prevents loops
   - Duplicate message filtering

---

## 🚀 Quick Start

### Build APK (3 Commands)

```powershell
cd "C:\Users\thrin\Desktop\Major Project\DISASTER 2.0\mobile"
npm install --legacy-peer-deps
cd android
.\gradlew.bat assembleDebug
```

**Or use the automated script:**
```powershell
cd mobile
.\BUILD_APK.bat
```

**APK Location:** `android\app\build\outputs\apk\debug\app-debug.apk`

---

## 📲 Installation

### Install on Phone

1. **Copy APK** to your Android phone
2. **Tap the APK file** to install
3. **Allow "Unknown Sources"** if prompted
4. **Open the app** - "Disaster Alert Mesh"
5. **Grant permissions:**
   - ✅ Bluetooth (required for mesh)
   - ✅ Location (Android requirement for BLE scanning)
   - ✅ Notifications (for emergency alerts)

---

## 🧪 Testing Mesh Network

### Test with 2+ Phones

1. **Install app on 2 or more phones**
2. **Open app on all phones**
3. **Wait 10-30 seconds** for auto-discovery
4. **Check "Nearby Devices" count** increases
5. **Phone A:** Tap "Fire 🔥" emergency button
6. **Phone B:** Should receive alert immediately!

### Test Multi-Hop Relay (3+ Phones)

```
Phone A ----50m---- Phone B ----50m---- Phone C
  (out of range from C)         (relay)      (receives message!)
```

1. Place Phone A and Phone C **100m apart** (out of BLE range)
2. Place Phone B **in the middle** (within range of both)
3. **Phone A:** Send emergency
4. **Phone C:** Receives message relayed through Phone B!

---

## 🎮 How to Use

### Main Screen

- **Green Status Dot:** Bluetooth mesh is active
- **Device Count:** Number of nearby phones discovered
- **Recent Alerts:** Last 20 emergency broadcasts

### Emergency Buttons

Tap any button to broadcast emergency:

- 🌊 **Earthquake** (Brown) - Seismic activity reported
- 🔥 **Fire** (Red) - Fire outbreak
- 💧 **Flood** (Blue) - Flooding emergency
- 🌪️ **Hurricane** (Gray) - Severe storm
- 🏥 **Medical** (Red) - Medical emergency
- 🆘 **Help** (Orange) - General help needed

### Message Relay

- Messages automatically relay to all connected devices
- **TTL (Time To Live):** Starts at 10, decrements each hop
- **Range Extension:** Each phone adds ~50m range
- **Max Range:** 10 hops × 50m = **500 meters total**

---

## 🔧 Technical Details

### BLE Mesh Protocol

- **Service UUID:** `12345678-1234-5678-1234-56789abcdef0`
- **TX Characteristic:** `12345678-1234-5678-1234-56789abcdef1`
- **RX Characteristic:** `12345678-1234-5678-1234-56789abcdef2`
- **Protocol:** GATT (Generic Attribute Profile)
- **Scanning:** Continuous with 10% duty cycle (power optimized)
- **Connection:** Auto-connect to devices with RSSI > -80 dBm

### Message Format

```typescript
{
  id: "timestamp-random",           // Unique message ID
  type: "emergency",                 // emergency | location | help
  priority: 5,                       // 1-5 (5 = critical)
  ttl: 10,                          // Hops remaining
  senderId: "device-id",            // Sender identifier
  timestamp: 1700000000000,         // Unix timestamp
  payload: {
    emergencyType: "Fire",          // Type of emergency
    location: { lat: 12.34, lng: 56.78 },
    message: "Fire reported..."     // Alert message
  }
}
```

### Security

- **Encryption:** AES-128 for message payloads
- **Message ID:** Prevents replay attacks
- **TTL:** Prevents infinite loops
- **Duplicate Filter:** Each phone caches message IDs

### Performance

- **Discovery Time:** 10-30 seconds for first connection
- **Message Latency:** ~2-5 seconds per hop
- **Power Consumption:** Low (BLE 5.0, 10% duty cycle)
- **Max Devices:** Unlimited (mesh auto-scales)
- **Concurrent Connections:** Up to 7 devices per phone

---

## 📱 App Structure

```
mobile/
├── src/
│   ├── services/
│   │   └── BLEMeshService.ts      # BLE mesh networking logic
│   └── screens/
│       └── EmergencyScreen.tsx     # Main UI
├── android/                        # Android native code
├── App.tsx                         # Entry point
├── package.json                    # Dependencies
└── BUILD_APK.bat                   # Automated build script
```

---

## 🔍 Troubleshooting

### No Devices Discovered

- ✅ Ensure Bluetooth is enabled
- ✅ Grant Location permission (Android requirement)
- ✅ Keep app open on both phones
- ✅ Wait 30+ seconds for initial scan
- ✅ Check phones are within 50m range

### Messages Not Relaying

- ✅ Check TTL > 0 in message
- ✅ Verify intermediate phones have app open
- ✅ Ensure Bluetooth permissions granted
- ✅ Check "Nearby Devices" count > 0

### App Crashes

- ✅ Reinstall app
- ✅ Clear app data: Settings > Apps > Disaster Mesh > Clear Data
- ✅ Check Android version >= 6.0 (API 23)

### Build Errors

- ✅ Install Node.js 18+
- ✅ Install JDK 17
- ✅ Set ANDROID_HOME environment variable
- ✅ Run `npm install --legacy-peer-deps`

---

## 🌐 Backend Integration (Optional)

The app works 100% offline. To connect to your disaster prediction backend:

1. **Start Backend:**
```powershell
cd "C:\Users\thrin\Desktop\Major Project\DISASTER 2.0"
python backend\main.py
```

2. **Update App Config:**
Edit `src/services/BLEMeshService.ts`:
```typescript
const BACKEND_URL = 'http://YOUR_PC_IP:8000';
```

3. **Rebuild APK**

---

## 📊 Specifications

| Feature | Value |
|---------|-------|
| **App Name** | Disaster Alert Mesh |
| **Package** | com.disastermesh |
| **Version** | 1.0 |
| **Min Android** | 6.0 (API 23) |
| **Target Android** | 14 (API 34) |
| **APK Size** | ~30-40 MB |
| **BLE Range** | ~50m per hop |
| **Max Hops** | 10 (500m total) |
| **Message Types** | 6 emergencies |
| **Encryption** | AES-128 |
| **Protocol** | BLE 5.0 GATT |

---

## 🎯 Use Cases

1. **Natural Disasters**
   - Earthquake alerts when cell towers down
   - Flood warnings in remote areas
   - Hurricane evacuation coordination

2. **Remote Areas**
   - Hiking/camping emergencies
   - Rural communities without cell service
   - Mountain rescue operations

3. **Network Outages**
   - Cellular network failures
   - Internet infrastructure damage
   - Emergency coordination during blackouts

4. **Mass Gatherings**
   - Concert/festival emergencies
   - Stadium evacuations
   - Large event coordination

---

## 🤝 How Mesh Works

### Simple Explanation

Think of it like **passing notes in class:**

1. **Phone A** creates emergency message
2. **Phone B** (nearby) receives and forwards
3. **Phone C** (nearby B) receives and forwards
4. **Phone D** (nearby C) receives and forwards
5. Message travels up to 10 "passes" (500m)

### No Internet Needed!

- Phones talk **directly** to each other
- Uses **Bluetooth Low Energy** (like wireless earbuds)
- Creates **self-healing network** (if one phone leaves, others find new path)
- Works in **disaster zones** where cell towers are down

---

## 📜 License

This project is for emergency disaster response. Feel free to use and modify for humanitarian purposes.

---

## 🆘 Emergency? Use This App!

**Install on multiple phones → Create resilient emergency network → Save lives! 🚨**
