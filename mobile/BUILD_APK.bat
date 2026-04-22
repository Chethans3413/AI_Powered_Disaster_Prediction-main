@echo off
echo ========================================
echo   BUILDING DISASTER MESH APK
echo ========================================
echo.

cd /d "%~dp0"

echo [1/3] Installing dependencies...
call npm install --legacy-peer-deps
if errorlevel 1 (
    echo ERROR: npm install failed!
    pause
    exit /b 1
)

echo.
echo [2/3] Building APK...
cd android
call gradlew.bat assembleDebug
if errorlevel 1 (
    echo ERROR: Gradle build failed!
    cd ..
    pause
    exit /b 1
)

cd ..

echo.
echo ========================================
echo   BUILD SUCCESS!
echo ========================================
echo.
echo APK Location:
echo %CD%\android\app\build\outputs\apk\debug\app-debug.apk
echo.
echo Opening APK folder...
start explorer "%CD%\android\app\build\outputs\apk\debug\"

echo.
echo NEXT STEPS:
echo 1. Copy app-debug.apk to your phone
echo 2. Install the APK (enable Unknown Sources if needed)
echo 3. Open the app and grant Bluetooth + Location permissions
echo 4. Start discovering nearby devices!
echo.
pause
