import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, List, Optional, Any
import logging

logger = logging.getLogger(__name__)


class DataCleaningService:
    """
    Pandas数据清洗服务

    功能：
    1. 数据类型转换和标准化
    2. 缺失值处理（删除/填充/插值）
    3. 重复数据检测和删除
    4. 异常值检测和处理
    5. 数据质量报告生成
    """

    def __init__(self):
        self.quality_report = {}

    def clean_monitoring_data(self, raw_data: List[Dict]) -> Dict[str, Any]:
        """
        清洗监控数据的主入口

        Args:
            raw_data: 原始监控数据列表
            [
                {"timestamp": "2024-01-15 10:00:00", "cpu": 85.5, "memory": 72.3},
                {"timestamp": "2024-01-15 10:01:00", "cpu": None, "memory": 73.1},
                ...
            ]

        Returns:
            清洗后的数据和清洗报告
        """
        logger.info(f"开始清洗数据，原始记录数: {len(raw_data)}")

        # Step 1: 转为DataFrame
        df = pd.DataFrame(raw_data)
        original_count = len(df)

        # Step 2: 时间戳标准化
        df = self._standardize_timestamps(df)

        # Step 3: 数值列类型转换
        df = self._convert_numeric_columns(df)

        # Step 4: 删除完全重复的行
        df = self._remove_duplicates(df)
        duplicate_count = original_count - len(df)

        # Step 5: 处理缺失值
        df, missing_info = self._handle_missing_values(df)

        # Step 6: 异常值检测
        df, outlier_info = self._detect_outliers(df)

        # Step 7: 数据排序
        if 'timestamp' in df.columns:
            df = df.sort_values('timestamp')

        # 生成质量报告
        self.quality_report = {
            'original_count': original_count,
            'final_count': len(df),
            'duplicates_removed': duplicate_count,
            'missing_values': missing_info,
            'outliers': outlier_info,
            'completeness': round(len(df) / original_count * 100, 2),
            'cleaning_time': datetime.now().isoformat()
        }

        logger.info(f"清洗完成，有效记录数: {len(df)}, 完整度: {self.quality_report['completeness']}%")

        return {
            'data': df.to_dict('records'),
            'quality_report': self.quality_report
        }

    def _standardize_timestamps(self, df: pd.DataFrame) -> pd.DataFrame:
        """标准化时间戳列"""
        # 查找时间相关列
        time_columns = [col for col in df.columns
                        if any(keyword in col.lower()
                               for keyword in ['time', 'timestamp', 'date'])]

        for col in time_columns:
            try:
                df[col] = pd.to_datetime(df[col], errors='coerce')

                # 统计无效时间戳
                invalid_count = df[col].isna().sum()
                if invalid_count > 0:
                    logger.warning(f"列 {col} 中发现 {invalid_count} 个无效时间戳")

                    # 前向填充无效时间戳
                    df[col] = df[col].fillna(method='ffill')

            except Exception as e:
                logger.error(f"时间戳转换失败 {col}: {e}")

        return df

    def _convert_numeric_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """将数值列转换为正确的类型"""
        numeric_keywords = ['cpu', 'memory', 'disk', 'value', 'usage',
                            'rate', 'count', 'size', 'speed', 'percent']

        for col in df.columns:
            # 跳过时间列
            if any(t in col.lower() for t in ['time', 'timestamp', 'date']):
                continue

            # 检查是否为数值相关列
            if any(keyword in col.lower() for keyword in numeric_keywords):
                try:
                    # 转换为数值，无效值变为NaN
                    df[col] = pd.to_numeric(df[col], errors='coerce')

                    # 去除负数（监控数据通常不为负）
                    if col.lower() not in ['temperature']:  # 温度可能为负
                        negative_count = (df[col] < 0).sum()
                        if negative_count > 0:
                            df.loc[df[col] < 0, col] = np.nan
                            logger.info(f"列 {col} 中移除了 {negative_count} 个负数值")

                except Exception as e:
                    logger.error(f"数值转换失败 {col}: {e}")

        return df

    def _remove_duplicates(self, df: pd.DataFrame) -> pd.DataFrame:
        """删除重复行"""
        # 选择非时间列进行比较
        compare_columns = [col for col in df.columns
                           if not any(t in col.lower()
                                      for t in ['time', 'timestamp', 'date'])]

        if compare_columns:
            before = len(df)
            df = df.drop_duplicates(subset=compare_columns, keep='first')
            after = len(df)

            if before != after:
                logger.info(f"删除了 {before - after} 条重复记录")

        return df

    def _handle_missing_values(self, df: pd.DataFrame) -> tuple:
        """
        处理缺失值
        策略：
        1. 如果缺失率 > 50%，删除该列
        2. 如果是时间序列，使用线性插值
        3. 否则使用中位数填充
        """
        missing_info = {}

        for col in df.columns:
            missing_count = df[col].isna().sum()

            if missing_count > 0:
                missing_rate = missing_count / len(df) * 100
                missing_info[col] = {
                    'count': int(missing_count),
                    'rate': round(missing_rate, 2)
                }

                # 策略1: 缺失率 > 50%，删除列
                if missing_rate > 50:
                    df = df.drop(columns=[col])
                    logger.warning(f"列 {col} 缺失率 {missing_rate}%，已删除")

                # 策略2: 时间序列数据，使用插值
                elif any(t in col.lower() for t in ['cpu', 'memory', 'value']):
                    df[col] = df[col].interpolate(method='linear')
                    logger.info(f"列 {col} 使用线性插值填充 {missing_count} 个缺失值")

                # 策略3: 使用中位数填充
                else:
                    median_val = df[col].median()
                    df[col] = df[col].fillna(median_val)
                    logger.info(f"列 {col} 使用中位数 {median_val} 填充 {missing_count} 个缺失值")

        return df, missing_info

    def _detect_outliers(self, df: pd.DataFrame) -> tuple:
        """
        使用IQR方法检测异常值

        IQR = Q3 - Q1
        异常值: < Q1 - 1.5*IQR 或 > Q3 + 1.5*IQR
        """
        outlier_info = {}

        # 只处理数值列
        numeric_cols = df.select_dtypes(include=[np.number]).columns

        for col in numeric_cols:
            values = df[col].dropna().values

            if len(values) < 4:  # 数据太少，不检测
                continue

            # 计算四分位数
            Q1 = np.percentile(values, 25)
            Q3 = np.percentile(values, 75)
            IQR = Q3 - Q1

            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR

            # 找出异常值
            outliers = df[(df[col] < lower_bound) | (df[col] > upper_bound)]

            if len(outliers) > 0:
                outlier_info[col] = {
                    'count': len(outliers),
                    'lower_bound': round(lower_bound, 2),
                    'upper_bound': round(upper_bound, 2),
                    'values': outliers[col].tolist()[:5]  # 最多显示5个
                }

                # 将异常值替换为边界值
                df.loc[df[col] < lower_bound, col] = lower_bound
                df.loc[df[col] > upper_bound, col] = upper_bound

                logger.info(f"列 {col} 检测到 {len(outliers)} 个异常值，已处理")

        return df, outlier_info


