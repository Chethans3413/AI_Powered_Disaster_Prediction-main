# Android SDK Setup Guide

## Option 1: Install Android Studio (Recommended - Easiest)

### Download & Install:
1. Go to: https://developer.android.com/studio
2. Download Android Studio (latest version)
3. Run installer and follow setup wizard
4. During setup, make sure to install:
   - Android SDK
   - Android SDK Platform
   - Android Virtual Device

### Configure Environment Variables:
After installation, add these to your System Environment Variables:

**ANDROID_HOME**
```
C:\Users\YourUsername\AppData\Local\Android\Sdk
```

**Add to PATH:**
```
%ANDROID_HOME%\platform-tools
%ANDROID_HOME%\tools
%ANDROID_HOME%\tools\bin
```

### Verify Installation:
```powershell
adb version
```

---

## Option 2: Install Only Android SDK (Lightweight)

### Using Chocolatey:
```powershell
# Install Chocolatey first if you don't have it
Set-ExecutionPolicy Bypass -Scope Process -Force; [System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072; iex ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))

# Install Android SDK
choco install android-sdk -y

# Install required SDK packages
sdkmanager "platform-tools" "platforms;android-34" "build-tools;34.0.0"
```

### Manual Installation:
1. Download command-line tools: https://developer.android.com/studio#command-tools
2. Extract to: `C:\Android\sdk`
3. Set environment variable `ANDROID_HOME=C:\Android\sdk`
4. Add to PATH: `%ANDROID_HOME%\platform-tools`
5. Run: `sdkmanager --update`
6. Install packages:
   ```
   sdkmanager "platform-tools" "platforms;android-34" "build-tools;34.0.0"
   ```

---

## Option 3: Build Online (No Local Setup Needed)

### Use Expo Application Services (EAS):
```bash
# Install EAS CLI
npm install -g eas-cli

# Login to Expo
eas login

# Configure project
eas build:configure

# Build APK in cloud
eas build --platform android --profile preview
```

This builds your APK on Expo's cloud servers and downloads it when ready (takes 5-10 minutes).

---

## After Setup - Build Your APK:

### Method 1: Using React Native CLI
```powershell
cd "C:\Users\thrin\Desktop\Major Project\DISASTER 2.0\mobile"
npx react-native run-android --variant=release
```

### Method 2: Using Gradle Directly
```powershell
cd "C:\Users\thrin\Desktop\Major Project\DISASTER 2.0\mobile\android"
.\gradlew.bat assembleDebug
```

### Method 3: Using Our Build Script
```powershell
cd "C:\Users\thrin\Desktop\Major Project\DISASTER 2.0\mobile"
.\BUILD_APK_SIMPLE.bat
```

---

## APK Output Location:
After successful build, your APK will be at:
```
mobile\android\app\build\outputs\apk\debug\app-debug.apk
```

Transfer this file to your Android phone and install it!

---

## Troubleshooting:

### Error: "adb not found"
- Android SDK not installed or PATH not set
- Solution: Install Android Studio or set ANDROID_HOME

### Error: "Gradle wrapper not found"
- Run: `gradle wrapper --gradle-version=8.3` in android folder

### Error: "SDK location not found"
- Create `local.properties` in android folder:
  ```
  sdk.dir=C:\\Users\\YourUsername\\AppData\\Local\\Android\\Sdk
  ```

### Build taking too long?
- Use Expo EAS cloud build (Option 3 above)
- No local setup needed!

---

## Quick Start (Recommended):

**If you just want the APK quickly:**

1. Install Node.js (already done ✓)
2. Install Java JDK (already done ✓)
3. Install Expo EAS:
   ```
   npm install -g eas-cli
   eas login
   eas build --platform android
   ```
4. Download APK when build completes (10-15 min)

**No Android Studio needed with this method!**
