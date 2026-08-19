import os

class Config:
    """基础配置"""
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key')
    JSON_AS_ASCII = False  # 支持中文
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 限制上传16MB

class DevelopmentConfig(Config):
    """开发环境配置"""
    DEBUG = True
    DJANGO_API_URL = 'http://127.0.0.1:8000/api'

class ProductionConfig(Config):
    """生产环境配置"""
    DEBUG = False
    DJANGO_API_URL = 'http://django_app:8000/api'

# 配置字典
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}