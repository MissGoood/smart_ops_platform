from django.test import TestCase
from django.utils import timezone
from django.core.exceptions import ValidationError

from .models import MonitorItem, MonitorRecord

class MonitorORMTest(TestCase):
    """
    监控应用 ORM 测试
    使用 Django 推荐的 TestCase，它会自动处理事务回滚
    """

    @classmethod
    def setUpTestData(cls):
        """
        类级别的初始化（只运行一次，比 setUp 更快）
        适合创建静态的、不经常变的基础数据
        """
        # 创建测试用的监控项：CPU
        print("运行setUpTestData")
        cls.item_cpu = MonitorItem.objects.create(
            name="CPU使用率",
            metric_type="cpu",
            unit="%",
            warning_threshold=80.0,
            critical_threshold=90.0,
            is_active=True
        )

    def setUp(self):
        """
        方法级别的初始化（每个测试方法前都会运行）
        适合创建会被修改或删除的数据
        """
        print("运行setUp")
        # 创建一个监控记录，注意：timestamp 必须提供，或者依赖 Model 的 default
        self.record_1 = MonitorRecord.objects.create(
            monitor_item=self.item_cpu,
            value=85.5,
            timestamp=timezone.now(),  # ✅ 关键修复：提供时间戳
            source="test"
        )
        self.record_2 = MonitorRecord.objects.create(
            monitor_item=self.item_cpu,
            value=92.0,
            timestamp=timezone.now(),  # ✅ 关键修复：提供时间戳
            source="test"
        )

    def test_foreign_key_access(self):
        """
        测试正向查询：子表访问主表
        验证 MonitorRecord 是否能正确访问 MonitorItem
        """
        print("运行test_foreign_key_access")
        # 通过记录找监控项
        record = MonitorRecord.objects.get(id=self.record_1.id)
        self.assertEqual(record.monitor_item.name, "CPU使用率")
        self.assertEqual(record.monitor_item.metric_type, "cpu")

    def test_reverse_lookup(self):
        """
        测试反向查询：related_name 是否生效
        验证 MonitorItem 是否能通过 records 反向访问所有记录
        """
        print("运行test_reverse_lookup")
        # 通过监控项找记录
        item = MonitorItem.objects.get(id=self.item_cpu.id)
        records = list(item.records.all())  # 使用 related_name='records'

        self.assertEqual(len(records), 2)
        self.assertIn(self.record_1, records)
        self.assertIn(self.record_2, records)

    def test_is_anomaly_property(self):
        """
        测试 is_anomaly 属性逻辑
        验证临界值判断是否正确
        """
        print("运行test_is_anomaly_property")
        # 正常
        self.assertFalse(self.record_1.is_anomaly)
        # 严重（大于 critical_threshold）
        self.assertTrue(self.record_2.is_anomaly)

    def test_str_method(self):
        """
        测试模型的 __str__ 方法

        """
        print("运行test_str_method")
        record = MonitorRecord.objects.get(id=self.record_1.id)
        self.assertIn("CPU使用率", str(record))
        self.assertIn(str(self.record_1.value), str(record))