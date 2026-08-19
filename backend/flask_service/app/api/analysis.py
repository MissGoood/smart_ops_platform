from flask import Blueprint, request, jsonify
import numpy as np
import pandas as pd

analysis_bp = Blueprint('analysis', __name__)


@analysis_bp.route('/trend', methods=['POST'])
def analyze_trend():
    """
    趋势分析

    POST /api/v1/analysis/trend
    Body: {
        "data": [85.5, 86.2, 87.1, 88.3, 89.0],
        "metric_name": "cpu"
    }
    """
    try:
        body = request.get_json()
        data = body.get('data', [])
        metric_name = body.get('metric_name', 'unknown')

        if len(data) < 2:
            return jsonify({'error': '至少需要2个数据点'}), 400

        # 转换为numpy数组
        values = np.array(data, dtype=float)

        # 线性回归
        x = np.arange(len(values))
        slope, intercept = np.polyfit(x, values, 1)

        # 趋势判断
        if slope > 0.5:
            trend = '上升'
            action = '⚠️ 建议关注，资源使用持续增长'
        elif slope < -0.5:
            trend = '下降'
            action = '✅ 资源使用在下降'
        else:
            trend = '稳定'
            action = '✅ 资源使用保持稳定'

        # 预测未来3个点
        future_x = np.arange(len(values), len(values) + 3)
        predictions = slope * future_x + intercept

        return jsonify({
            'success': True,
            'metric': metric_name,
            'analysis': {
                'trend': trend,
                'slope': round(float(slope), 4),
                'current_avg': round(float(np.mean(values[-5:])), 2),
                'predictions': [round(float(p), 2) for p in predictions],
                'suggestion': action
            }
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@analysis_bp.route('/anomaly', methods=['POST'])
def detect_anomaly():
    """
    异常检测

    POST /api/v1/analysis/anomaly
    Body: {"data": [85.5, 86.2, 95.8, 87.1, 88.3]}
    """
    try:
        body = request.get_json()
        data = body.get('data', [])

        values = np.array(data, dtype=float)

        # Z-score异常检测
        mean = np.mean(values)
        std = np.std(values)

        if std == 0:
            return jsonify({
                'success': True,
                'anomalies': [],
                'message': '数据无变化'
            })

        z_scores = np.abs((values - mean) / std)

        # 标记Z-score > 2 的点为异常
        anomalies = []
        for i, (val, z) in enumerate(zip(values, z_scores)):
            if z > 2:
                anomalies.append({
                    'index': i,
                    'value': round(float(val), 2),
                    'z_score': round(float(z), 2),
                    'deviation': round(float(val - mean), 2)
                })

        return jsonify({
            'success': True,
            'statistics': {
                'mean': round(float(mean), 2),
                'std': round(float(std), 2),
                'threshold': round(float(mean + 2 * std), 2)
            },
            'anomalies': anomalies,
            'anomaly_count': len(anomalies),
            'anomaly_rate': f"{len(anomalies) / len(values) * 100:.1f}%"
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@analysis_bp.route('/correlation', methods=['POST'])
def correlation_analysis():
    """
    相关性分析

    POST /api/v1/analysis/correlation
    Body: {
        "cpu": [85, 86, 95, 87, 88],
        "memory": [72, 73, 90, 74, 75],
        "disk_io": [100, 102, 150, 103, 101]
    }
    """
    try:
        body = request.get_json()

        # 构建DataFrame
        df = pd.DataFrame(body)

        # 计算相关系数矩阵
        corr_matrix = df.corr()

        # 找出强相关关系
        strong_correlations = []
        for i, col1 in enumerate(corr_matrix.columns):
            for j, col2 in enumerate(corr_matrix.columns):
                if i < j:  # 只看上三角
                    corr_value = corr_matrix.iloc[i, j]
                    if abs(corr_value) > 0.7:  # 强相关
                        strong_correlations.append({
                            'metric1': col1,
                            'metric2': col2,
                            'correlation': round(float(corr_value), 3),
                            'type': '正相关' if corr_value > 0 else '负相关',
                            'strength': '强' if abs(corr_value) > 0.8 else '中等'
                        })

        return jsonify({
            'success': True,
            'correlation_matrix': corr_matrix.to_dict(),
            'strong_correlations': strong_correlations
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500