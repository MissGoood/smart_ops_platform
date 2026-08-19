from django.urls import path
from .views import DailyReportView, WeeklyReportView

urlpatterns = [
    path('api/reports/daily/', DailyReportView.as_view(), name='daily-report'),
    path('api/reports/weekly/', WeeklyReportView.as_view(), name='weekly-report'),
]