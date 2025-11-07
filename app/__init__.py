"""Flask application factory for Pandoc Converter backend."""

import logging
from pathlib import Path
from typing import TYPE_CHECKING

from flask import Flask
from flask_cors import CORS

if TYPE_CHECKING:
    from app.config import Settings

from app.app import App
from app.config import get_settings
from app.services.container import ServiceContainer

logger = logging.getLogger(__name__)


def _ensure_directories_exist(settings: "Settings") -> None:
    """Create and validate required directories at startup.

    Args:
        settings: Application settings with directory paths

    Raises:
        OSError: If directories cannot be created or are not writable
    """
    # Define directories to create
    directories = [
        Path(settings.OUTPUT_DIR),
        Path(settings.TRASH_DIR),
        Path(settings.TEMP_DIR),
    ]

    # Create directories if they don't exist
    for directory in directories:
        try:
            directory.mkdir(parents=True, exist_ok=True)
            logger.info(f"Ensured directory exists: {directory}")
        except OSError as e:
            logger.error(f"Failed to create directory {directory}: {e}")
            raise OSError(f"Cannot create directory {directory}: {e}") from e

    # Validate writability of each directory
    for directory in directories:
        test_file = directory / ".write_test"
        try:
            test_file.write_text("test")
            test_file.unlink()
            logger.debug(f"Validated writability of {directory}")
        except OSError as e:
            logger.error(f"Directory {directory} is not writable: {e}")
            raise OSError(f"Directory {directory} is not writable: {e}") from e


def create_app(settings: "Settings | None" = None) -> App:
    """Create and configure Flask application.

    Args:
        settings: Optional settings object (defaults to get_settings())

    Returns:
        Configured Flask application instance

    Raises:
        OSError: If required directories cannot be created or are not writable
    """
    app = App(__name__)

    # Load configuration
    if settings is None:
        settings = get_settings()

    app.config.from_object(settings)

    # Initialize SpecTree for OpenAPI docs
    from app.utils.spectree_config import configure_spectree

    configure_spectree(app)

    # Initialize service container
    container = ServiceContainer()
    container.config.override(settings)

    # Ensure required directories exist and are writable
    _ensure_directories_exist(settings)

    # Wire container with API modules
    wire_modules = [
        'app.api.health',
    ]

    container.wire(modules=wire_modules)

    app.container = container

    # Configure CORS
    CORS(app, origins=settings.CORS_ORIGINS)

    # Initialize Flask-Log-Request-ID for correlation tracking if available
    try:
        from flask_log_request_id import RequestID
        RequestID(app)
        logger.info("Flask-Log-Request-ID initialized for correlation tracking")
    except ImportError:
        logger.info("Flask-Log-Request-ID not available, skipping correlation tracking")

    # Register error handlers
    from app.utils.flask_error_handlers import register_error_handlers

    register_error_handlers(app)

    # Register main API blueprint
    from app.api import api_bp

    app.register_blueprint(api_bp)

    # Start temp file manager cleanup thread
    temp_file_manager = container.temp_file_manager()
    temp_file_manager.start_cleanup_thread()
    logger.info("Temporary file cleanup thread started")

    # Initialize shutdown coordinator signal handlers
    shutdown_coordinator = container.shutdown_coordinator()
    shutdown_coordinator.initialize()
    logger.info("Shutdown coordinator initialized with signal handlers")

    logger.info("Flask application created successfully")
    return app
