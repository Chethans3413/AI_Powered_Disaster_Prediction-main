# EXPO LOGIN & BUILD INSTRUCTIONS

## Your Expo Account Credentials:
- **Email**: ai.disaster.prediction.system@gmail.com
- **Password**: Atomic.ai@2164
- **Username**: atmoic.ai

---

## METHOD 1: Use Batch Script (Easiest)

1. **Double-click**: `BUILD_APK_EXPO.bat`
2. When prompted, press ENTER
3. Enter email: `ai.disaster.prediction.system@gmail.com`
4. Enter password: `Atomic.ai@2164`
5. Wait for build to complete (~15 minutes)
6. Download APK from link provided

---

## METHOD 2: Manual Commands

Open PowerShell in the mobile folder and run:

```powershell
cd "C:\Users\thrin\Desktop\Major Project\DISASTER 2.0\mobile"

# Step 1: Login
eas login
# Enter: ai.disaster.prediction.system@gmail.com
# Enter: Atomic.ai@2164

# Step 2: Build APK
eas build --platform android --profile preview
```

---

## METHOD 3: Login via Browser

If the command-line login doesn't work:

1. Run: `eas login --web`
2. Browser will open
3. Login with your credentials
4. Return to terminal
5. Run: `eas build --platform android --profile preview`

---

## After Build Starts:

You'll see output like:
```
✔ Build started
✔ Build ID: abc123-def456-ghi789
✔ Build URL: https://expo.dev/accounts/atmoic.ai/projects/disaster-alert-mesh/builds/abc123
```

---

## Monitoring Build Progress:

- **Web Dashboard**: https://expo.dev/accounts/atmoic.ai/projects
- **Terminal**: Build status will update in real-time
- **Email**: Expo will send notification when complete

---

## Download APK:

When build completes, you'll get:
```
✔ Build finished!
✔ APK Download: https://expo.dev/artifacts/eas/[unique-id].apk
```

Click the link to download your APK file!

---

## Install on Phone:

1. Download APK from Expo link
2. Transfer to Android phone (USB/email/cloud)
3. Enable "Install from Unknown Sources"
4. Tap APK file → Install
5. Open app and grant Bluetooth + Location permissions
6. Start using emergency mesh network!

---

## Troubleshooting:

### "Account not found"
- Create account first at: https://expo.dev/signup
- Use email: ai.disaster.prediction.system@gmail.com

### "Authentication failed"
- Double-check password: Atomic.ai@2164
- Try resetting password at expo.dev

### "Project not configured"
- Run: `eas build:configure`
- Select Android
- Confirm settings

### Build fails
- Check error message in terminal
- Visit build URL for detailed logs
- Most common: Missing app.json config (already fixed!)

---

## Build Time:

- **Queue time**: 0-5 minutes (depends on Expo server load)
- **Build time**: 10-15 minutes (compiling Android APK)
- **Total**: ~15-20 minutes

You can close the terminal while it builds - check the web dashboard for progress!
