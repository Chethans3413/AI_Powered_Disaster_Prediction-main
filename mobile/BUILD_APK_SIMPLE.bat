@echo off
echo ============================================
echo DISASTER ALERT - APK Build Script
echo ============================================
echo.

echo Step 1: Checking Java installation...
java -version
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Java not found! Please install JDK first.
    pause
    exit /b 1
)
echo ✓ Java is installed
echo.

echo Step 2: Installing Gradle if needed...
where gradle >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo Installing Gradle via Chocolatey...
    choco install gradle -y
    if %ERRORLEVEL% NEQ 0 (
        echo.
        echo Please install Gradle manually from: https://gradle.org/install/
        echo Or install Chocolatey first: https://chocolatey.org/install
        pause
        exit /b 1
    )
)
echo ✓ Gradle is available
echo.

echo Step 3: Setting up Gradle wrapper...
cd android
gradle wrapper --gradle-version=8.3
echo.

echo Step 4: Building APK...
gradlew.bat assembleDebug
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ERROR: Build failed! Check error messages above.
    pause
    exit /b 1
)
echo.

echo ============================================
echo ✓ APK BUILD SUCCESSFUL!
echo ============================================
echo.
echo Your APK is located at:
echo android\app\build\outputs\apk\debug\app-debug.apk
echo.
echo File size:
dir /s android\app\build\outputs\apk\debug\app-debug.apk | find "app-debug.apk"
echo.
echo You can now install this APK on your Android phone!
echo.
pause
