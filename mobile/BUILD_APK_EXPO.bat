@echo off
echo ============================================
echo DISASTER ALERT - EAS Cloud APK Builder
echo ============================================
echo.

cd /d "C:\Users\thrin\Desktop\Major Project\DISASTER 2.0\mobile"

echo Step 1: Logging into Expo...
echo.
echo Please enter these credentials when prompted:
echo Email: ai.disaster.prediction.system@gmail.com
echo Password: Atomic.ai@2164
echo.
pause
call eas login
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ERROR: Login failed!
    pause
    exit /b 1
)

echo.
echo ============================================
echo Step 2: Starting Cloud APK Build...
echo ============================================
echo.
echo This will upload your code to Expo servers
echo and build the APK in the cloud.
echo.
echo Build time: approximately 10-15 minutes
echo.
pause

call eas build --platform android --profile preview --non-interactive

echo.
echo ============================================
echo BUILD STARTED!
echo ============================================
echo.
echo Your APK is being built on Expo servers.
echo.
echo Check the build status at: https://expo.dev/accounts/atmoic.ai/projects/disaster-alert-mesh/builds
echo.
echo You will receive a download link when the build completes!
echo.
pause
