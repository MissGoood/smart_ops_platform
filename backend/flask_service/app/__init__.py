from flask import Flask
from flask_cors import CORS
from config import config

def create_app(config_name='default'):
    """Flask应用工厂"""
    app = Flask(__name__)

    # 加载配置
    app.config.from_object(config[config_name])

    # 启用CORS
    CORS(app)

    # 注册蓝图
    from app.api.data_clean import data_clean_bp
    from app.api.analysis import analysis_bp
    from app.api.numpy_analysis import numpy_bp

    app.register_blueprint(data_clean_bp, url_prefix='/api/v1/clean')
    app.register_blueprint(analysis_bp, url_prefix='/api/v1/analysis')
    app.register_blueprint(numpy_bp, url_prefix='/api/v1/numpy')

    # 健康检查
    @app.route('/health')
    def health():
        return {'status': 'ok', 'service': 'flask-data-service'}

    return app
