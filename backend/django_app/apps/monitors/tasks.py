from celery import shared_task
from apps.monitors.collector import collect_and_save

@shared_task
def collect_system_metrics():
    """定时采集系统指标"""
    try:
        data = collect_and_save()
        return {
            'status': 'success',
            'records': len(data) if isinstance(data, dict) else 0
        }
    except Exception as e:
        return {'status': 'error', 'message': str(e)}