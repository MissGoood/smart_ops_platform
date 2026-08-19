"""
NumPy 数据分析引擎
提供：趋势预测、异常检测、统计分析
"""
import numpy as np
from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta


class NumpyAnalyzer:
    """NumPy 数据分析器"""

    @staticmethod
    def basic_stats(data: List[float]) -> Dict:
        """
        基础统计分析
        输入：[85.5, 86.2, 91.3, 87.1, 88.0]
        输出：均值、标准差、百分位数等
        """
        if not data:
            return {'error': '数据为空'}

        arr = np.array(data, dtype=float)

        # 去除 NaN
        arr = arr[~np.isnan(arr)]

        if len(arr) == 0:
            return {'error': '有效数据为空'}

        return {
            'count': len(arr),
            'mean': round(float(np.mean(arr)), 2),
            'median': round(float(np.median(arr)), 2),
            'std': round(float(np.std(arr)), 2),
            'min': round(float(np.min(arr)), 2),
            'max': round(float(np.max(arr)), 2),
            'p25': round(float(np.percentile(arr, 25)), 2),
            'p75': round(float(np.percentile(arr, 75)), 2),
            'p95': round(float(np.percentile(arr, 95)), 2),
            'p99': round(float(np.percentile(arr, 99)), 2),
        }

    @staticmethod
    def detect_anomalies_zscore(data: List[float], threshold: float = 2.0) -> Dict:
        """
        Z-Score 异常检测
        Z-Score = (值 - 均值) / 标准差

        如果 |Z-Score| > threshold，就是异常值

        例如数据：85, 86, 91, 87, 150
        150 的 Z-Score 会很大，被标记为异常
        """
        if not data or len(data) < 3:
            return {'error': '至少需要3个数据点'}

        arr = np.array(data, dtype=float)
        arr = arr[~np.isnan(arr)]

        # 计算 Z-Score
        mean = np.mean(arr)
        std = np.std(arr)

        if std == 0:
            return {'anomalies': [], 'message': '数据无变化'}

        z_scores = np.abs((arr - mean) / std)

        # 找出异常值的位置
        anomaly_indices = np.where(z_scores > threshold)[0]

        # 构建异常值报告
        anomalies = []
        for idx in anomaly_indices:
            anomalies.append({
                'index': int(idx),
                'value': round(float(arr[idx]), 2),
                'z_score': round(float(z_scores[idx]), 2),
                'deviation': round(float(arr[idx] - mean), 2),
                'deviation_percent': round(float((arr[idx] - mean) / mean * 100), 1)
            })

        return {
            'method': 'z-score',
            'threshold': threshold,
            'statistics': {
                'mean': round(float(mean), 2),
                'std': round(float(std), 2)
            },
            'anomaly_count': len(anomalies),
            'anomaly_rate': f"{len(anomalies) / len(arr) * 100:.1f}%",
            'anomalies': anomalies
        }

    @staticmethod
    def detect_anomalies_iqr(data: List[float]) -> Dict:
        """
        IQR 异常检测（箱线图法）
        IQR = Q3 - Q1
        异常值：< Q1 - 1.5*IQR 或 > Q3 + 1.5*IQR
        """
        if not data or len(data) < 4:
            return {'error': '至少需要4个数据点'}

        arr = np.array(data, dtype=float)
        arr = arr[~np.isnan(arr)]

        Q1 = np.percentile(arr, 25)
        Q3 = np.percentile(arr, 75)
        IQR = Q3 - Q1

        lower = Q1 - 1.5 * IQR
        upper = Q3 + 1.5 * IQR

        # 找出异常值
        anomaly_mask = (arr < lower) | (arr > upper)
        anomaly_indices = np.where(anomaly_mask)[0]

        anomalies = []
        for idx in anomaly_indices:
            anomalies.append({
                'index': int(idx),
                'value': round(float(arr[idx]), 2),
                'boundary': 'upper' if arr[idx] > upper else 'lower'
            })

        return {
            'method': 'IQR',
            'Q1': round(float(Q1), 2),
            'Q3': round(float(Q3), 2),
            'IQR': round(float(IQR), 2),
            'lower_bound': round(float(lower), 2),
            'upper_bound': round(float(upper), 2),
            'anomaly_count': len(anomalies),
            'anomalies': anomalies
        }

    @staticmethod
    def predict_trend(data: List[float], forecast_steps: int = 5) -> Dict:
        """
        趋势预测（线性回归）
        y = slope * x + intercept

        forecast_steps: 预测未来几个点
        """
        if not data or len(data) < 2:
            return {'error': '至少需要2个数据点'}

        arr = np.array(data, dtype=float)
        arr = arr[~np.isnan(arr)]

        # 创建 x 轴（0, 1, 2, 3, ...）
        x = np.arange(len(arr))

        # 线性回归：y = ax + b
        # np.polyfit 返回 [斜率, 截距]
        slope, intercept = np.polyfit(x, arr, 1)

        # 判断趋势
        if slope > 0.1:
            trend = '上升'
            suggestion = '资源使用持续增长，建议关注'
        elif slope < -0.1:
            trend = '下降'
            suggestion = '资源使用在下降'
        else:
            trend = '稳定'
            suggestion = '资源使用保持稳定'

        # 预测未来值
        future_x = np.arange(len(arr), len(arr) + forecast_steps)
        predictions = slope * future_x + intercept

        # 计算拟合优度 R²
        predicted = slope * x + intercept
        ss_res = np.sum((arr - predicted) ** 2)
        ss_tot = np.sum((arr - np.mean(arr)) ** 2)
        r_squared = 1 - (ss_res / ss_tot) if ss_tot != 0 else 0

        return {
            'method': '线性回归',
            'slope': round(float(slope), 4),
            'intercept': round(float(intercept), 2),
            'trend': trend,
            'r_squared': round(float(r_squared), 4),
            'current_value': round(float(arr[-1]), 2),
            'predictions': [round(float(p), 2) for p in predictions],
            'suggestion': suggestion
        }

    @staticmethod
    def moving_average(data: List[float], window: int = 5) -> Dict:
        """
        移动平均平滑
        消除数据抖动，看清趋势
        """
        if not data or len(data) < window:
            return {'error': f'至少需要{window}个数据点'}

        arr = np.array(data, dtype=float)
        arr = arr[~np.isnan(arr)]

        # 计算移动平均
        # np.convolve 是卷积运算，可以实现滑动窗口
        weights = np.ones(window) / window
        ma = np.convolve(arr, weights, mode='valid')

        return {
            'window': window,
            'original_length': len(arr),
            'smoothed_length': len(ma),
            'smoothed_data': [round(float(v), 2) for v in ma],
            'original_data': [round(float(v), 2) for v in arr]
        }

    @staticmethod
    def correlation_analysis(metric1: List[float], metric2: List[float]) -> Dict:
        """
        相关性分析
        判断两个指标是否有关联

        相关系数范围：-1 到 1
        1 = 完全正相关（一起涨）
        -1 = 完全负相关（一个涨一个跌）
        0 = 无关
        """
        if not metric1 or not metric2:
            return {'error': '数据为空'}

        if len(metric1) != len(metric2):
            return {'error': '两个指标长度不一致'}

        arr1 = np.array(metric1, dtype=float)
        arr2 = np.array(metric2, dtype=float)

        # 去除 NaN
        valid = ~(np.isnan(arr1) | np.isnan(arr2))
        arr1 = arr1[valid]
        arr2 = arr2[valid]

        if len(arr1) < 3:
            return {'error': '有效数据不足'}

        # 计算相关系数
        corr = np.corrcoef(arr1, arr2)[0, 1]

        # 判断相关强度
        abs_corr = abs(corr)
        if abs_corr > 0.8:
            strength = '强'
        elif abs_corr > 0.5:
            strength = '中等'
        elif abs_corr > 0.3:
            strength = '弱'
        else:
            strength = '极弱或无'

        direction = '正相关' if corr > 0 else '负相关'

        return {
            'correlation': round(float(corr), 4),
            'strength': strength,
            'direction': direction,
            'interpretation': f'{strength}{direction}（{corr:.2f}）',
            'sample_size': len(arr1)
        }

    @staticmethod
    def resource_prediction(historical_data: List[float],
                            hours_ahead: int = 24) -> Dict:
        """
        资源使用预测
        预测未来 N 小时的使用情况
        """
        if not historical_data or len(historical_data) < 10:
            return {'error': '至少需要10个历史数据点'}

        arr = np.array(historical_data, dtype=float)
        arr = arr[~np.isnan(arr)]

        current = arr[-1]
        mean = np.mean(arr)
        std = np.std(arr)

        # 计算增长速度
        x = np.arange(len(arr))
        slope, _ = np.polyfit(x, arr, 1)

        # 预测
        predictions = []
        for i in range(1, hours_ahead + 1):
            pred = current + slope * i
            predictions.append(round(float(pred), 2))

        # 判断是否会在预测期内超过阈值
        threshold_90 = np.percentile(arr, 90)
        threshold_95 = np.percentile(arr, 95)

        warnings = []
        for i, pred in enumerate(predictions):
            if pred > threshold_95:
                warnings.append({
                    'hour': i + 1,
                    'value': pred,
                    'level': 'critical',
                    'message': f'预计{i + 1}小时后达到 {pred}，超过P95阈值 {threshold_95:.1f}'
                })
                break
            elif pred > threshold_90:
                warnings.append({
                    'hour': i + 1,
                    'value': pred,
                    'level': 'warning',
                    'message': f'预计{i + 1}小时后达到 {pred}，超过P90阈值 {threshold_90:.1f}'
                })
                break
        summary = (
            f"按当前增长速度，将在 {warnings[0]['hour']} 小时后触发告警"
            if warnings else
            "按当前增长速度，预测期内不会触发告警"
        )
        return {
            'current_value': round(float(current), 2),
            'growth_rate': round(float(slope), 4),
            'predictions': predictions,
            'thresholds': {
                'p90': round(float(threshold_90), 2),
                'p95': round(float(threshold_95), 2)
            },
            'warnings': warnings,
            'summary': summary,
        }