from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from django.db.models import Avg, Max, Min, Count
from datetime import timedelta
from .models import MonitorItem, MonitorRecord
from .serializers import (
    MonitorItemSerializer,
    MonitorRecordSerializer,
    MonitorRecordBulkSerializer,
    MonitorStatsSerializer
)
import requests
from django.conf import settings

class MonitorItemViewSet(viewsets.ModelViewSet):
    """
    监控项管理视图集

    提供完整的CRUD操作：
    - list: GET /api/monitors/items/ - 获取所有监控项
    - create: POST /api/monitors/items/ - 创建新监控项
    - retrieve: GET /api/monitors/items/{id}/ - 获取单个监控项
    - update: PUT /api/monitors/items/{id}/ - 更新监控项
    - partial_update: PATCH /api/monitors/items/{id}/ - 部分更新
    - destroy: DELETE /api/monitors/items/{id}/ - 删除监控项
    """
    queryset = MonitorItem.objects.all()
    serializer_class = MonitorItemSerializer

    def get_queryset(self):
        """支持过滤和搜索"""
        queryset = super().get_queryset()

        # 按状态过滤
        is_active = self.request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')

        # 按指标类型过滤
        metric_type = self.request.query_params.get('metric_type')
        if metric_type:
            queryset = queryset.filter(metric_type=metric_type)

        # 搜索功能
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(name__icontains=search)

        return queryset

    @action(detail=True, methods=['get'])
    def records(self, request, pk=None):
        """
        获取监控项的所有记录

        GET /api/monitors/items/{id}/records/
        GET /api/monitors/items/{id}/records/?hours=24&limit=100
        """
        monitor_item = self.get_object()

        # 获取查询参数
        hours = int(request.query_params.get('hours', 24))
        limit = int(request.query_params.get('limit', 100))

        # 查询最近N小时的记录
        since = timezone.now() - timedelta(hours=hours)
        records = MonitorRecord.objects.filter(
            monitor_item=monitor_item,
            timestamp__gte=since
        ).order_by('-timestamp')[:limit]

        serializer = MonitorRecordSerializer(records, many=True)
        return Response({
            'monitor_item': monitor_item.name,
            'total_count': records.count(),
            'time_range': f'最近{hours}小时',
            'records': serializer.data
        })

    @action(detail=True, methods=['get'])
    def stats(self, request, pk=None):
        """
        获取监控项统计信息

        GET /api/monitors/items/{id}/stats/
        """
        monitor_item = self.get_object()

        # 计算最近1小时的统计
        since = timezone.now() - timedelta(hours=1)
        records = MonitorRecord.objects.filter(
            monitor_item=monitor_item,
            timestamp__gte=since
        )

        if not records.exists():
            return Response({'error': '暂无数据'}, status=404)

        stats = records.aggregate(
            avg=Avg('value'),
            max=Max('value'),
            min=Min('value'),
            count=Count('id')
        )

        # 计算异常值数量
        anomaly_count = sum(1 for r in records if r.is_anomaly)

        return Response({
            'monitor_item': monitor_item.name,
            'unit': monitor_item.unit,
            'statistics': stats,
            'anomaly_count': anomaly_count,
            'anomaly_rate': f"{(anomaly_count / stats['count']) * 100:.1f}%",
            'time_range': '最近1小时'
        })

    @action(detail=True, methods=['post'])
    def add_record(self, request, pk=None):
        """
        为监控项添加数据记录

        POST /api/monitors/items/{id}/add_record/
        Body: {"value": 85.5, "metadata": {"server": "web-01"}}
        """
        monitor_item = self.get_object()

        # 创建记录
        data = {
            'monitor_item': monitor_item.id,
            'value': request.data.get('value'),
            'timestamp': request.data.get('timestamp', timezone.now()),
            'metadata': request.data.get('metadata', {}),
            'source': request.data.get('source', 'api')
        }

        serializer = MonitorRecordSerializer(data=data)
        if serializer.is_valid():
            serializer.save()

            # 返回是否触发告警
            return Response({
                'message': '数据记录成功',
                'record': serializer.data,
                'is_anomaly': serializer.instance.is_anomaly
            }, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


    @action(detail=False, methods=['post'])
    def clean_and_import(self, request):
        """
        通过Flask清洗数据后批量导入

        POST /api/monitors/records/clean_and_import/
        Body: {
            "monitor_item_id": 1,
            "raw_data": [...]
        }
        """
        monitor_item_id = request.data.get('monitor_item_id')
        raw_data = request.data.get('raw_data', [])

        if not monitor_item_id or not raw_data:
            return Response(
                {'error': '缺少 monitor_item_id 或 raw_data'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            # 调用Flask清洗服务
            flask_response = requests.post(
                'http://127.0.0.1:5000/api/v1/clean/monitoring',
                json={'data': raw_data},
                timeout=30
            )

            if flask_response.status_code != 200:
                return Response(
                    {'error': 'Flask清洗服务异常'},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )

            cleaning_result = flask_response.json()
            cleaned_data = cleaning_result['cleaned_data']

            # 批量创建记录
            records_to_create = []
            for item in cleaned_data:
                # 找到数值字段（排除timestamp）
                for key, value in item.items():
                    if key != 'timestamp' and isinstance(value, (int, float)):
                        records_to_create.append(
                            MonitorRecord(
                                monitor_item_id=monitor_item_id,
                                value=value,
                                timestamp=item.get('timestamp', timezone.now()),
                                metadata={'cleaned_by': 'flask_service'},
                                source='flask_api'
                            )
                        )
                        break  # 每条记录只取第一个数值字段

            created = MonitorRecord.objects.bulk_create(records_to_create)

            return Response({
                'message': f'清洗并导入成功',
                'quality_report': cleaning_result['quality_report'],
                'imported_count': len(created)
            }, status=status.HTTP_201_CREATED)

        except requests.exceptions.ConnectionError:
            return Response(
                {'error': '无法连接到Flask清洗服务，请确保Flask已启动'},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class MonitorRecordViewSet(viewsets.ModelViewSet):
    """
    监控记录视图集

    提供数据记录的查询和管理
    """
    queryset = MonitorRecord.objects.all()
    serializer_class = MonitorRecordSerializer

    def get_queryset(self):
        """支持多种过滤条件"""
        queryset = super().get_queryset()

        # 优化查询（减少SQL查询次数）
        queryset = queryset.select_related('monitor_item')

        # 按监控项过滤
        monitor_item_id = self.request.query_params.get('monitor_item')
        if monitor_item_id:
            queryset = queryset.filter(monitor_item_id=monitor_item_id)

        # 按时间范围过滤
        hours = self.request.query_params.get('hours')
        if hours:
            since = timezone.now() - timedelta(hours=int(hours))
            queryset = queryset.filter(timestamp__gte=since)

        # 只显示异常值
        show_anomaly = self.request.query_params.get('anomaly_only')
        if show_anomaly and show_anomaly.lower() == 'true':
            # 获取所有有阈值设置的监控项
            queryset = queryset.filter(
                monitor_item__critical_threshold__isnull=False
            ).filter(
                value__gte=models.F('monitor_item__critical_threshold')
            )

        return queryset

    @action(detail=False, methods=['post'])
    def bulk_create(self, request):
        """
        批量创建监控记录

        POST /api/monitors/records/bulk_create/
        Body: {
            "monitor_item_id": 1,
            "records": [
                {"value": 85.5, "timestamp": "2024-01-15T10:00:00Z"},
                {"value": 86.2, "timestamp": "2024-01-15T10:01:00Z"}
            ]
        }
        """
        serializer = MonitorRecordBulkSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        monitor_item = MonitorItem.objects.get(
            id=serializer.validated_data['monitor_item_id']
        )

        # 批量创建
        records_to_create = []
        for record_data in serializer.validated_data['records']:
            records_to_create.append(
                MonitorRecord(
                    monitor_item=monitor_item,
                    value=record_data['value'],
                    timestamp=record_data.get('timestamp', timezone.now()),
                    metadata=record_data.get('metadata', {}),
                    source='api'
                )
            )

        # 使用bulk_create提高性能
        created_records = MonitorRecord.objects.bulk_create(records_to_create)

        return Response({
            'message': f'成功创建{len(created_records)}条记录',
            'count': len(created_records)
        }, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """
        获取统计数据

        GET /api/monitors/records/statistics/?hours=24&metric_type=cpu
        """
        hours = int(request.query_params.get('hours', 24))
        metric_type = request.query_params.get('metric_type')

        since = timezone.now() - timedelta(hours=hours)
        queryset = MonitorRecord.objects.filter(timestamp__gte=since)

        if metric_type:
            queryset = queryset.filter(monitor_item__metric_type=metric_type)

        stats = queryset.aggregate(
            avg=Avg('value'),
            max=Max('value'),
            min=Min('value'),
            total=Count('id')
        )

        return Response({
            'time_range': f'最近{hours}小时',
            'metric_type': metric_type or '全部',
            'statistics': stats
        })