# 🚀 QUICK BUILD GUIDE - Build APK in 5 Minutes!

## ✅ Prerequisites (One-Time Setup)

### 1. Install Node.js
- Download: https://nodejs.org/ (LTS version 18+)
- Install and verify: `node --version`

### 2. Install Java JDK 17
- Download: https://adoptium.net/temurin/releases/
- Set JAVA_HOME environment variable
- Verify: `java -version`

### 3. Install Android SDK (via Android Studio OR Command Line)

**Option A: Android Studio (Recommended)**
1. Download: https://developer.android.com/studio
2. Install Android SDK (API 34)
3. Install Android SDK Build-Tools 34.0.0

**Option B: Command Line Tools Only**
```powershell
# Download cmdline-tools from https://developer.android.com/studio#command-tools
# Extract to C:\Android\cmdline-tools\latest\
# Set ANDROID_HOME=C:\Android
```

---

## 🎯 BUILD APK NOW (3 Commands!)

### Step 1: Install Dependencies (2 minutes)
```powershell
cd "C:\Users\thrin\Desktop\Major Project\DISASTER 2.0\mobile"
npm install
```

### Step 2: Build Debug APK (3 minutes)
```powershell
cd android
.\gradlew.bat assembleDebug
```

### Step 3: Find Your APK!
**Location:** `android\app\build\outputs\apk\debug\app-debug.apk`

```powershell
# Open folder with APK
explorer android\app\build\outputs\apk\debug\
```

---

## 📱 Install APK on Phone

### Method 1: USB Cable (ADB - Fastest!)
```powershell
# Enable USB Debugging on phone: Settings > Developer Options > USB Debugging
# Connect phone via USB

# Check device connected
adb devices

# Install APK
adb install android\app\build\outputs\apk\debug\app-debug.apk
```

### Method 2: Copy to Phone
1. Copy `app-debug.apk` to phone (USB, Google Drive, Bluetooth)
2. Open file on phone
3. Tap "Install" (allow Unknown Sources if prompted)

### Method 3: QR Code Share
```powershell
# Install Python QR code tool
pip install qr-filetransfer

# Share APK via QR code
qr-filetransfer android\app\build\outputs\apk\debug\app-debug.apk

# Scan QR code on phone to download
```

---

## 🎮 Using the App

### Features Included:
1. **🆘 Safety Center**
   - View disaster risks for your location
   - Emergency contacts
   - Nearby shelters
   - Weather alerts

2. **📡 Bluetooth Mesh Network**
   - Auto-discovers nearby phones
   - 6 Emergency buttons: Earthquake 🌊, Fire 🔥, Flood 💧, Hurricane 🌪️, Medical 🏥, Help 🆘
   - Multi-hop relay (up to 500m range)
   - Works 100% offline

3. **💬 Device-to-Device Chat**
   - Messages relay phone-to-phone
   - No internet required
   - Encrypted communication

### How to Test Mesh Network:
1. **Install app on 2+ phones**
2. **Open app on both phones**
3. **Wait 10-30 seconds** (phones auto-discover via Bluetooth)
4. **Phone A**: Tap "Fire 🔥" button
5. **Phone B**: Receives alert notification!
6. **Phone C** (out of range): Still receives alert relayed through Phone B

---

## 🔧 Troubleshooting

### Problem 1: `npm install` fails
**Solution:**
```powershell
# Clear cache and retry
npm cache clean --force
npm install
```

### Problem 2: Gradle build fails - "SDK not found"
**Solution:** Create `android\local.properties`:
```properties
sdk.dir=C:\\Users\\thrin\\AppData\\Local\\Android\\Sdk
```

### Problem 3: Gradle build fails - "Java not found"
**Solution:**
```powershell
# Set JAVA_HOME (adjust path to your JDK)
setx JAVA_HOME "C:\Program Files\Eclipse Adoptium\jdk-17.0.9.9-hotspot"

# Restart terminal and try again
```

### Problem 4: APK won't install on phone
**Solution:**
1. Settings > Security > Install Unknown Apps
2. Enable for your file manager/browser

### Problem 5: Bluetooth permissions denied
**Solution:**
1. Settings > Apps > Disaster Mesh > Permissions
2. Enable: Bluetooth, Location (required for BLE)

### Problem 6: No devices discovered
**Solution:**
- Ensure Bluetooth is ON
- Grant Location permission (Android requirement for BLE)
- Keep both phones on app screen for 30 seconds
- Check "Nearby Devices" count in app

---

## 📊 Build Info

- **App Name:** Disaster Alert Mesh
- **Package:** com.disastermesh
- **Version:** 1.0
- **Min Android:** 6.0 (API 23)
- **Target Android:** 14 (API 34)
- **APK Size:** ~30-40 MB
- **BLE Protocol:** Service UUID `12345678-1234-5678-1234-56789abcdef0`

---

## 🎉 SUCCESS CHECKLIST

- [ ] Node.js installed (`node --version`)
- [ ] Java JDK 17 installed (`java -version`)
- [ ] Android SDK installed
- [ ] `npm install` completed successfully
- [ ] `gradlew.bat assembleDebug` completed
- [ ] APK file exists at `android\app\build\outputs\apk\debug\app-debug.apk`
- [ ] APK installed on phone
- [ ] App opens successfully
- [ ] Bluetooth permission granted
- [ ] Location permission granted
- [ ] Tested with 2+ phones - devices discovered!

---

## 🔥 SUPER QUICK BUILD (Copy-Paste Commands)

```powershell
# Run these commands in PowerShell (copy all at once!)

cd "C:\Users\thrin\Desktop\Major Project\DISASTER 2.0\mobile"
npm install
cd android
.\gradlew.bat assembleDebug
explorer .\app\build\outputs\apk\debug\

# APK is ready! Transfer to phone and install.
```

---

## 🌐 Backend Connection (Optional)

The app works 100% offline via Bluetooth mesh. To connect to your disaster prediction backend:

1. **Start Backend:**
```powershell
cd "C:\Users\thrin\Desktop\Major Project\DISASTER 2.0"
python backend\main.py
```

2. **Update App Config** (if needed):
Edit `mobile\src\services\BLEMeshService.ts`:
```typescript
const BACKEND_URL = 'http://YOUR_PC_IP:8000';
```

3. **Rebuild APK** after config change

---

**Your app is ready! Start broadcasting emergency alerts via Bluetooth mesh! 🚨**
