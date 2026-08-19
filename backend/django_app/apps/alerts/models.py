from django.db import models
from apps.monitors.models import MonitorItem


class AlertRule(models.Model):
    """告警规则"""
    SEVERITY_CHOICES = [
        ('info', '信息'),
        ('warning', '警告'),
        ('critical', '严重'),
    ]

    OPERATOR_CHOICES = [
        ('gt', '大于'),
        ('lt', '小于'),
        ('gte', '大于等于'),
        ('lte', '小于等于'),
        ('eq', '等于'),
    ]

    name = models.CharField(max_length=100, verbose_name='规则名称')
    monitor_item = models.ForeignKey(
        MonitorItem,
        on_delete=models.CASCADE,
        verbose_name='监控项'
    )
    operator = models.CharField(
        max_length=10,
        choices=OPERATOR_CHOICES,
        default='gt',
        verbose_name='运算符'
    )
    threshold = models.FloatField(verbose_name='阈值')
    severity = models.CharField(
        max_length=20,
        choices=SEVERITY_CHOICES,
        default='warning',
        verbose_name='严重级别'
    )
    description = models.TextField(blank=True, verbose_name='规则描述')
    is_active = models.BooleanField(default=True, verbose_name='是否启用')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        db_table = 'alert_rules'
        verbose_name = '告警规则'
        verbose_name_plural = verbose_name

    def __str__(self):
        return f"{self.name} - {self.monitor_item.name}"


class Alert(models.Model):
    """告警记录"""
    STATUS_CHOICES = [
        ('triggered', '已触发'),
        ('acknowledged', '已确认'),
        ('resolved', '已解决'),
    ]

    alert_rule = models.ForeignKey(
        AlertRule,
        on_delete=models.CASCADE,
        verbose_name='告警规则'
    )
    monitor_item = models.ForeignKey(
        MonitorItem,
        on_delete=models.CASCADE,
        verbose_name='监控项'
    )
    message = models.TextField(verbose_name='告警消息')
    current_value = models.FloatField(verbose_name='当前值')
    severity = models.CharField(
        max_length=20,
        choices=AlertRule.SEVERITY_CHOICES,
        verbose_name='严重级别'
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='triggered',
        verbose_name='状态'
    )
    triggered_at = models.DateTimeField(auto_now_add=True, verbose_name='触发时间')
    resolved_at = models.DateTimeField(null=True, blank=True, verbose_name='解决时间')
    resolved_by = models.CharField(max_length=100, blank=True, verbose_name='处理人')

    class Meta:
        db_table = 'alerts'
        verbose_name = '告警记录'
        verbose_name_plural = verbose_name
        ordering = ['-triggered_at']

    def __str__(self):
        return f"[{self.get_severity_display()}] {self.message[:50]}"