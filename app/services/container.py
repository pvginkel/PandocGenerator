"""Dependency injection container for services."""

from dependency_injector import containers, providers

from app.config import Settings
from app.utils.shutdown_coordinator import ShutdownCoordinator
from app.utils.temp_file_manager import TempFileManager


class ServiceContainer(containers.DeclarativeContainer):
    """Container for service dependency injection."""

    # Configuration providers
    config = providers.Dependency(instance_of=Settings)

    # Shutdown coordinator - Singleton for managing graceful shutdown
    shutdown_coordinator = providers.Singleton(
        ShutdownCoordinator,
        graceful_shutdown_timeout=config.provided.GRACEFUL_SHUTDOWN_TIMEOUT,
    )

    # Temporary file manager - Singleton for background cleanup thread
    temp_file_manager = providers.Singleton(
        TempFileManager,
        base_path=config.provided.TEMP_DIR,
        cleanup_age_hours=config.provided.TEMP_FILE_CLEANUP_AGE_HOURS,
        shutdown_coordinator=shutdown_coordinator
    )
