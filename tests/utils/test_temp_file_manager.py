"""Tests for temporary file manager."""

import time
from pathlib import Path

from app.utils.shutdown_coordinator import ShutdownCoordinator
from app.utils.temp_file_manager import TempFileManager


class TestTempFileManager:
    """Tests for TempFileManager."""

    def test_initialization(self, tmp_path: Path):
        """Test temp file manager initializes and creates base directory."""
        base_path = tmp_path / "temp"
        coordinator = ShutdownCoordinator(graceful_shutdown_timeout=10)

        TempFileManager(
            base_path=str(base_path),
            cleanup_age_hours=24,
            shutdown_coordinator=coordinator
        )

        assert base_path.exists()
        assert base_path.is_dir()

    def test_create_temp_directory(self, tmp_path: Path):
        """Test creating temporary directories with timestamp and UUID."""
        coordinator = ShutdownCoordinator(graceful_shutdown_timeout=10)
        manager = TempFileManager(
            base_path=str(tmp_path),
            cleanup_age_hours=24,
            shutdown_coordinator=coordinator
        )

        temp_dir1 = manager.create_temp_directory()
        temp_dir2 = manager.create_temp_directory()

        # Both directories should exist
        assert temp_dir1.exists()
        assert temp_dir2.exists()

        # Directory names should be unique
        assert temp_dir1 != temp_dir2

        # Directory names should contain timestamp format
        assert "_" in temp_dir1.name

    def test_cleanup_old_files(self, tmp_path: Path):
        """Test cleanup of old temporary files."""
        coordinator = ShutdownCoordinator(graceful_shutdown_timeout=10)

        # Use very short cleanup age for testing (0.001 hours = 3.6 seconds)
        manager = TempFileManager(
            base_path=str(tmp_path),
            cleanup_age_hours=0.001,
            shutdown_coordinator=coordinator
        )

        # Create a temporary directory
        temp_dir = manager.create_temp_directory()
        test_file = temp_dir / "test.txt"
        test_file.write_text("test content")

        # Wait for files to age beyond threshold
        time.sleep(4)

        # Run cleanup
        cleaned_count = manager.cleanup_old_files()

        # Directory should be cleaned up
        assert cleaned_count == 1
        assert not temp_dir.exists()

    def test_cleanup_preserves_young_files(self, tmp_path: Path):
        """Test that cleanup preserves files younger than threshold."""
        coordinator = ShutdownCoordinator(graceful_shutdown_timeout=10)

        # Use long cleanup age
        manager = TempFileManager(
            base_path=str(tmp_path),
            cleanup_age_hours=24,
            shutdown_coordinator=coordinator
        )

        # Create a temporary directory
        temp_dir = manager.create_temp_directory()
        test_file = temp_dir / "test.txt"
        test_file.write_text("test content")

        # Run cleanup immediately
        cleaned_count = manager.cleanup_old_files()

        # Directory should still exist
        assert cleaned_count == 0
        assert temp_dir.exists()
        assert test_file.exists()

    def test_cleanup_thread_stops_on_shutdown(self, tmp_path: Path):
        """Test that cleanup thread stops when shutdown event is set."""
        coordinator = ShutdownCoordinator(graceful_shutdown_timeout=10)
        manager = TempFileManager(
            base_path=str(tmp_path),
            cleanup_age_hours=24,
            shutdown_coordinator=coordinator
        )

        # Start cleanup thread
        manager.start_cleanup_thread()

        # Thread should be running
        assert manager._cleanup_thread is not None
        assert manager._cleanup_thread.is_alive()

        # Trigger shutdown
        manager.shutdown()

        # Give thread time to stop
        time.sleep(0.5)

        # Thread should have stopped
        assert not manager._cleanup_thread.is_alive()

    def test_cleanup_with_empty_directory(self, tmp_path: Path):
        """Test cleanup handles empty base directory."""
        coordinator = ShutdownCoordinator(graceful_shutdown_timeout=10)
        manager = TempFileManager(
            base_path=str(tmp_path),
            cleanup_age_hours=24,
            shutdown_coordinator=coordinator
        )

        # Run cleanup on empty directory
        cleaned_count = manager.cleanup_old_files()

        assert cleaned_count == 0

    def test_cleanup_with_nonexistent_directory(self, tmp_path: Path):
        """Test cleanup handles nonexistent base directory."""
        coordinator = ShutdownCoordinator(graceful_shutdown_timeout=10)
        base_path = tmp_path / "nonexistent"

        manager = TempFileManager(
            base_path=str(base_path),
            cleanup_age_hours=24,
            shutdown_coordinator=coordinator
        )

        # Remove base directory
        import shutil
        shutil.rmtree(base_path)

        # Run cleanup
        cleaned_count = manager.cleanup_old_files()

        assert cleaned_count == 0
