from flask import Blueprint, request, jsonify
from app.services.numpy_analyzer import NumpyAnalyzer

numpy_bp = Blueprint('numpy_analysis', __name__)


@numpy_bp.route('/stats', methods=['POST'])
def basic_stats():
    """基础统计"""
    data = request.get_json().get('data', [])
    result = NumpyAnalyzer.basic_stats(data)
    return jsonify({'success': True, 'result': result})


@numpy_bp.route('/anomaly/zscore', methods=['POST'])
def anomaly_zscore():
    """Z-Score 异常检测"""
    body = request.get_json()
    data = body.get('data', [])
    threshold = body.get('threshold', 2.0)
    result = NumpyAnalyzer.detect_anomalies_zscore(data, threshold)
    return jsonify({'success': True, 'result': result})


@numpy_bp.route('/anomaly/iqr', methods=['POST'])
def anomaly_iqr():
    """IQR 异常检测"""
    data = request.get_json().get('data', [])
    result = NumpyAnalyzer.detect_anomalies_iqr(data)
    return jsonify({'success': True, 'result': result})


@numpy_bp.route('/trend', methods=['POST'])
def trend_predict():
    """趋势预测"""
    body = request.get_json()
    data = body.get('data', [])
    steps = body.get('steps', 5)
    result = NumpyAnalyzer.predict_trend(data, steps)
    return jsonify({'success': True, 'result': result})


@numpy_bp.route('/moving_average', methods=['POST'])
def moving_avg():
    """移动平均"""
    body = request.get_json()
    data = body.get('data', [])
    window = body.get('window', 5)
    result = NumpyAnalyzer.moving_average(data, window)
    return jsonify({'success': True, 'result': result})


@numpy_bp.route('/correlation', methods=['POST'])
def correlation():
    """相关性分析"""
    body = request.get_json()
    metric1 = body.get('metric1', [])
    metric2 = body.get('metric2', [])
    result = NumpyAnalyzer.correlation_analysis(metric1, metric2)
    return jsonify({'success': True, 'result': result})


@numpy_bp.route('/predict_resource', methods=['POST'])
def predict_resource():
    """资源预测"""
    body = request.get_json()
    data = body.get('data', [])
    hours = body.get('hours', 24)
    result = NumpyAnalyzer.resource_prediction(data, hours)
    return jsonify({'success': True, 'result': result})