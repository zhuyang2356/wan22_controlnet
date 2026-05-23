from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_socketio import SocketIO
from flask_cors import CORS
from flask_caching import Cache
from celery import Celery
import os

db = SQLAlchemy()
jwt = JWTManager()
socketio = SocketIO()
cache = Cache()
celery = Celery()

def create_app(config_name='development'):
    app = Flask(__name__)

    from configs.config import config
    app.config.from_object(config[config_name])

    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)
    os.makedirs(app.config['TEMPLATE_FOLDER'], exist_ok=True)
    os.makedirs(app.config['SKELETON_FOLDER'], exist_ok=True)

    db.init_app(app)
    jwt.init_app(app)
    CORS(app, origins=app.config['CORS_ORIGINS'], supports_credentials=True)
    cache.init_app(app)
    socketio.init_app(
        app,
        cors_allowed_origins="*",
        message_queue=app.config['SOCKETIO_MESSAGE_QUEUE'],
        async_mode='eventlet'
    )

    celery.conf.update(
        broker_url=app.config['CELERY_BROKER_URL'],
        result_backend=app.config['CELERY_RESULT_BACKEND']
    )

    from app.routes import auth, images, templates, tasks, results
    app.register_blueprint(auth.bp)
    app.register_blueprint(images.bp)
    app.register_blueprint(templates.bp)
    app.register_blueprint(tasks.bp)
    app.register_blueprint(results.bp)

    @app.route('/health')
    def health():
        return {'status': 'healthy'}

    return app
