"""Custom Flask application class."""

from flask import Flask

from app.services.container import ServiceContainer


class App(Flask):
    """Flask application with service container attached for type hints."""

    container: ServiceContainer
