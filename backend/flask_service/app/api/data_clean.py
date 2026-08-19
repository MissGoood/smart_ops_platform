from flask import Blueprint, request, jsonify
from app.services.data_cleaner import DataCleaningService, DataAggregationService
import traceback

data_clean_bp = Blueprint('data_clean', __name__)

# 初始化服务
cleaning_service = DataCleaningService()
aggregation_service = DataAggregationService()


@data_clean_bp.route('/monitoring', methods=['POST'])
def clean_monitoring_data():
    """
    清洗监控数据

    POST /api/v1/clean/monitoring
    Body: {
        "data": [
            {"timestamp": "2024-01-15 10:00:00", "cpu": 85.5, "memory": 72.3},
            {"timestamp": "2024-01-15 10:01:00", "cpu": null, "memory": 73.1}
        ]
    }
    """
    try:
        body = request.get_json()

        if not body or 'data' not in body:
            return jsonify({
                'error': '请求格式错误，需要包含 data 字段'
            }), 400

        raw_data = body['data']

        if not isinstance(raw_data, list):
            return jsonify({
                'error': 'data 字段必须是数组'
            }), 400

        if len(raw_data) == 0:
            return jsonify({
                'error': '数据不能为空'
            }), 400

        # 执行清洗
        result = cleaning_service.clean_monitoring_data(raw_data)

        return jsonify({
            'success': True,
            'message': f'清洗完成，保留 {result["quality_report"]["final_count"]} 条有效记录',
            'quality_report': result['quality_report'],
            'cleaned_data': result['data'],
            'sample': result['data'][:5]  # 返回前5条样例
        }), 200

    except Exception as e:
        return jsonify({
            'error': f'清洗失败: {str(e)}',
            'traceback': traceback.format_exc()
        }), 500


@data_clean_bp.route('/aggregate', methods=['POST'])
def aggregate_data():
    """
    数据聚合

    POST /api/v1/clean/aggregate
    Body: {
        "data": [...],
        "frequency": "5min"
    }
    """
    try:
        body = request.get_json()

        data = body.get('data', [])
        freq = body.get('frequency', '5min')

        # 验证频率格式
        valid_freqs = ['1min', '5min', '15min', '30min', '1H', '6H', '1D']
        if freq not in valid_freqs:
            return jsonify({
                'error': f'无效的聚合频率，支持: {valid_freqs}'
            }), 400

        result = aggregation_service.aggregate_by_time(data, freq)

        return jsonify({
            'success': True,
            'result': result
        }), 200

    except Exception as e:
        return jsonify({
            'error': f'聚合失败: {str(e)}'
        }), 500


@data_clean_bp.route('/summary', methods=['POST'])
def get_summary():
    """
    获取数据摘要统计

    POST /api/v1/clean/summary
    Body: {"data": [...]}
    """
    try:
        body = request.get_json()
        data = body.get('data', [])

        if not data:
            return jsonify({'error': '数据不能为空'}), 400

        summary = aggregation_service.calculate_summary(data)

        return jsonify({
            'success': True,
            'summary': summary
        }), 200

    except Exception as e:
        return jsonify({
            'error': f'统计失败: {str(e)}'
        }), 500


@data_clean_bp.route('/validate', methods=['POST'])
def validate_data():
    """
    数据验证（不修改数据，只返回验证报告）

    POST /api/v1/clean/validate
    Body: {"data": [...]}
    """
    try:
        body = request.get_json()
        data = body.get('data', [])

        if not data:
            return jsonify({'error': '数据不能为空'}), 400

        import pandas as pd
        df = pd.DataFrame(data)

        # 验证报告
        validation = {
            'total_rows': len(df),
            'total_columns': len(df.columns),
            'columns': df.columns.tolist(),
            'dtypes': {col: str(dtype) for col, dtype in df.dtypes.items()},
            'missing_summary': df.isnull().sum().to_dict(),
            'missing_rate': round(df.isnull().sum().sum() / (len(df) * len(df.columns)) * 100, 2),
            'duplicate_rows': int(df.duplicated().sum()),
            'numeric_columns': df.select_dtypes(include=['number']).columns.tolist(),
            'basic_stats': {}
        }

        # 数值列的基本统计
        for col in df.select_dtypes(include=['number']).columns:
            validation['basic_stats'][col] = {
                'mean': round(df[col].mean(), 2) if not df[col].isna().all() else None,
                'min': round(df[col].min(), 2) if not df[col].isna().all() else None,
                'max': round(df[col].max(), 2) if not df[col].isna().all() else None,
            }

        return jsonify({
            'success': True,
            'validation': validation
        }), 200

    except Exception as e:
        return jsonify({
            'error': f'验证失败: {str(e)}'
        }), 500