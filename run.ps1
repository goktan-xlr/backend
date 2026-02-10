# Flows API - Sunucuyu baslatir
Write-Host "Flows API baslatiliyor..." -ForegroundColor Green
Write-Host "Swagger: http://127.0.0.1:8000/docs" -ForegroundColor Cyan
Write-Host "Tarayicida bu adresi acin." -ForegroundColor Yellow
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
