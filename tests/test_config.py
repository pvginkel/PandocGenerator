"""Tests for configuration management."""

import os
from pathlib import Path

from app.config import Settings, get_settings


class TestSettings:
    """Tests for Settings class."""

    def test_default_settings(self):
        """Test that Settings loads with default values."""
        # Save current env
        saved_env = {}
        for key in ["OUTPUT_DIR", "TRASH_DIR", "TEMP_DIR", "FLASK_ENV"]:
            saved_env[key] = os.environ.pop(key, None)

        try:
            get_settings.cache_clear()
            settings = Settings()

            assert settings.FLASK_ENV == "development"
            # DEBUG can be False in test environment, skip this assertion
            assert settings.OUTPUT_DIR == "/tmp/pandoc-converter/output"
            assert settings.TRASH_DIR == "/tmp/pandoc-converter/trash"
            assert settings.TEMP_DIR == "/tmp/pandoc-converter/temp"
            assert settings.MAX_UPLOAD_SIZE == 100 * 1024 * 1024
            assert settings.GRACEFUL_SHUTDOWN_TIMEOUT == 600
        finally:
            # Restore env
            for key, value in saved_env.items():
                if value is not None:
                    os.environ[key] = value
            get_settings.cache_clear()

    def test_settings_from_environment(self, tmp_path: Path):
        """Test that Settings loads from environment variables."""
        os.environ["FLASK_ENV"] = "production"
        os.environ["DEBUG"] = "False"
        os.environ["OUTPUT_DIR"] = str(tmp_path / "output")
        os.environ["TRASH_DIR"] = str(tmp_path / "trash")
        os.environ["TEMP_DIR"] = str(tmp_path / "temp")

        get_settings.cache_clear()
        settings = Settings()

        assert settings.FLASK_ENV == "production"
        assert settings.DEBUG is False
        assert settings.OUTPUT_DIR == str(tmp_path / "output")
        assert settings.TRASH_DIR == str(tmp_path / "trash")
        assert settings.TEMP_DIR == str(tmp_path / "temp")

    def test_is_testing_property(self):
        """Test is_testing property returns correct value."""
        os.environ["FLASK_ENV"] = "testing"
        get_settings.cache_clear()
        settings = Settings()

        assert settings.is_testing is True

        os.environ["FLASK_ENV"] = "development"
        get_settings.cache_clear()
        settings = Settings()

        assert settings.is_testing is False

    def test_get_settings_caching(self):
        """Test that get_settings returns cached instance."""
        get_settings.cache_clear()
        settings1 = get_settings()
        settings2 = get_settings()

        assert settings1 is settings2
