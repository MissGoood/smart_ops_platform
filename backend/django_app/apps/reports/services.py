import pandas as pd
import numpy as np
from io import BytesIO
from datetime import datetime, timedelta
from django.core.files.base import ContentFile
from apps.monitors.models import MonitorItem, MonitorRecord


class ReportGenerator:
    """报表生成器 - 输出 Excel"""

    @classmethod
    def generate_daily_report(cls) -> ContentFile:
        """生成日报（最近24小时）"""
        end = datetime.now()
        start = end - timedelta(hours=24)
        return cls._generate_report(start, end, '日报')

    @classmethod
    def generate_weekly_report(cls) -> ContentFile:
        """生成周报（最近7天）"""
        end = datetime.now()
        start = end - timedelta(days=7)
        return cls._generate_report(start, end, '周报')

    @classmethod
    def _generate_report(cls, start, end, title):
        """核心：生成Excel报表"""
        output = BytesIO()

        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            # 查询所有活跃监控项的数据
            items = MonitorItem.objects.filter(is_active=True)

            # === Sheet 1: 概览 ===
            overview_data = []

            for item in items:
                records = MonitorRecord.objects.filter(
                    monitor_item=item,
                    timestamp__range=(start, end)
                )

                if records.exists():
                    values = np.array([r.value for r in records])
                    overview_data.append({
                        '监控项': item.name,
                        '单位': item.unit,
                        '数据量': len(values),
                        '平均值': round(np.mean(values), 2),
                        '最大值': round(np.max(values), 2),
                        '最小值': round(np.min(values), 2),
                        '标准差': round(np.std(values), 2),
                        'P95': round(np.percentile(values, 95), 2),
                        '异常次数': int(np.sum(np.abs(values - np.mean(values)) > 2 * np.std(values))),
                    })

            df_overview = pd.DataFrame(overview_data)
            df_overview.to_excel(writer, sheet_name='概览', index=False)

            # === Sheet 2: 详细数据 ===
            for item in items:
                records = MonitorRecord.objects.filter(
                    monitor_item=item,
                    timestamp__range=(start, end)
                ).order_by('timestamp')

                if records.exists():
                    data = [{
                        '时间': r.timestamp.strftime('%Y-%m-%d %H:%M'),
                        '值': r.value,
                        '单位': item.unit,
                    } for r in records[:500]]  # 最多500条

                    df = pd.DataFrame(data)
                    # sheet名不能超过31字符
                    sheet_name = item.name[:31]
                    df.to_excel(writer, sheet_name=sheet_name, index=False)

            # === Sheet 3: 告警汇总 ===
            alert_data = []
            for item in items:
                if item.critical_threshold:
                    alert_count = MonitorRecord.objects.filter(
                        monitor_item=item,
                        value__gte=item.critical_threshold,
                        timestamp__range=(start, end)
                    ).count()
                    if alert_count > 0:
                        alert_data.append({
                            '监控项': item.name,
                            '严重阈值': item.critical_threshold,
                            '触发次数': alert_count,
                            '触发率': f"{alert_count / max(1, MonitorRecord.objects.filter(monitor_item=item, timestamp__range=(start, end)).count()) * 100:.1f}%"
                        })

            if alert_data:
                df_alert = pd.DataFrame(alert_data)
                df_alert.to_excel(writer, sheet_name='告警汇总', index=False)

        output.seek(0)
        filename = f'{title}_{datetime.now().strftime("%Y%m%d_%H%M")}.xlsx'
        return ContentFile(output.getvalue(), name=filename)