class DataAggregationService:
    """数据聚合服务"""

    def aggregate_by_time(self, data: List[Dict],
                          freq: str = '5min') -> Dict[str, Any]:
        """
        按时间聚合数据

        Args:
            data: 原始数据
            freq: 聚合频率 ('1min', '5min', '1H', '1D')
        """
        df = pd.DataFrame(data)

        if 'timestamp' not in df.columns:
            return {'error': '缺少timestamp列'}

        # 设置时间索引
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df = df.set_index('timestamp')

        # 按时间聚合
        numeric_cols = df.select_dtypes(include=[np.number]).columns

        aggregated = df[numeric_cols].resample(freq).agg({
            col: ['mean', 'max', 'min', 'std'] for col in numeric_cols
        })

        # 展平多级列名
        aggregated.columns = [f'{col[0]}_{col[1]}' for col in aggregated.columns]
        aggregated = aggregated.reset_index()

        return {
            'frequency': freq,
            'aggregated_data': aggregated.to_dict('records'),
            'stats': {
                'total_points': len(aggregated),
                'time_range': {
                    'start': df.index.min().isoformat(),
                    'end': df.index.max().isoformat()
                }
            }
        }

    def calculate_summary(self, data: List[Dict]) -> Dict[str, Any]:
        """计算数据摘要统计"""
        df = pd.DataFrame(data)

        numeric_cols = df.select_dtypes(include=[np.number]).columns

        summary = {}
        for col in numeric_cols:
            values = df[col].dropna().values

            if len(values) > 0:
                summary[col] = {
                    'mean': round(float(np.mean(values)), 2),
                    'median': round(float(np.median(values)), 2),
                    'std': round(float(np.std(values)), 2),
                    'min': round(float(np.min(values)), 2),
                    'max': round(float(np.max(values)), 2),
                    'p25': round(float(np.percentile(values, 25)), 2),
                    'p75': round(float(np.percentile(values, 75)), 2),
                    'p95': round(float(np.percentile(values, 95)), 2),
                }

        return summary