"""多智能体协同教学系统 - Web模块"""

from .app import create_app
from .routes import register_routes

__all__ = ['create_app', 'register_routes']
