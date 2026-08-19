import requests
import json
import random
import numpy as np

BASE = 'http://127.0.0.1:5000/api/v1/numpy'

# 生成模拟 CPU 数据（带异常值）
np.random.seed(42)
normal_data = list(np.random.normal(65, 10, 100))
# 插入几个异常值
normal_data[20] = 150  # 明显的异常
normal_data[50] = 5    # 明显的异常

# 生成上升趋势数据
trend_data = [50 + i * 0.5 + random.uniform(-3, 3) for i in range(50)]

print("=" * 50)
print("1. 基础统计")
r = requests.post(f'{BASE}/stats', json={'data': normal_data})
print(json.dumps(r.json()['result'], indent=2, ensure_ascii=False))

print("\n" + "=" * 50)
print("2. Z-Score 异常检测")
r = requests.post(f'{BASE}/anomaly/zscore', json={'data': normal_data})
print(f"检测到 {r.json()['result']['anomaly_count']} 个异常")

print("\n" + "=" * 50)
print("3. 趋势预测")
r = requests.post(f'{BASE}/trend', json={'data': trend_data, 'steps': 5})
print(json.dumps(r.json()['result'], indent=2, ensure_ascii=False))

print("\n" + "=" * 50)
print("4. 相关性分析")
cpu_data = list(np.random.normal(65, 10, 50))
mem_data = [c * 0.8 + random.uniform(-5, 5) for c in cpu_data]  # 正相关
r = requests.post(f'{BASE}/correlation', json={'metric1': cpu_data, 'metric2': mem_data})
print(r.json()['result']['interpretation'])

print("\n✅ 测试完成！")