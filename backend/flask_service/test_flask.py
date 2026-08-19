import requests
import json

BASE_URL = 'http://127.0.0.1:5000'

# 测试1: 健康检查
print("=" * 50)
print("测试1: 健康检查")
response = requests.get(f'{BASE_URL}/health')
print(f"状态码: {response.status_code}")
print(json.dumps(response.json(), indent=2, ensure_ascii=False))

# 测试2: 数据清洗
print("\n" + "=" * 50)
print("测试2: 数据清洗")

# 生成测试数据
import random
from datetime import datetime, timedelta

base_time = datetime.now()
test_data = []
for i in range(50):
    record = {
        'timestamp': (base_time + timedelta(minutes=i)).isoformat(),
        'cpu': random.gauss(70, 15),  # 均值70，标准差15的正态分布
        'memory': random.gauss(65, 10),
        'disk_usage': random.gauss(55, 5),
    }
    # 添加一些异常
    if i == 20:
        record['cpu'] = 99.9  # 异常高
    if i == 30:
        record['cpu'] = None  # 缺失值
    test_data.append(record)

response = requests.post(
    f'{BASE_URL}/api/v1/clean/monitoring',
    json={'data': test_data}
)
print(f"状态码: {response.status_code}")
result = response.json()
print(f"清洗报告: {json.dumps(result['quality_report'], indent=2, ensure_ascii=False)}")

# 测试3: 趋势分析
print("\n" + "=" * 50)
print("测试3: 趋势分析")

cpu_values = [r['cpu'] for r in test_data if r['cpu'] is not None]
response = requests.post(
    f'{BASE_URL}/api/v1/analysis/trend',
    json={'data': cpu_values, 'metric_name': 'cpu'}
)
print(f"状态码: {response.status_code}")
print(json.dumps(response.json(), indent=2, ensure_ascii=False))

print("\n✅ Flask服务测试完成！")