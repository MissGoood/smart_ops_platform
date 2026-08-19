# 智能运维平台 - 一键启动脚本
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  智能运维数据分析平台 启动中..." -ForegroundColor Yellow
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 启动 Django (端口 8000)
Write-Host "[1/3] 启动 Django 服务 (端口 8000)..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd backend/django_app; python manage.py runserver 8000"

Start-Sleep -Seconds 3

# 启动 Flask (端口 5000)
Write-Host "[2/3] 启动 Flask 服务 (端口 5000)..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd backend/flask_service; python run.py"

Start-Sleep -Seconds 3

# 启动 Tornado (端口 8888)
Write-Host "[3/3] 启动 Tornado 服务 (端口 8888)..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd backend/tornado_service; python server.py"

Start-Sleep -Seconds 3

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  所有服务已启动！" -ForegroundColor Yellow
Write-Host "  Django:  http://127.0.0.1:8000" -ForegroundColor White
Write-Host "  Flask:   http://127.0.0.1:5000" -ForegroundColor White
Write-Host "  Tornado: http://127.0.0.1:8888" -ForegroundColor White
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Pause