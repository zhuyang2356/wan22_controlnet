import os
from datetime import timedelta

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-secret-key-change-in-production'

    # Database
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'mysql+pymysql://root:password@localhost:3306/wan_animate'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_size': 10,
        'pool_recycle': 3600,
        'pool_pre_ping': True
    }

    # JWT
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-key-change-in-production'
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(days=7)
    JWT_TOKEN_LOCATION = ['headers']
    JWT_HEADER_NAME = 'Authorization'
    JWT_HEADER_TYPE = 'Bearer'

    # Redis
    REDIS_URL = os.environ.get('REDIS_URL') or 'redis://localhost:6379/0'

    # Celery
    CELERY_BROKER_URL = REDIS_URL
    CELERY_RESULT_BACKEND = REDIS_URL
    CELERY_TASK_TRACK_STARTED = True
    CELERY_TASK_TIME_LIMIT = 30 * 60
    CELERY_WORKER_PREFETCH_MULTIPLIER = 1

    # File Upload
    UPLOAD_FOLDER = os.environ.get('UPLOAD_FOLDER') or '/data/uploads'
    OUTPUT_FOLDER = os.environ.get('OUTPUT_FOLDER') or '/data/outputs'
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'mp4', 'webm'}
    IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg'}
    VIDEO_EXTENSIONS = {'mp4', 'webm'}

    # Template Storage
    TEMPLATE_FOLDER = os.environ.get('TEMPLATE_FOLDER') or '/data/templates'
    SKELETON_FOLDER = os.environ.get('SKELETON_FOLDER') or '/data/skeletons'

    # GPU Inference Service
    INFERENCE_SERVICE_URL = os.environ.get('INFERENCE_SERVICE_URL') or 'http://localhost:8000'
    INFERENCE_TIMEOUT = 600

    # WebSocket
    SOCKETIO_MESSAGE_QUEUE = REDIS_URL

    # CORS
    CORS_ORIGINS = os.environ.get('CORS_ORIGINS', '*').split(',')

class DevelopmentConfig(Config):
    DEBUG = True

class ProductionConfig(Config):
    DEBUG = False

class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
