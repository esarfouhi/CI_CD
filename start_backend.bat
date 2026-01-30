@echo off
echo ========================================
echo   DeployFlow - Demarrage Propre
echo ========================================
echo.

echo [1/4] Arret des anciens processus...
taskkill /F /IM python.exe /FI "WINDOWTITLE eq *app.py*" 2>nul
timeout /t 2 /nobreak >nul

echo [2/4] Verification du port 7860...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :7860') do (
    echo Fermeture du processus %%a
    taskkill /F /PID %%a 2>nul
)
timeout /t 2 /nobreak >nul

echo [3/4] Demarrage du backend...
cd /d "%~dp0backend"
start "DeployFlow Backend" cmd /k "python app.py"
timeout /t 5 /nobreak >nul

echo [4/4] Test de connexion...
python -c "import requests; r = requests.get('http://localhost:7860/api/health'); print('Backend Status:', r.status_code)"

echo.
echo ========================================
echo   Backend demarre sur port 7860
echo   Frontend: http://localhost:5173
echo ========================================
echo.
pause
