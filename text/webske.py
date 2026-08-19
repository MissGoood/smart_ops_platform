import websocket
import json

# 连接 WebSocket
ws = websocket.create_connection("ws://127.0.0.1:8888/ws/monitor")

# 接收欢迎消息
print("收到:", ws.recv())

# 等待几条数据推送
for i in range(3):
    print(f"数据 {i+1}:", ws.recv())

# 发送心跳33                               
ws.send(json.dumps({"action": "ping"}))
print("心跳响应:", ws.recv())

# 关闭连接
ws.close()
