import numpy as np
import time

# 创建 100 万个数字
size = 1_000_000

# Python 列表方式
start = time.time()
py_list = list(range(size))
py_result = [x * 2 for x in py_list]
print(f"Python 耗时: {time.time() - start:.3f}秒")

# NumPy 方式
start = time.time()
np_arr = np.arange(size)
np_result = np_arr * 2   # 直接运算，不需要循环！
print(f"NumPy 耗时: {time.time() - start:.3f}秒")

# 输出：NumPy 快 10-50 倍！


# Python 耗时: 0.062秒
# NumPy 耗时: 0.001秒




# ========== 创建数组 ==========
arrpy = [85.5, 86.2, 91.3, 87.1, 88.0]
arr = np.array([85.5, 86.2, 91.3, 87.1, 88.0])
print(f"numpy创建数组：{arr}")  # [85.5 86.2 91.3 87.1 88. ]
print(f"python创建数组：{arrpy}")

# ========== 基本运算（不需要循环！）==========
print(arr + 10)     # 每个元素 +10
print(arr * 2)      # 每个元素 *2
print(arr > 90)     # [False False True False False]

# ========== 统计分析 ==========
print(arr.mean())   # 均值：87.62
print(arr.std())    # 标准差：2.23
print(arr.max())    # 最大值：91.3
print(arr.min())    # 最小值：85.5
print(arr.argmax()) # 最大值位置：2（第3个）

# ========== 百分位数 ==========
print(np.percentile(arr, 50))  # 中位数：87.1
print(np.percentile(arr, 95))  # P95：90.76