from rest_framework.views import APIView
from rest_framework.response import Response
from django.http import FileResponse
from .services import ReportGenerator


class DailyReportView(APIView):
    """生成日报"""

    def get(self, request):
        try:
            report_file = ReportGenerator.generate_daily_report()
            response = FileResponse(
                report_file,
                content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            )
            response['Content-Disposition'] = f'attachment; filename="日报.xlsx"'
            return response
        except Exception as e:
            return Response({'error': str(e)}, status=500)


class WeeklyReportView(APIView):
    """生成周报"""

    def get(self, request):
        try:
            report_file = ReportGenerator.generate_weekly_report()
            response = FileResponse(
                report_file,
                content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            )
            response['Content-Disposition'] = f'attachment; filename="周报.xlsx"'
            return response
        except Exception as e:
            return Response({'error': str(e)}, status=500)