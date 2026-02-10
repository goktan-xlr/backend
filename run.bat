@echo off
echo Flows API baslatiliyor...
echo.
echo Swagger acmak icin tarayicida su adresi acin: http://127.0.0.1:8000/docs
echo Veya once http://127.0.0.1:8000 acin, oradaki "Swagger UI" linkine tiklayin.
echo.
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
