# 📱 Build APK Instructions for Disaster Mesh App

## ✅ What's Included
- **BLE Mesh Networking**: Device-to-device communication
- **6 Emergency Types**: Earthquake, Fire, Flood, Hurricane, Medical, Help
- **Offline Support**: No internet/backend required
- **Auto-Discovery**: Finds nearby devices automatically
- **Message Relay**: Multi-hop (up to 10 hops, 500m range)

---

## 🚀 Quick Build (Using React Native CLI)

### Prerequisites
1. **Node.js 18+** - [Download](https://nodejs.org/)
2. **Android Studio** - [Download](https://developer.android.com/studio)
3. **JDK 17** - Included with Android Studio
4. **React Native CLI**: `npm install -g react-native-cli`

### Setup Android SDK
```bash
# Set environment variables (add to ~/.bashrc or System Environment Variables)
export ANDROID_HOME=$HOME/Android/Sdk
export PATH=$PATH:$ANDROID_HOME/emulator
export PATH=$PATH:$ANDROID_HOME/tools
export PATH=$PATH:$ANDROID_HOME/tools/bin
export PATH=$PATH:$ANDROID_HOME/platform-tools
```

---

## 📦 Build Steps

### Step 1: Install Dependencies
```bash
cd mobile
npm install
```

### Step 2: Generate Debug Keystore
```bash
cd android/app
keytool -genkey -v -keystore debug.keystore -storepass android -alias androiddebugkey -keypass android -keyalg RSA -keysize 2048 -validity 10000
cd ../..
```

### Step 3: Build Debug APK (Fast)
```bash
# Build debug APK (unsigned, for testing)
cd android
./gradlew assembleDebug
cd ..
```

**Output**: `android/app/build/outputs/apk/debug/app-debug.apk`

### Step 4: Build Release APK (Optimized)
```bash
# Build release APK (smaller size, better performance)
cd android
./gradlew assembleRelease
cd ..
```

**Output**: `android/app/build/outputs/apk/release/app-release.apk`

---

## 🪟 Windows PowerShell Commands

```powershell
# Navigate to mobile directory
cd "c:\Users\thrin\Desktop\Major Project\DISASTER 2.0\mobile"

# Install dependencies
npm install

# Generate keystore (if not exists)
cd android\app
keytool -genkey -v -keystore debug.keystore -storepass android -alias androiddebugkey -keypass android -keyalg RSA -keysize 2048 -validity 10000
cd ..\..

# Build debug APK
cd android
.\gradlew.bat assembleDebug
cd ..

# APK location
echo "APK: android\app\build\outputs\apk\debug\app-debug.apk"
```

---

## 📱 Install APK on Phone

### Method 1: USB Cable (ADB)
```bash
# Enable USB Debugging on phone (Settings > Developer Options)
# Connect phone via USB

# List connected devices
adb devices

# Install APK
adb install android/app/build/outputs/apk/debug/app-debug.apk
```

### Method 2: Direct Transfer
1. Copy APK to phone via USB, Bluetooth, or Google Drive
2. Open file on phone
3. Allow "Install from Unknown Sources" if prompted
4. Tap "Install"

### Method 3: Share via Web
```bash
# Start simple HTTP server in APK directory
cd android/app/build/outputs/apk/debug
python -m http.server 8000

# On phone browser: http://YOUR_PC_IP:8000
# Download and install app-debug.apk
```

---

## 🔧 Common Issues

### Issue 1: Gradle Build Failed
**Error**: `Could not find tools.jar`
**Solution**: 
```bash
# Set JAVA_HOME to JDK 17
export JAVA_HOME=/path/to/jdk-17
# Or in Windows: setx JAVA_HOME "C:\Program Files\Java\jdk-17"
```

### Issue 2: SDK Not Found
**Error**: `SDK location not found`
**Solution**: Create `android/local.properties`:
```properties
sdk.dir=C:\\Users\\YourName\\AppData\\Local\\Android\\Sdk
```

### Issue 3: BLE Permissions Denied
**Solution**: On Android 12+, grant permissions manually:
- Settings > Apps > Disaster Mesh > Permissions
- Enable: Bluetooth, Location

### Issue 4: APK Install Blocked
**Solution**: Enable "Install Unknown Apps":
- Settings > Security > Install Unknown Apps
- Allow for your file manager/browser

---

## 🧪 Testing the App

### Test on Single Phone
1. Install APK
2. Open app (should show "0 devices in mesh")
3. Tap any emergency button
4. Message should appear in "Recent Alerts"

### Test with 2+ Phones
1. Install APK on 2+ phones
2. Enable Bluetooth on all devices
3. Open app on all phones
4. Wait 10-30 seconds for auto-discovery
5. Device count should increase (e.g., "2 devices in mesh")
6. Tap "Fire" on Phone A
7. Phone B should receive alert and show notification

### Test Message Relay (3+ Phones)
1. Place Phone A and Phone C far apart (out of BLE range)
2. Place Phone B in middle (within range of both)
3. Send emergency from Phone A
4. Phone C should receive message (relayed via Phone B)

---

## 📊 App Features

### Emergency Types
- 🌊 **Earthquake** (Brown)
- 🔥 **Fire** (Red)
- 💧 **Flood** (Blue)
- 🌪️ **Hurricane** (Gray)
- 🏥 **Medical** (Red)
- 🆘 **Help Needed** (Orange)

### Network Info
- **Range**: ~50m per hop, 500m total (10 hops)
- **Latency**: ~2-5 seconds per hop
- **Max Devices**: Unlimited (mesh auto-scales)
- **Power**: Low power (BLE 5.0)
- **Offline**: 100% offline capable

### Permissions Required
- ✅ Bluetooth (scan, connect, advertise)
- ✅ Location (required for BLE scanning on Android)
- ❌ Internet (optional, for backend sync)

---

## 🎯 Next Steps

### For Development
```bash
# Run on connected device
npm run android

# View logs
adb logcat | grep "BLE"
```

### For Production
1. Generate proper signing key:
```bash
keytool -genkey -v -keystore release.keystore -alias release -keyalg RSA -keysize 2048 -validity 10000
```

2. Update `android/app/build.gradle`:
```gradle
signingConfigs {
    release {
        storeFile file('release.keystore')
        storePassword 'YOUR_PASSWORD'
        keyAlias 'release'
        keyPassword 'YOUR_PASSWORD'
    }
}
```

3. Build signed release:
```bash
cd android && ./gradlew assembleRelease
```

---

## 📞 Support

### Backend Integration (Optional)
To connect to your disaster prediction backend:

1. Update `src/services/BLEMeshService.ts`:
```typescript
const BACKEND_URL = 'http://YOUR_SERVER_IP:8000';
```

2. Add sync function:
```typescript
async syncToBackend(message: MeshMessage) {
  try {
    await fetch(`${BACKEND_URL}/api/v1/mesh/emergency-broadcast`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(message)
    });
  } catch (error) {
    console.log('Backend offline, using mesh only');
  }
}
```

### File Structure
```
mobile/
├── android/              # Android native code
│   ├── app/
│   │   ├── build.gradle  # App config
│   │   └── src/main/
│   │       └── AndroidManifest.xml  # Permissions
│   └── build.gradle      # Project config
├── src/
│   ├── services/
│   │   └── BLEMeshService.ts  # BLE mesh logic
│   └── screens/
│       └── EmergencyScreen.tsx  # Main UI
├── App.tsx               # Entry point
├── package.json          # Dependencies
└── BUILD_APK_INSTRUCTIONS.md  # This file
```

---

## ✅ Checklist

- [ ] Node.js 18+ installed
- [ ] Android Studio installed
- [ ] JDK 17 configured
- [ ] Android SDK installed
- [ ] `npm install` completed
- [ ] Debug keystore generated
- [ ] APK built successfully
- [ ] APK installed on phone
- [ ] Bluetooth enabled
- [ ] Permissions granted
- [ ] App opens successfully
- [ ] Tested with 2+ devices

---

**APK Size**: ~30-40 MB  
**Min Android**: 6.0 (API 23)  
**Target Android**: 14 (API 34)  
**React Native**: 0.73.2  
**BLE Library**: react-native-ble-plx 3.1.2

🎉 **You now have a fully functional offline disaster alert mesh network app!**
