"""API blueprints for Pandoc Converter."""

from flask import Blueprint

# Create main API blueprint with /api prefix
api_bp = Blueprint("api", __name__, url_prefix="/api")

# Import and register resource blueprints as nested blueprints
# Note: Imports are done after api_bp creation to avoid circular imports
from app.api.health import health_bp  # noqa: E402

# Register health blueprint as a nested blueprint
# health_bp has url_prefix="/health", so final routes will be /api/health/*
api_bp.register_blueprint(health_bp)  # type: ignore[attr-defined]
