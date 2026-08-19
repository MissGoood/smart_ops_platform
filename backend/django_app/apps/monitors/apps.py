from django.apps import AppConfig

class MonitorsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.monitors'  # 改成 apps.monitors
    verbose_name = '监控管理'