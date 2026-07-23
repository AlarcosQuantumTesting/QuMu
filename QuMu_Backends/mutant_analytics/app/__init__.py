"""
Mutation Analytics Application
Análisis y estadísticas de mutation testing
"""

__version__ = "1.0.0"
__author__ = "Mutation Analytics Team"

from .app import app, create_app

__all__ = [
    "app",
    "create_app",
]
