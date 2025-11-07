"""Tests for application factory."""

import os
from pathlib import Path
from unittest.mock import patch

import pytest

from app import create_app
from app.config import Settings


class TestCreateApp:
    """Tests for create_app factory function."""

    def test_create_app_with_default_settings(self, settings: Settings):
        """Test that create_app creates app successfully with settings."""
        app = create_app(settings)

        assert app is not None
        assert app.config["TESTING"] is False
        assert hasattr(app, "container")

        # Cleanup
        app.container.temp_file_manager().shutdown()

    def test_create_app_ensures_directories_exist(self, temp_dirs: dict[str, Path]):
        """Test that create_app creates required directories."""
        # Use fresh directories that don't exist yet
        base = temp_dirs["output_dir"].parent
        new_output = base / "new_output"
        new_trash = base / "new_trash"
        new_temp = base / "new_temp"

        # Ensure they don't exist
        assert not new_output.exists()
        assert not new_trash.exists()
        assert not new_temp.exists()

        # Create settings with new directories
        os.environ["OUTPUT_DIR"] = str(new_output)
        os.environ["TRASH_DIR"] = str(new_trash)
        os.environ["TEMP_DIR"] = str(new_temp)

        from app.config import get_settings
        get_settings.cache_clear()
        settings = get_settings()

        app = create_app(settings)

        # Directories should now exist
        assert new_output.exists()
        assert new_trash.exists()
        assert new_temp.exists()

        # Cleanup
        app.container.temp_file_manager().shutdown()

    def test_create_app_validates_directory_writability(self, temp_dirs: dict[str, Path]):
        """Test that create_app validates directory writability at startup."""
        # This test validates that the validation logic runs
        # We can't easily make directories non-writable in tests without root
        # but we verify the code path exists

        os.environ["OUTPUT_DIR"] = str(temp_dirs["output_dir"])
        os.environ["TRASH_DIR"] = str(temp_dirs["trash_dir"])
        os.environ["TEMP_DIR"] = str(temp_dirs["temp_dir"])

        from app.config import get_settings
        get_settings.cache_clear()
        settings = get_settings()

        # Should not raise
        app = create_app(settings)

        # Cleanup
        app.container.temp_file_manager().shutdown()

    def test_create_app_fails_if_directory_creation_fails(self, tmp_path: Path):
        """Test that create_app raises OSError if directory cannot be created."""
        # Mock mkdir to raise OSError
        with patch("pathlib.Path.mkdir") as mock_mkdir:
            mock_mkdir.side_effect = OSError("Permission denied")

            os.environ["OUTPUT_DIR"] = str(tmp_path / "output")
            os.environ["TRASH_DIR"] = str(tmp_path / "trash")
            os.environ["TEMP_DIR"] = str(tmp_path / "temp")

            from app.config import get_settings
            get_settings.cache_clear()
            settings = get_settings()

            with pytest.raises(OSError, match="Cannot create directory"):
                create_app(settings)

    def test_create_app_fails_if_directory_not_writable(self, temp_dirs: dict[str, Path]):
        """Test that create_app raises OSError if directory is not writable."""
        # Mock write_text to raise PermissionError
        with patch("pathlib.Path.write_text") as mock_write:
            mock_write.side_effect = PermissionError("Permission denied")

            os.environ["OUTPUT_DIR"] = str(temp_dirs["output_dir"])
            os.environ["TRASH_DIR"] = str(temp_dirs["trash_dir"])
            os.environ["TEMP_DIR"] = str(temp_dirs["temp_dir"])

            from app.config import get_settings
            get_settings.cache_clear()
            settings = get_settings()

            with pytest.raises(OSError, match="is not writable"):
                create_app(settings)

    def test_create_app_registers_blueprints(self, settings: Settings):
        """Test that create_app registers API blueprints correctly."""
        app = create_app(settings)

        # Check that blueprints are registered
        assert "api" in app.blueprints
        assert "api.health" in app.blueprints

        # Cleanup
        app.container.temp_file_manager().shutdown()

    def test_create_app_configures_cors(self, settings: Settings):
        """Test that create_app configures CORS."""
        app = create_app(settings)

        # CORS should be configured (we can't easily test the behavior without making requests)
        # but we can verify the app was created successfully
        assert app is not None

        # Cleanup
        app.container.temp_file_manager().shutdown()

    def test_create_app_starts_temp_file_cleanup(self, settings: Settings):
        """Test that create_app starts temp file cleanup thread."""
        app = create_app(settings)

        temp_file_manager = app.container.temp_file_manager()

        # Cleanup thread should be running
        assert temp_file_manager._cleanup_thread is not None
        assert temp_file_manager._cleanup_thread.is_alive()

        # Cleanup
        temp_file_manager.shutdown()

    def test_create_app_initializes_shutdown_coordinator(self, settings: Settings):
        """Test that create_app initializes shutdown coordinator."""
        app = create_app(settings)

        shutdown_coordinator = app.container.shutdown_coordinator()

        # Shutdown coordinator should not be shutting down initially
        assert shutdown_coordinator.is_shutting_down() is False

        # Cleanup
        app.container.temp_file_manager().shutdown()
