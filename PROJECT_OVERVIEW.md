# 智能运维数据分析平台

## 🎯 项目简介
基于微服务架构的服务器监控平台，支持实时数据采集、智能分析和可视化展示。

## 🏗️ 技术架构

| 服务 | 框架 | 端口 | 作用 |
|------|------|------|------|
| 主服务 | Django + DRF | 8000 | 业务API、数据存储 |
| 清洗服务 | Flask + Pandas | 5000 | 数据清洗、格式转换 |
| 推送服务 | Tornado | 8888 | WebSocket实时推送 |

## 🚀 快速启动

### 方式1：一键启动（Windows PowerShell）
```powershell
.\start_all.ps1


# 终端1 - Django
cd backend/django_app && python manage.py runserver 8000

# 终端2 - Flask
cd backend/flask_service && python run.py

# 终端3 - Tornado
cd backend/tornado_service && python server.py

