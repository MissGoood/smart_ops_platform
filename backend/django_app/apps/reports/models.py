from django.db import models


class Report(models.Model):
    """报表"""
    REPORT_TYPES = [
        ('daily', '日报'),
        ('weekly', '周报'),
        ('monthly', '月报'),
        ('custom', '自定义'),
    ]

    FORMAT_CHOICES = [
        ('json', 'JSON'),
        ('excel', 'Excel'),
        ('pdf', 'PDF'),
    ]

    title = models.CharField(max_length=200, verbose_name='报表标题')
    report_type = models.CharField(
        max_length=20,
        choices=REPORT_TYPES,
        verbose_name='报表类型'
    )
    format = models.CharField(
        max_length=20,
        choices=FORMAT_CHOICES,
        default='json',
        verbose_name='报表格式'
    )
    metric_types = models.JSONField(
        default=list,
        verbose_name='包含的指标类型'
    )
    data = models.JSONField(
        default=dict,
        verbose_name='报表数据'
    )
    file = models.FileField(
        upload_to='reports/%Y/%m/',
        null=True,
        blank=True,
        verbose_name='报表文件'
    )
    start_time = models.DateTimeField(verbose_name='开始时间')
    end_time = models.DateTimeField(verbose_name='结束时间')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='生成时间')

    class Meta:
        db_table = 'reports'
        verbose_name = '报表'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} ({self.get_report_type_display()})"