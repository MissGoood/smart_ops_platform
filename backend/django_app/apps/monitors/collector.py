"""
真实系统数据采集器
使用 psutil 读取本机 CPU、内存、磁盘、网络
"""
import psutil
from datetime import datetime
from typing import Dict, List


class SystemCollector:
    """系统指标采集器"""

    @staticmethod
    def collect_cpu() -> Dict:
        """采集 CPU 数据"""
        return {
            'usage_percent': psutil.cpu_percent(interval=1),
            'count': psutil.cpu_count(),
            'count_logical': psutil.cpu_count(logical=True),
        }

    @staticmethod
    def collect_memory() -> Dict:
        """采集内存数据"""
        mem = psutil.virtual_memory()
        return {
            'total_gb': round(mem.total / (1024 ** 3), 1),
            'available_gb': round(mem.available / (1024 ** 3), 1),
            'usage_percent': mem.percent,
            'used_gb': round(mem.used / (1024 ** 3), 1),
        }

    @staticmethod
    def collect_disk() -> Dict:
        """采集磁盘数据"""
        disk = psutil.disk_usage('/')
        return {
            'total_gb': round(disk.total / (1024 ** 3), 1),
            'used_gb': round(disk.used / (1024 ** 3), 1),
            'free_gb': round(disk.free / (1024 ** 3), 1),
            'usage_percent': disk.percent,
        }

    @staticmethod
    def collect_network() -> Dict:
        """采集网络数据"""
        net = psutil.net_io_counters()
        return {
            'bytes_sent_mb': round(net.bytes_sent / (1024 ** 2), 1),
            'bytes_recv_mb': round(net.bytes_recv / (1024 ** 2), 1),
            'packets_sent': net.packets_sent,
            'packets_recv': net.packets_recv,
        }

    @classmethod
    def collect_all(cls) -> Dict:
        """采集所有指标"""
        return {
            'timestamp': datetime.now().isoformat(),
            'cpu': cls.collect_cpu(),
            'memory': cls.collect_memory(),
            'disk': cls.collect_disk(),
            'network': cls.collect_network(),
        }


def collect_and_save():
    """采集数据并保存到数据库"""
    from apps.monitors.models import MonitorItem, MonitorRecord

    data = SystemCollector.collect_all()

    # 映射：数据 key -> 监控项 metric_type
    mappings = {
        'cpu': data['cpu']['usage_percent'],
        'memory': data['memory']['usage_percent'],
        'disk': data['disk']['usage_percent'],
    }

    records = []
    for metric_type, value in mappings.items():
        try:
            item = MonitorItem.objects.get(
                metric_type=metric_type,
                is_active=True
            )
            records.append(MonitorRecord(
                monitor_item=item,
                value=value,
                timestamp=data['timestamp'],
                metadata={'source': 'psutil', 'collector': 'SystemCollector'},
                source='agent'
            ))
        except MonitorItem.DoesNotExist:
            pass  # 监控项不存在就跳过

    if records:
        MonitorRecord.objects.bulk_create(records)
        print(f"✅ 采集完成: {len(records)} 条记录")
        for r in records:
            print(f"   {r.monitor_item.name}: {r.value}{r.monitor_item.unit}")

    return data