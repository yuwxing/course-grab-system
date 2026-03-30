"""Flask应用工厂"""

from flask import Flask
import os


def create_app():
    """创建Flask应用"""
    app = Flask(__name__)
    app.secret_key = os.urandom(24)
    app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024
    
    from .routes import register_routes
    register_routes(app)
    
    return app
