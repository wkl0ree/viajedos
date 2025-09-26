"""Módulo base que expone create_app().
Se utiliza para cumplir con la expectativa de un punto de entrada que importe
`create_app` desde `base`.
"""
from app import app as _app

def create_app():
    """Devuelve la instancia ya creada de la aplicación Flask.
    En proyectos más complejos esta función se usaría para configurar la app
    (config, extensiones, blueprints) y retornarla.
    """
    return _app
