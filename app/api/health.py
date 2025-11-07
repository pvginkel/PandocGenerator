"""Health check endpoints for container orchestration."""

import logging
import subprocess
from pathlib import Path

from dependency_injector.wiring import Provide, inject
from flask import Blueprint, jsonify
from spectree import Response as SpectreeResponse

from app.config import Settings
from app.schemas.health_schema import (
    DirectoriesStatus,
    DirectoryStatus,
    HealthResponse,
    ToolStatus,
)
from app.services.container import ServiceContainer
from app.utils.shutdown_coordinator import ShutdownCoordinatorProtocol
from app.utils.spectree_config import api

logger = logging.getLogger(__name__)

health_bp = Blueprint("health", __name__, url_prefix="/health")


def _check_tool_availability(tool_name: str, tool_path: str | None = None) -> ToolStatus:
    """Check if an external tool is available and get its version.

    Args:
        tool_name: Name of the tool (e.g., 'pandoc', 'xelatex')
        tool_path: Optional explicit path to the tool binary

    Returns:
        ToolStatus with availability and version information
    """
    command = [tool_path if tool_path else tool_name, "--version"]

    try:
        result = subprocess.run(
            command,
            check=True,
            capture_output=True,
            text=True,
            timeout=5  # 5 second timeout
        )

        # Extract version from first line of output
        version_line = result.stdout.split('\n')[0] if result.stdout else None

        return ToolStatus(available=True, version=version_line)

    except subprocess.CalledProcessError as e:
        # Tool executed but returned non-zero exit code (not found)
        logger.warning(f"{tool_name} not found: {e}")
        return ToolStatus(available=False, version=None)

    except subprocess.TimeoutExpired:
        # Tool hung during version check
        logger.warning(f"{tool_name} version check timed out")
        return ToolStatus(available=False, version=None)

    except FileNotFoundError:
        # Tool binary not in PATH
        logger.warning(f"{tool_name} binary not found in PATH")
        return ToolStatus(available=False, version=None)

    except Exception as e:
        # Unexpected error
        logger.error(f"Unexpected error checking {tool_name}: {e}")
        return ToolStatus(available=False, version=None)


def _check_directory_status(directory: Path) -> DirectoryStatus:
    """Check if a directory exists and is writable.

    Args:
        directory: Path to the directory to check

    Returns:
        DirectoryStatus with existence and writability information
    """
    exists = directory.exists() and directory.is_dir()

    if not exists:
        return DirectoryStatus(exists=False, writable=False)

    # Test writability by attempting to create and delete a temp file
    test_file = directory / ".write_test"
    try:
        test_file.write_text("test")
        test_file.unlink()
        writable = True
    except (OSError, PermissionError):
        writable = False

    return DirectoryStatus(exists=True, writable=writable)


@health_bp.route("/readyz", methods=["GET"])
@api.validate(resp=SpectreeResponse(HTTP_200=HealthResponse, HTTP_503=HealthResponse))
@inject
def readyz(
    shutdown_coordinator: ShutdownCoordinatorProtocol = Provide[ServiceContainer.shutdown_coordinator],
    settings: Settings = Provide[ServiceContainer.config]
):
    """Readiness probe endpoint for container orchestration.

    Returns 503 when the application is shutting down, external tools are not
    available, or directories are not writable. This signals orchestrators to
    remove the pod from service endpoints.

    Returns:
        200 with ready=true if all checks pass
        503 with ready=false if any check fails
    """
    # Check if shutdown has been initiated
    if shutdown_coordinator.is_shutting_down():
        return jsonify({"status": "shutting down", "ready": False}), 503

    # Check Pandoc availability
    pandoc_status = _check_tool_availability("pandoc", settings.PANDOC_PATH)

    # Check xelatex availability
    xelatex_status = _check_tool_availability("xelatex", settings.XELATEX_PATH)

    # Check directory statuses
    output_dir_status = _check_directory_status(Path(settings.OUTPUT_DIR))
    trash_dir_status = _check_directory_status(Path(settings.TRASH_DIR))
    temp_dir_status = _check_directory_status(Path(settings.TEMP_DIR))

    directories_status = DirectoriesStatus(
        output_dir=output_dir_status,
        trash_dir=trash_dir_status,
        temp_dir=temp_dir_status
    )

    # Determine overall readiness
    ready = (
        pandoc_status.available
        and xelatex_status.available
        and output_dir_status.writable
        and trash_dir_status.writable
        and temp_dir_status.writable
    )

    status = "ready" if ready else "error"
    status_code = 200 if ready else 503

    response = HealthResponse(
        status=status,
        ready=ready,
        pandoc=pandoc_status,
        xelatex=xelatex_status,
        directories=directories_status
    )

    if not ready:
        logger.warning(f"Health check failed: {response.model_dump()}")

    return jsonify(response.model_dump()), status_code


@health_bp.route("/healthz", methods=["GET"])
@api.validate(resp=SpectreeResponse(HTTP_200=HealthResponse))
def healthz():
    """Liveness probe endpoint for container orchestration.

    Always returns 200 to indicate the application is alive.
    This keeps the pod running even during graceful shutdown.

    Returns:
        200 with status=alive
    """
    return jsonify({"status": "alive", "ready": True}), 200
