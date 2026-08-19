from django.contrib import admin
from django.urls import path, include

from apps.reports.views import DailyReportView, WeeklyReportView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/monitors/', include('apps.monitors.urls')),
    # API浏览器登录
    path('api-auth/', include('rest_framework.urls')),

    path('api/reports/daily/', DailyReportView.as_view(), name='daily-report'),
    path('api/reports/weekly/', WeeklyReportView.as_view(), name='weekly-report'),
]