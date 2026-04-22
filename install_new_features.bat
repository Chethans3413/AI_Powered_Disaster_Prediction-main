@echo off
echo ==========================================
echo Installing Prediction and Admin Features
echo ==========================================
echo.

echo Step 1: Installing Backend Dependencies
echo ----------------------------------------
cd backend
pip install pyjwt==2.8.0 passlib[bcrypt]==1.7.4 python-jose[cryptography]==3.3.0
if %errorlevel% neq 0 (
    echo ERROR: Failed to install backend dependencies
    pause
    exit /b 1
)
cd ..

echo.
echo Step 2: Installing Frontend Dependencies
echo ----------------------------------------
cd frontend
call npm install chart.js react-chartjs-2
if %errorlevel% neq 0 (
    echo ERROR: Failed to install frontend dependencies
    pause
    exit /b 1
)
cd ..

echo.
echo ==========================================
echo Installation Complete!
echo ==========================================
echo.
echo New Features Installed:
echo   - Predictions Tab with AI Analytics
echo   - Admin Login System
echo   - Historical Data Management
echo.
echo Default Admin Credentials:
echo   Username: admin
echo   Password: Admin@123
echo.
echo Next Steps:
echo 1. Start backend: cd backend ^& python main.py
echo 2. Start frontend: cd frontend ^& npm run dev
echo 3. Access predictions at: http://localhost:3000/predictions
echo 4. Access admin at: http://localhost:3000/admin-login
echo.
echo For detailed guide, see PREDICTIONS_AND_ADMIN_GUIDE.md
echo.
pause
