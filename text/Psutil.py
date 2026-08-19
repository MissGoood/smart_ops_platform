import psutil

# 试试看
print(f"CPU: {psutil.cpu_percent()}%")
print(f"内存: {psutil.virtual_memory().percent}%")
print(f"磁盘: {psutil.disk_usage('/').percent}%")