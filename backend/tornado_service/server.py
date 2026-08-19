import tornado.ioloop
import tornado.web
from handlers.monitor_ws import MonitorWebSocket, IndexHandler, HealthHandler


def make_app():
    """创建 Tornado 应用"""
    return tornado.web.Application(
        handlers=[
            # 静态页面
            (r'/', IndexHandler),

            # 健康检查
            (r'/health', HealthHandler),

            # WebSocket 连接
            (r'/ws/monitor', MonitorWebSocket),
        ],
        debug=True,
        autoreload=True,  # 代码修改自动重启
    )


if __name__ == '__main__':
    app = make_app()

    port = 8888
    app.listen(port)

    print("=" * 50)
    print("🚀 Tornado WebSocket 服务已启动")
    print(f"   地址: ws://127.0.0.1:{port}/ws/monitor")
    print(f"   健康检查: http://127.0.0.1:{port}/health")
    print("=" * 50)

    # 启动事件循环
    tornado.ioloop.IOLoop.current().start()