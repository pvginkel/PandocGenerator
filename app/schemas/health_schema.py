"""Health check response schemas."""

from pydantic import BaseModel, Field


class ToolStatus(BaseModel):
    """Status information for external tools."""

    available: bool = Field(
        description="Whether the tool is available",
        examples=[True, False]
    )
    version: str | None = Field(
        default=None,
        description="Version string of the tool if available",
        examples=["3.1.2", None]
    )


class DirectoryStatus(BaseModel):
    """Status information for a directory."""

    exists: bool = Field(
        description="Whether the directory exists",
        examples=[True, False]
    )
    writable: bool = Field(
        description="Whether the directory is writable",
        examples=[True, False]
    )


class DirectoriesStatus(BaseModel):
    """Status information for all required directories."""

    output_dir: DirectoryStatus = Field(
        description="Status of the output directory"
    )
    trash_dir: DirectoryStatus = Field(
        description="Status of the trash directory"
    )
    temp_dir: DirectoryStatus = Field(
        description="Status of the temp directory"
    )


class HealthResponse(BaseModel):
    """Health check response with detailed status information."""

    status: str = Field(
        description="Health status message",
        examples=["ready", "alive", "shutting down", "error"]
    )
    ready: bool = Field(
        description="Whether the service is ready to handle requests",
        examples=[True, False]
    )
    pandoc: ToolStatus | None = Field(
        default=None,
        description="Pandoc availability and version"
    )
    xelatex: ToolStatus | None = Field(
        default=None,
        description="XeLaTeX availability and version"
    )
    directories: DirectoriesStatus | None = Field(
        default=None,
        description="Directory existence and writability status"
    )
