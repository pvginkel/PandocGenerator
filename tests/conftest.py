"""Pytest fixtures for testing."""

import os
from pathlib import Path

import pytest

from app import create_app
from app.config import Settings
from app.services.container import ServiceContainer


@pytest.fixture
def temp_dirs(tmp_path: Path) -> dict[str, Path]:
    """Create temporary directories for testing.

    Args:
        tmp_path: pytest's tmp_path fixture

    Returns:
        Dictionary with paths to output_dir, trash_dir, and temp_dir
    """
    output_dir = tmp_path / "output"
    trash_dir = tmp_path / "trash"
    temp_dir = tmp_path / "temp"

    output_dir.mkdir()
    trash_dir.mkdir()
    temp_dir.mkdir()

    return {
        "output_dir": output_dir,
        "trash_dir": trash_dir,
        "temp_dir": temp_dir,
    }


@pytest.fixture
def settings(temp_dirs: dict[str, Path]) -> Settings:
    """Create test settings with temporary directories.

    Args:
        temp_dirs: Dictionary of temporary directory paths

    Returns:
        Settings instance configured for testing
    """
    # Set environment variables for test settings
    os.environ["FLASK_ENV"] = "testing"
    os.environ["DEBUG"] = "False"
    os.environ["OUTPUT_DIR"] = str(temp_dirs["output_dir"])
    os.environ["TRASH_DIR"] = str(temp_dirs["trash_dir"])
    os.environ["TEMP_DIR"] = str(temp_dirs["temp_dir"])

    # Clear the lru_cache to force reload of settings
    from app.config import get_settings
    get_settings.cache_clear()

    return get_settings()


@pytest.fixture
def app(settings: Settings):
    """Create Flask application for testing.

    Args:
        settings: Test settings

    Returns:
        Flask application instance
    """
    app = create_app(settings)
    app.config["TESTING"] = True

    yield app

    # Cleanup: stop background threads
    container = app.container
    temp_file_manager = container.temp_file_manager()
    temp_file_manager.shutdown()


@pytest.fixture
def client(app):
    """Create Flask test client.

    Args:
        app: Flask application instance

    Returns:
        Flask test client
    """
    return app.test_client()


@pytest.fixture
def container(app) -> ServiceContainer:
    """Get service container from app.

    Args:
        app: Flask application instance

    Returns:
        ServiceContainer instance
    """
    return app.container
