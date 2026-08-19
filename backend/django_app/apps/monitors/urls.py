from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import MonitorItemViewSet, MonitorRecordViewSet

# 创建路由器
router = DefaultRouter()
router.register(r'items', MonitorItemViewSet, basename='monitor-item')
router.register(r'records', MonitorRecordViewSet, basename='monitor-record')

urlpatterns = [
    path('', include(router.urls)),
]