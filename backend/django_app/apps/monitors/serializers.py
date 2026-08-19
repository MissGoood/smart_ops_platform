from rest_framework import serializers
from .models import MonitorItem, MonitorRecord
import re


class MonitorItemSerializer(serializers.ModelSerializer):
    """监控项序列化器"""

    # 只读字段（自动计算，不需要用户输入）
    status = serializers.CharField(
        source='get_status_display',
        read_only=True
    )
    metric_type_display = serializers.CharField(
        source='get_metric_type_display',
        read_only=True
    )
    record_count = serializers.SerializerMethodField(
        read_only=True,
        help_text='该监控项的数据记录总数'
    )
    latest_value = serializers.SerializerMethodField(
        read_only=True,
        help_text='最新数据值'
    )

    class Meta:
        model = MonitorItem
        fields = [
            'id', 'name', 'metric_type', 'metric_type_display',
            'description', 'unit',
            'warning_threshold', 'critical_threshold',
            'is_active', 'status',
            'record_count', 'latest_value',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_record_count(self, obj):
        """获取记录数量"""
        return obj.records.count()

    def get_latest_value(self, obj):
        """获取最新数据值"""
        latest = obj.records.first()
        if latest:
            return {
                'value': latest.value,
                'timestamp': latest.timestamp,
                'unit': obj.unit
            }
        return None

    def validate_name(self, value):
        """自定义名称验证"""
        if len(value) < 2:
            raise serializers.ValidationError("名称至少需要2个字符")
        if not re.match(r'^[\u4e00-\u9fa5a-zA-Z0-9\s\-_]+$', value):
            raise serializers.ValidationError("名称只能包含中英文、数字、空格和-_")
        return value

    def validate(self, data):
        """跨字段验证"""
        # 确保严重阈值大于警告阈值
        warning = data.get('warning_threshold')
        critical = data.get('critical_threshold')

        if warning and critical and critical <= warning:
            raise serializers.ValidationError({
                'critical_threshold': '严重阈值必须大于警告阈值'
            })
        return data


class MonitorRecordSerializer(serializers.ModelSerializer):
    """监控记录序列化器"""

    # 嵌套显示监控项信息
    monitor_item_name = serializers.CharField(
        source='monitor_item.name',
        read_only=True
    )
    monitor_item_type = serializers.CharField(
        source='monitor_item.metric_type',
        read_only=True
    )
    is_anomaly = serializers.BooleanField(read_only=True)

    class Meta:
        model = MonitorRecord
        fields = [
            'id', 'monitor_item', 'monitor_item_name',
            'monitor_item_type', 'value', 'timestamp',
            'metadata', 'source', 'is_anomaly'
        ]
        read_only_fields = ['id', 'is_anomaly']

    def validate_value(self, value):
        """验证数据值"""
        if value < 0:
            raise serializers.ValidationError("指标值不能为负数")
        if value > 999999:
            raise serializers.ValidationError("指标值超出合理范围")
        return value


class MonitorRecordBulkSerializer(serializers.Serializer):
    """批量创建监控记录"""
    monitor_item_id = serializers.IntegerField()
    records = serializers.ListField(
        child=serializers.DictField(),
        min_length=1,
        max_length=1000  # 限制批量数量
    )

    def validate_monitor_item_id(self, value):
        """验证监控项是否存在"""
        if not MonitorItem.objects.filter(id=value).exists():
            raise serializers.ValidationError("监控项不存在")
        return value


class MonitorStatsSerializer(serializers.Serializer):
    """监控统计序列化器"""
    start_time = serializers.DateTimeField()
    end_time = serializers.DateTimeField()
    metric_type = serializers.CharField(required=False)

    def validate(self, data):
        """验证时间范围"""
        if data['start_time'] >= data['end_time']:
            raise serializers.ValidationError("开始时间必须早于结束时间")
        return data