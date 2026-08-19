from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class MonitorItem(models.Model):
    """监控项定义"""

    # 指标类型选项
    METRIC_TYPES = [
        ('cpu', 'CPU使用率'),
        ('memory', '内存使用率'),
        ('disk', '磁盘使用率'),
        ('network', '网络流量'),
        ('response_time', '响应时间'),
        ('error_rate', '错误率'),
        ('qps', '每秒请求数'),
        ('connection', '连接数'),
    ]

    name = models.CharField(
        max_length=100,
        verbose_name='监控项名称',
        help_text='例如：Web服务器CPU使用率'
    )
    metric_type = models.CharField(
        max_length=50,
        choices=METRIC_TYPES,
        verbose_name='指标类型'
    )
    description = models.TextField(
        blank=True,
        verbose_name='描述',
        help_text='详细说明这个监控项的用途'
    )
    unit = models.CharField(
        max_length=20,
        blank=True,
        verbose_name='单位',
        help_text='例如：%、MB、ms'
    )

    # 告警阈值（可选）
    warning_threshold = models.FloatField(
        null=True,
        blank=True,
        verbose_name='警告阈值'
    )
    critical_threshold = models.FloatField(
        null=True,
        blank=True,
        verbose_name='严重阈值'
    )

    # 是否启用
    is_active = models.BooleanField(
        default=True,
        verbose_name='是否启用'
    )

    # 时间戳
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='创建时间'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='更新时间'
    )

    class Meta:
        db_table = 'monitor_items'
        verbose_name = '监控项'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
        # 唯一约束：同类型下名称不能重复
        unique_together = ['metric_type', 'name']

    def __str__(self):
        return f"{self.name} ({self.get_metric_type_display()})"

    def get_status_display(self):
        """获取当前状态"""
        if not self.is_active:
            return '已禁用'
        # 获取最新记录判断状态
        latest = self.records.first()
        if latest:
            if self.critical_threshold and latest.value >= self.critical_threshold:
                return '🔴 严重'
            if self.warning_threshold and latest.value >= self.warning_threshold:
                return '🟡 警告'
        return '🟢 正常'


class MonitorRecord(models.Model):
    """监控数据记录"""

    monitor_item = models.ForeignKey(
        MonitorItem,
        on_delete=models.CASCADE,
        related_name='records',
        verbose_name='监控项'
    )
    value = models.FloatField(
        verbose_name='指标值',
        validators=[MinValueValidator(0)]  # 值不能为负数
    )
    timestamp = models.DateTimeField(
        verbose_name='时间戳',
        help_text='数据采集的时间点'
    )

    # 额外信息（灵活扩展）
    metadata = models.JSONField(
        default=dict,
        blank=True,
        verbose_name='元数据',
        help_text='例如：{"server": "web-01", "region": "cn-east"}'
    )

    # 数据来源
    source = models.CharField(
        max_length=50,
        default='manual',
        verbose_name='数据来源',
        help_text='manual/api/agent/auto'
    )

    class Meta:
        db_table = 'monitor_records'
        verbose_name = '监控记录'
        verbose_name_plural = verbose_name
        ordering = ['-timestamp']
        # 索引优化查询
        indexes = [
            models.Index(fields=['monitor_item', '-timestamp']),
            models.Index(fields=['timestamp']),
        ]

    def __str__(self):
        return f"{self.monitor_item.name}: {self.value} at {self.timestamp}"

    @property
    def is_anomaly(self):
        """判断是否为异常值"""
        item = self.monitor_item
        if item.critical_threshold and self.value >= item.critical_threshold:
            return True
        return False