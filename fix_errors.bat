@echo off
echo ==========================================
echo Fixing Missing Dependencies
echo ==========================================
echo.

echo Step 1: Installing Backend Dependencies
echo ----------------------------------------
cd backend
pip install pydantic[email]
pip install pyjwt==2.8.0
pip install passlib[bcrypt]==1.7.4
pip install python-jose[cryptography]==3.3.0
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
echo All Dependencies Installed Successfully!
echo ==========================================
echo.
echo Next Steps:
echo 1. Open Terminal 1 and run: cd backend ^& python main.py
echo 2. Open Terminal 2 and run: cd frontend ^& npm run dev
echo 3. Access app at: http://localhost:3000
echo.
pause
