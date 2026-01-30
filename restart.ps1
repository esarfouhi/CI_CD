# DeployFlow - Clean Restart Script
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  DeployFlow - Nettoyage Complet" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 1. Arrêter tous les processus Python
Write-Host "[1/5] Arret de tous les processus Python..." -ForegroundColor Yellow
Get-Process python -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2

# 2. Libérer le port 7860
Write-Host "[2/5] Liberation du port 7860..." -ForegroundColor Yellow
$port7860 = Get-NetTCPConnection -LocalPort 7860 -ErrorAction SilentlyContinue
if ($port7860) {
    $port7860 | ForEach-Object {
        Stop-Process -Id $_.OwningProcess -Force -ErrorAction SilentlyContinue
    }
}
Start-Sleep -Seconds 2

# 3. Vérifier que le port est libre
Write-Host "[3/5] Verification du port 7860..." -ForegroundColor Yellow
$portCheck = Get-NetTCPConnection -LocalPort 7860 -ErrorAction SilentlyContinue
if ($portCheck) {
    Write-Host "ERREUR: Le port 7860 est toujours occupe!" -ForegroundColor Red
    exit 1
}
else {
    Write-Host "OK: Port 7860 libre" -ForegroundColor Green
}

# 4. Démarrer le backend
Write-Host "[4/5] Demarrage du backend..." -ForegroundColor Yellow
$backendPath = Join-Path $PSScriptRoot "backend"
Set-Location $backendPath

Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$backendPath'; python app.py" -WindowStyle Normal

Start-Sleep -Seconds 5

# 5. Tester la connexion
Write-Host "[5/5] Test de connexion..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:7860/api/health" -UseBasicParsing -TimeoutSec 5
    if ($response.StatusCode -eq 200) {
        Write-Host "SUCCESS: Backend operationnel!" -ForegroundColor Green
        Write-Host ""
        Write-Host "========================================" -ForegroundColor Cyan
        Write-Host "  Backend: http://localhost:7860" -ForegroundColor Green
        Write-Host "  Frontend: http://localhost:5173" -ForegroundColor Green
        Write-Host "========================================" -ForegroundColor Cyan
    }
}
catch {
    Write-Host "ERREUR: Backend ne repond pas!" -ForegroundColor Red
    Write-Host "Verifiez le terminal du backend pour les erreurs." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Appuyez sur une touche pour continuer..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
