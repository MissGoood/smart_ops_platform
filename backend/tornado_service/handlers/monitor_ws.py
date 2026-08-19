import tornado.websocket
import tornado.ioloop
import json
import random
from datetime import datetime
from typing import Set, Dict


class MonitorWebSocket(tornado.websocket.WebSocketHandler):
    """
    监控数据 WebSocket 处理器

    功能：
    1. 接收客户端连接
    2. 定时推送模拟监控数据
    3. 支持多客户端同时连接
    4. 连接断开自动清理
    """

    # 存储所有连接的客户端（类变量，共享）
    connected_clients: Set = set()

    # 定时器
    push_timer = None

    def check_origin(self, origin):
        """允许跨域连接（开发环境）"""
        return True

    def open(self):
        """客户端连接时触发"""
        # 把新客户端加入连接池
        self.connected_clients.add(self)

        client_ip = self.request.remote_ip
        total = len(self.connected_clients)

        print(f"🟢 新客户端连接: {client_ip}")
        print(f"   当前在线: {total} 个客户端")

        # 发送欢迎消息
        self.write_message(json.dumps({
            'type': 'welcome',
            'message': f'连接成功！当前在线 {total} 人',
            'timestamp': datetime.now().isoformat()
        }))

        # 启动定时推送（只启动一次）
        if self.push_timer is None:
            self.push_timer = tornado.ioloop.PeriodicCallback(
                self.push_monitor_data,
                3000  # 每3秒推送一次
            )
            self.push_timer.start()
            print("📡 定时推送已启动（每3秒）")

    def on_message(self, message):
        """收到客户端消息时触发"""
        try:
            data = json.loads(message)
            action = data.get('action', '')

            if action == 'ping':
                # 心跳检测
                self.write_message(json.dumps({
                    'type': 'pong',
                    'timestamp': datetime.now().isoformat()
                }))

            elif action == 'subscribe':
                # 订阅特定指标
                metric = data.get('metric', 'all')
                self.write_message(json.dumps({
                    'type': 'subscribed',
                    'metric': metric,
                    'message': f'已订阅 {metric} 指标'
                }))

            else:
                self.write_message(json.dumps({
                    'type': 'echo',
                    'data': data,
                    'message': '收到你的消息'
                }))

        except json.JSONDecodeError:
            self.write_message(json.dumps({
                'type': 'error',
                'message': '无效的JSON格式'
            }))

    def on_close(self):
        """客户端断开连接时触发"""
        self.connected_clients.discard(self)

        client_ip = self.request.remote_ip
        remaining = len(self.connected_clients)

        print(f"🔴 客户端断开: {client_ip}")
        print(f"   剩余在线: {remaining} 个客户端")

        # 如果没有客户端了，停止推送
        if remaining == 0 and self.push_timer:
            self.push_timer.stop()
            self.push_timer = None
            print("⏸️ 无在线客户端，停止推送")

    @classmethod
    def push_monitor_data(cls):
        """推送监控数据给所有客户端"""
        if not cls.connected_clients:
            return

        # 生成模拟监控数据
        monitor_data = {
            'type': 'monitor_data',
            'timestamp': datetime.now().isoformat(),
            'metrics': {
                'cpu': round(random.gauss(65, 15), 1),
                'memory': round(random.gauss(72, 10), 1),
                'disk': round(random.gauss(55, 5), 1),
                'network': round(random.gauss(100, 30), 1),
            },
            'alerts': []
        }

        # CPU超过90%时触发告警
        if monitor_data['metrics']['cpu'] > 90:
            monitor_data['alerts'].append({
                'level': 'critical',
                'metric': 'cpu',
                'value': monitor_data['metrics']['cpu'],
                'message': '⚠️ CPU使用率超过90%！'
            })

        # 内存超过85%时触发告警
        if monitor_data['metrics']['memory'] > 85:
            monitor_data['alerts'].append({
                'level': 'warning',
                'metric': 'memory',
                'value': monitor_data['metrics']['memory'],
                'message': '⚠️ 内存使用率超过85%！'
            })

        # 广播给所有客户端
        message = json.dumps(monitor_data, ensure_ascii=False)
        for client in cls.connected_clients:
            try:
                client.write_message(message)
            except Exception as e:
                print(f"推送失败: {e}")
                cls.connected_clients.discard(client)

        print(f"📤 推送数据到 {len(cls.connected_clients)} 个客户端 "
              f"(CPU: {monitor_data['metrics']['cpu']}%)")


class IndexHandler(tornado.web.RequestHandler):
    """首页处理器"""

    def get(self):
        self.write({
            'service': 'Tornado WebSocket 服务',
            'status': 'running',
            'endpoints': {
                'websocket': 'ws://127.0.0.1:8888/ws/monitor',
                'health': 'http://127.0.0.1:8888/health'
            }
        })


class HealthHandler(tornado.web.RequestHandler):
    """健康检查"""

    def get(self):
        self.write({
            'status': 'ok',
            'service': 'tornado-websocket',
            'online_clients': len(MonitorWebSocket.connected_clients)
        })