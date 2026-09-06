# Phase 2: Basic Flask Application Setup

**Goal:** Create a minimal Flask app with OpenAPI documentation, error handling, and configuration - without database dependencies.

## 2.1 Application Factory

**Files:**
- `app/__init__.py` - Application factory without SQLAlchemy
- `app/app.py` - Custom Flask class (if needed)
- `app/config.py` - Pydantic Settings

**Configuration requirements:**
- `OUTPUT_DIR` - Document storage directory path
- `TRASH_DIR` - Temporary deletion folder (60s retention)
- `TEMP_DIR` - Temporary files during conversion
- `MAX_UPLOAD_SIZE` - File upload limit
- `CORS_ORIGINS` - Frontend origins
- `PANDOC_PATH` - Path to Pandoc executable (optional)
- `XELATEX_PATH` - Path to xelatex (optional)

**Remove:**
- Database URL configuration
- SQLAlchemy initialization
- Session management
- Migration-related code

## 2.2 Service Container (Simplified)

**Files:**
- `app/services/container.py` - DI container without database session
- `app/services/base.py` - Remove or simplify (no BaseService with db)

**Container structure:**
```python
class ServiceContainer(containers.DeclarativeContainer):
    config = providers.Dependency(instance_of=Settings)

    # Singleton services (no database sessions needed)
    file_service = providers.Singleton(FileService, config=config)
    conversion_service = providers.Singleton(
        ConversionService,
        config=config,
        file_service=file_service
    )
```

## 2.3 Error Handling & Utilities

**Files:**
- `app/exceptions.py` - Custom exceptions (keep existing, may add new)
  - `FileNotFoundException`
  - `ConversionFailedException`
  - `InvalidFileTypeException`
- `app/utils/error_handling.py` - Error decorator (adapt, no database rollback)
- `app/utils/flask_error_handlers.py` - Flask error handlers (keep as-is)
- `app/utils/spectree_config.py` - OpenAPI configuration (keep as-is)

**New utilities needed:**
- `app/utils/file_utils.py` - Filename sanitization, Windows-style uniqueness
- `app/utils/temp_file_manager.py` - Temporary file cleanup

## 2.4 Health Check & Basic API

**Files:**
- `app/api/health.py` - Health check endpoint
  - Check Pandoc availability
  - Check xelatex availability
  - Check directory permissions (OUTPUT_DIR, TEMP_DIR)
  - Return system status

## 2.5 Testing Infrastructure

**Files:**
- `tests/conftest.py` - Pytest fixtures WITHOUT database
  - `app` fixture - Flask app instance
  - `client` fixture - Test client
  - `container` fixture - DI container
  - `temp_output_dir` fixture - Temporary OUTPUT_DIR for tests
  - `temp_trash_dir` fixture - Temporary TRASH_DIR for tests

**Remove:**
- All database fixtures (session, template_connection, etc.)
- SQLAlchemy-related test utilities
