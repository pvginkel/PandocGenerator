# Phase 2: Basic Flask Application Setup — Technical Plan

## 0) Research Log & Findings

**Areas researched:**
- Source backend architecture at `/work/source-backend`
- Application factory pattern in `app/__init__.py` (lines 1-155)
- Configuration management via Pydantic in `app/config.py` (lines 1-228)
- Dependency injection container in `app/services/container.py` (lines 1-198)
- Health check patterns in `app/api/health.py` (lines 1-109)
- Error handling utilities in `app/utils/error_handling.py` (lines 1-208) and `app/utils/flask_error_handlers.py` (lines 1-75)
- OpenAPI configuration in `app/utils/spectree_config.py` (lines 1-47)
- Blueprint registration pattern in `app/api/__init__.py` (lines 1-55)
- Graceful shutdown in `app/utils/shutdown_coordinator.py` (lines 1-100)
- Temporary file management in `app/utils/temp_file_manager.py` (lines 1-100)

**Key findings:**
1. Source uses SQLAlchemy with session management via `db_session` in container - need to remove entirely
2. Source has sophisticated shutdown coordinator and temp file manager - can adapt directly for file-based operations
3. Source uses `dependency-injector` with `ContextLocalSingleton` for database sessions - convert to simpler `Factory`/`Singleton` providers without database
4. Source has comprehensive error handling with custom exceptions - perfect fit for file-based operations
5. Source uses SpecTree for OpenAPI with custom path `/api/docs` - matches requirements
6. Health checks in source validate database and migrations - need to replace with Pandoc/xelatex/directory checks
7. Application factory uses teardown_request for database cleanup - remove entirely since no database
8. Source registers SIGTERM/SIGINT handlers via shutdown coordinator - keep for graceful shutdown during conversions

**Conflicts resolved:**
1. Source uses `/health` prefix for health endpoints, but requirement specifies `/api/health/readyz` and `/api/health/healthz` - will use `/api/health` prefix and nested routes
2. Source has complex session management in teardown_request - will remove completely
3. Source initializes S3, metrics, temp file manager on startup - will keep temp file manager and metrics pattern, skip S3
4. Source uses custom `App` class extending Flask to attach container - will replicate this pattern

## 1) Intent & Scope

**User intent**

Create a minimal Flask application foundation that establishes the architecture for the Pandoc Converter project. This involves adapting the database-backed source architecture into a file-system-only architecture while maintaining the layered patterns (API, services, schemas, utils) and providing OpenAPI documentation, health checks, and configuration management.

**Prompt quotes**

"create a minimal Flask app with OpenAPI documentation, error handling, and configuration WITHOUT database dependencies"

"All routes must start with /api"

"OpenAPI endpoint: /api/docs/openapi.json"

"Health endpoints: /api/health/readyz - actual health check (Pandoc availability, xelatex availability, directory permissions), /api/health/healthz - static response"

"conversion from a database-backed architecture to a file-system-only architecture"

**In scope**

- Application factory pattern without SQLAlchemy/database initialization
- Pydantic Settings for configuration with file system paths (OUTPUT_DIR, TRASH_DIR, TEMP_DIR)
- Dependency injection container without database session providers
- Custom exception classes for file operations (FileNotFoundException, ConversionFailedException, etc.)
- Error handling decorator without database rollback logic
- OpenAPI documentation via SpecTree at `/api/docs` and `/api/docs/openapi.json`
- Health check endpoints at `/api/health/readyz` (with Pandoc/xelatex/directory checks) and `/api/health/healthz` (static)
- Graceful shutdown coordinator integration (adapted from source)
- Temporary file manager for conversion operations
- Testing infrastructure without database fixtures

**Out of scope**

- Actual conversion logic (deferred to Phase 3)
- Document management endpoints (deferred to Phase 4)
- Metrics collection and Prometheus integration (will add in later phases)
- Background workers for trash cleanup (deferred to Phase 4)
- CORS configuration (will add when frontend integration happens)
- File system utilities for Windows-style naming (deferred to Phase 3/4)

**Assumptions / constraints**

- Pandoc 3.x and xelatex are installed and available in system PATH
- File system directories (OUTPUT_DIR, TRASH_DIR, TEMP_DIR) can be created at startup
- No authentication/authorization required (single-user local app per product brief)
- Python 3.11+ with Flask, Pydantic v2, dependency-injector, SpecTree
- Testing with pytest and temporary directories
- Configuration via environment variables and .env files
- Source architecture at `/work/source-backend` serves as reference for patterns

## 2) Affected Areas & File Map

- Area: `app/__init__.py` - Application factory
- Why: Create Flask app without database initialization, register blueprints, configure error handlers, initialize DI container
- Evidence: `/work/source-backend/app/__init__.py:1-155` shows factory pattern with db.init_app, session management, blueprint registration, error handlers

- Area: `app/app.py` - Custom Flask class
- Why: Extend Flask to attach service container for type hints
- Evidence: `/work/source-backend/app/app.py:1-8` shows minimal App class with container attribute

- Area: `app/config.py` - Configuration settings
- Why: Define Pydantic Settings for file system paths, upload limits, external tool paths
- Evidence: `/work/source-backend/app/config.py:1-228` shows comprehensive Settings with database config - need to replace with file-based config

- Area: `app/exceptions.py` - Custom exceptions
- Why: Define file-specific exceptions (FileNotFoundException, ConversionFailedException, InvalidFileTypeException)
- Evidence: `/work/source-backend/app/exceptions.py:1-73` shows BusinessLogicException base with specific exception types

- Area: `app/services/container.py` - Dependency injection container
- Why: Define service providers without database session management
- Evidence: `/work/source-backend/app/services/container.py:1-198` shows DeclarativeContainer with session_maker and db_session providers

- Area: `app/utils/error_handling.py` - Error decorator
- Why: Adapt handle_api_errors decorator to remove database rollback logic
- Evidence: `/work/source-backend/app/utils/error_handling.py:1-208` shows decorator with db_session.info['needs_rollback'] logic

- Area: `app/utils/flask_error_handlers.py` - Flask error handlers
- Why: Register global error handlers for common HTTP errors
- Evidence: `/work/source-backend/app/utils/flask_error_handlers.py:1-75` shows error handlers for 404, 405, 500, ValidationError, IntegrityError

- Area: `app/utils/spectree_config.py` - OpenAPI configuration
- Why: Configure SpecTree with correct API title and paths
- Evidence: `/work/source-backend/app/utils/spectree_config.py:1-47` shows SpecTree initialization with redirect routes

- Area: `app/utils/shutdown_coordinator.py` - Graceful shutdown
- Why: Copy shutdown coordinator from source for managing cleanup during SIGTERM/SIGINT
- Evidence: `/work/source-backend/app/utils/shutdown_coordinator.py:1-100` shows protocol and implementation with signal handlers

- Area: `app/utils/temp_file_manager.py` - Temporary file management
- Why: Copy temp file manager from source for conversion temp files
- Evidence: `/work/source-backend/app/utils/temp_file_manager.py:1-100` shows background cleanup thread with shutdown integration

- Area: `app/api/__init__.py` - Blueprint registry
- Why: Create parent `api_bp` blueprint with `/api` prefix and register `health_bp` as nested child blueprint (health_bp has prefix `/health`, resulting in final routes like `/api/health/readyz`)
- Evidence: `/work/source-backend/app/api/__init__.py:1-55` shows api_bp creation with resource blueprint registration using nested pattern
- Note: DO NOT copy the simple `/api/health` health_check() function from source (lines 9-13) - we have proper health endpoints in health_bp instead

- Area: `app/api/health.py` - Health check endpoints
- Why: Implement readyz (Pandoc/xelatex/directory checks) and healthz (static response)
- Evidence: `/work/source-backend/app/api/health.py:1-109` shows health check with database/migrations validation

- Area: `app/schemas/health_schema.py` - Health response schema
- Why: Define Pydantic response schema for health checks
- Evidence: `/work/source-backend/app/schemas/health_schema.py` (not shown but referenced in health.py imports)

- Area: `tests/conftest.py` - Test fixtures
- Why: Create pytest fixtures for app, client, container, temp directories
- Evidence: `/work/source-backend/tests/conftest.py` (not shown but standard pattern in source)

- Area: `tests/api/test_health.py` - Health endpoint tests
- Why: Test readyz and healthz endpoints with various scenarios
- Evidence: Standard testing pattern from CLAUDE.md:111-149

- Area: `.env.example` - Environment variable template
- Why: Document required configuration variables
- Evidence: `/work/source-backend/.env` pattern (standard practice)

## 3) Data Model / Contracts

- Entity / contract: Settings configuration
- Shape:
  ```python
  {
    "SECRET_KEY": "string (default: dev-secret-key-change-in-production)",
    "FLASK_ENV": "string (default: development)",
    "DEBUG": "bool (default: True)",
    "OUTPUT_DIR": "string (default: /tmp/pandoc-converter/output)",
    "TRASH_DIR": "string (default: /tmp/pandoc-converter/trash)",
    "TEMP_DIR": "string (default: /tmp/pandoc-converter/temp)",
    "MAX_UPLOAD_SIZE": "int (default: 100MB in bytes)",
    "CORS_ORIGINS": "list[string] (default: ['http://localhost:3000'])",
    "PANDOC_PATH": "string | None (default: None, use system PATH)",
    "XELATEX_PATH": "string | None (default: None, use system PATH)",
    "GRACEFUL_SHUTDOWN_TIMEOUT": "int (default: 600, in seconds)"
  }
  ```
- Refactor strategy: New configuration from scratch, no backwards compatibility needed
- Evidence: `/work/source-backend/app/config.py:28-227` shows Settings class pattern

- Entity / contract: HealthResponse schema
- Shape:
  ```json
  {
    "status": "string (alive|ready|shutting down|error)",
    "ready": "bool",
    "pandoc": {
      "available": "bool",
      "version": "string | null"
    },
    "xelatex": {
      "available": "bool",
      "version": "string | null"
    },
    "directories": {
      "output_dir": {"exists": "bool", "writable": "bool"},
      "trash_dir": {"exists": "bool", "writable": "bool"},
      "temp_dir": {"exists": "bool", "writable": "bool"}
    }
  }
  ```
- Refactor strategy: New schema, no legacy format
- Evidence: `/work/source-backend/app/api/health.py:20-73` shows health response structure

- Entity / contract: Error response format
- Shape:
  ```json
  {
    "error": "string (human-readable error message)",
    "details": "object | string (additional context)",
    "code": "string | null (error code like RECORD_NOT_FOUND)",
    "correlationId": "string | null (request correlation ID)"
  }
  ```
- Refactor strategy: Reuse source pattern exactly
- Evidence: `/work/source-backend/app/utils/error_handling.py:29-44` shows error response builder

## 4) API / Integration Surface

- Surface: GET /api/health/readyz
- Inputs: None
- Outputs: HTTP 200 with HealthResponse (ready=true) OR HTTP 503 with HealthResponse (ready=false)
- Errors: 503 if Pandoc unavailable, xelatex unavailable, directories not writable, or shutdown in progress
- Evidence: `/work/source-backend/app/api/health.py:21-61` shows readyz implementation

- Surface: GET /api/health/healthz
- Inputs: None
- Outputs: HTTP 200 with {"status": "alive", "ready": true}
- Errors: Never fails (always returns 200)
- Evidence: `/work/source-backend/app/api/health.py:64-72` shows healthz implementation

- Surface: GET /api/docs/openapi.json
- Inputs: None
- Outputs: HTTP 200 with OpenAPI 3.0 specification JSON
- Errors: None expected
- Evidence: `/work/source-backend/app/utils/spectree_config.py:14-44` shows SpecTree registration creates this endpoint

- Surface: GET /api/docs
- Inputs: None
- Outputs: HTTP 302 redirect to /api/docs/swagger/
- Errors: None
- Evidence: `/work/source-backend/app/utils/spectree_config.py:37-42` shows redirect setup

## 5) Algorithms & State Machines

- Flow: Application startup
- Steps:
  1. Load configuration from environment variables and .env files
  2. Create Flask app instance with custom App class
  3. Configure SpecTree for OpenAPI documentation with path prefix `/api`
  4. Initialize service container and wire API modules
  5. Ensure output/trash/temp directories exist (create if missing)
  6. Validate directory writability by attempting temp file write/delete in each directory
  7. Start temporary file cleanup thread
  8. Register shutdown coordinator signal handlers (SIGTERM/SIGINT)
  9. Register error handlers
  10. Register API blueprints: create parent `api_bp` with prefix `/api`, register `health_bp` (prefix `/health`) as child to `api_bp`, register `api_bp` to app (resulting in routes like `/api/health/readyz`)
  11. Return configured app ready for requests
- States / transitions: N/A (linear startup flow)
- Hotspots: Directory creation may fail due to permissions, writability validation may fail on read-only mounts, external tool detection may fail if not installed
- Evidence: `/work/source-backend/app/__init__.py:18-154` shows application factory flow

- Flow: Health check (readyz)
- Steps:
  1. Check shutdown coordinator state (is_shutting_down)
  2. If shutting down, return 503 immediately
  3. Check Pandoc availability by running `pandoc --version` (subprocess with 5s timeout, catch CalledProcessError for "not found" and TimeoutExpired for "hung")
  4. Check xelatex availability by running `xelatex --version` (subprocess with 5s timeout, catch both exception types)
  5. Check OUTPUT_DIR exists and is writable (attempt temp file write/delete)
  6. Check TRASH_DIR exists and is writable (attempt temp file write/delete)
  7. Check TEMP_DIR exists and is writable (attempt temp file write/delete)
  8. If all checks pass, return 200 with details (ready=true, status=ready, tool versions, directory status)
  9. If any check fails, return 503 with details showing which check failed and error type
- States / transitions: N/A (stateless check)
- Hotspots: Subprocess calls may hang if tools malfunction (timeout mitigates), file system checks may be slow on network mounts
- Evidence: `/work/source-backend/app/api/health.py:22-61` shows check pattern

- Flow: Error handling via decorator
- Steps:
  1. Execute wrapped endpoint function
  2. If no exception, return result normally
  3. If exception raised, catch and log with stack trace
  4. Match exception type against known business logic exceptions
  5. Build error response with appropriate status code
  6. Include correlation ID from Flask-Log-Request-ID if available
  7. Return error response to client
- States / transitions: N/A (exception-driven flow)
- Hotspots: Exception matching order matters, logging may be expensive for high-frequency errors
- Evidence: `/work/source-backend/app/utils/error_handling.py:47-207` shows decorator implementation

## 6) Derived State & Invariants

- Derived value: Directory existence and permissions
  - Source: Configuration (OUTPUT_DIR, TRASH_DIR, TEMP_DIR) and file system state
  - Writes / cleanup: Startup ensures directories exist via mkdir(parents=True, exist_ok=True), then validates writability via temp file write/delete before registering blueprints; health check re-validates writability
  - Guards: Startup raises OSError if directory creation fails or writability validation fails, preventing app from accepting requests; health check returns 503 if directories become non-writable after startup
  - Invariant: Directories must exist and be writable before app registers blueprints and accepts requests; writability validated at startup and re-validated periodically via health checks
  - Evidence: `/work/source-backend/app/__init__.py:139-144` shows directory initialization pattern

- Derived value: External tool availability
  - Source: System PATH, optional config overrides (PANDOC_PATH, XELATEX_PATH)
  - Writes / cleanup: None (read-only check)
  - Guards: Health check subprocess calls with timeout to prevent hanging
  - Invariant: Pandoc and xelatex must be available for app to report ready=true
  - Evidence: Requirement specifies readyz must check tool availability

- Derived value: Shutdown state
  - Source: Shutdown coordinator flag set by SIGTERM/SIGINT
  - Writes / cleanup: Shutdown coordinator sets flag, notifies registered callbacks, waits for waiters
  - Guards: Health check reads flag, API endpoints can check before starting long operations
  - Invariant: Once shutdown initiated, readyz returns 503 and no new work should start
  - Evidence: `/work/source-backend/app/utils/shutdown_coordinator.py:60-100` shows state management

## 7) Consistency, Atomicity & Concurrency

- Atomic requirements: Directory creation and writability validation at startup must complete successfully or app must fail to start (before registering blueprints)
- Failure handling: If directories cannot be created or are not writable, log error and raise OSError to prevent app startup; temp file write for validation uses try/finally to ensure cleanup
- Retry / idempotency: Health checks are idempotent (read-only validation), directory creation uses mkdir(parents=True, exist_ok=True) to handle pre-existing directories
- Concurrency controls: None needed at this phase (single-threaded app initialization), temp file manager uses threading.Event for cleanup thread synchronization
- Evidence: `/work/source-backend/app/utils/temp_file_manager.py:62-76` shows cleanup thread pattern

## 8) Errors & Edge Cases

- Failure: Pandoc not installed or not in PATH
- Surface: GET /api/health/readyz
- Handling: Catch subprocess.CalledProcessError, return 503 with ready=false, pandoc.available=false, version=null, include "not found" error in logs
- Guardrails: Subprocess timeout (5 seconds) prevents hanging, use argument list (never shell=True)
- Evidence: Requirement specifies readyz must check Pandoc availability

- Failure: Pandoc process hangs during version check
- Surface: GET /api/health/readyz
- Handling: Catch subprocess.TimeoutExpired, return 503 with ready=false, pandoc.available=false, version=null, include "timeout" error in logs
- Guardrails: Subprocess timeout (5 seconds), subprocess.run kills hung process
- Evidence: CLAUDE.md:260-275 specifies subprocess timeout patterns

- Failure: xelatex not installed or not in PATH
- Surface: GET /api/health/readyz
- Handling: Catch subprocess.CalledProcessError, return 503 with ready=false, xelatex.available=false, version=null
- Guardrails: Subprocess timeout (5 seconds), use argument list
- Evidence: Requirement specifies readyz must check xelatex availability

- Failure: xelatex process hangs during version check
- Surface: GET /api/health/readyz
- Handling: Catch subprocess.TimeoutExpired, return 503 with ready=false, xelatex.available=false, version=null
- Guardrails: Subprocess timeout (5 seconds)
- Evidence: CLAUDE.md:260-275 specifies subprocess timeout patterns

- Failure: Directory not writable due to permissions
- Surface: GET /api/health/readyz and app startup
- Handling: Catch PermissionError or OSError during temp file write; startup raises OSError and prevents app from running; health check returns 503 with directory writable=false
- Guardrails: Attempt temp file write/delete to verify writability (use try/finally to ensure cleanup), fail fast at startup per CLAUDE.md:200-206
- Evidence: Requirement specifies readyz must check directory permissions

- Failure: SIGTERM received during app operation
- Surface: Shutdown coordinator signal handler
- Handling: Set shutdown flag, notify registered callbacks, wait for shutdown waiters with timeout, exit process
- Guardrails: Graceful shutdown timeout (default 10 minutes per CLAUDE.md), force exit if timeout exceeded
- Evidence: `/work/source-backend/app/utils/shutdown_coordinator.py:99-100` shows signal handler

- Failure: Invalid JSON in request body
- Surface: Any API endpoint with JSON input
- Handling: Return 400 with validation error details
- Guardrails: Flask's request.get_json() raises BadRequest, error decorator catches and formats
- Evidence: `/work/source-backend/app/utils/error_handling.py:73-79` shows BadRequest handling

- Failure: Pydantic validation error in request schema
- Surface: Any API endpoint with @api.validate decorator
- Handling: Return 400 with field-level error details
- Guardrails: Pydantic raises ValidationError, error decorator catches and formats with field names
- Evidence: `/work/source-backend/app/utils/error_handling.py:80-95` shows ValidationError handling

## 9) Observability / Telemetry

- Signal: Application startup success/failure
- Type: Structured log (INFO on success, ERROR on failure)
- Trigger: During create_app execution, after initialization steps complete
- Labels / fields: None initially (can add duration, config summary later)
- Consumer: Application logs, stdout for container environments
- Evidence: `/work/source-backend/app/__init__.py:98,148-152` shows startup logging

- Signal: Health check pass/fail
- Type: Structured log (DEBUG on pass, WARNING on fail)
- Trigger: On each /api/health/readyz call
- Labels / fields: Check results (pandoc_available, xelatex_available, directories_ok)
- Consumer: Application logs for debugging readiness issues
- Evidence: Standard practice for health check observability

- Signal: Exception caught by error decorator
- Type: Structured log with stack trace (ERROR level)
- Trigger: When any exception is raised in decorated endpoint
- Labels / fields: Function name, exception type, exception message, stack trace
- Consumer: Application logs for debugging, correlation ID for tracing
- Evidence: `/work/source-backend/app/utils/error_handling.py:68` shows exception logging

- Signal: Shutdown initiated
- Type: Structured log (INFO level)
- Trigger: When SIGTERM/SIGINT received
- Labels / fields: Signal type, shutdown timeout
- Consumer: Application logs to confirm graceful shutdown started
- Evidence: `/work/source-backend/app/utils/shutdown_coordinator.py:75,102-104` shows shutdown logging

- Signal: Temporary file cleanup cycle
- Type: Structured log (DEBUG level)
- Trigger: Periodically during cleanup thread execution
- Labels / fields: Files cleaned count, errors encountered
- Consumer: Application logs for monitoring temp file accumulation
- Evidence: `/work/source-backend/app/utils/temp_file_manager.py:70,76` shows cleanup logging

## 10) Background Work & Shutdown

- Worker / job: Temporary file cleanup thread
- Trigger cadence: Continuous background thread with sleep interval (every hour)
- Responsibilities: Scan temp directory, delete files older than cleanup age threshold
- Shutdown handling: Register lifetime notification callback, set threading.Event on PREPARE_SHUTDOWN, join thread with timeout
- Evidence: `/work/source-backend/app/utils/temp_file_manager.py:62-76` shows cleanup thread lifecycle

- Worker / job: Shutdown coordinator signal handler
- Trigger cadence: Event-driven (on SIGTERM/SIGINT)
- Responsibilities: Set shutdown flag, notify lifetime callbacks (PREPARE_SHUTDOWN, SHUTDOWN), wait for shutdown waiters, exit process
- Shutdown handling: N/A (this is the shutdown mechanism itself)
- Evidence: `/work/source-backend/app/utils/shutdown_coordinator.py:77-100` shows initialization and signal handling

## 11) Security & Permissions

- Concern: File system access control
- Touchpoints: Directory creation at startup, temp file writes, health check writability tests
- Mitigation: Use configured paths only (no user input in paths at this phase), verify writability before accepting requests
- Residual risk: If container runs as root, file permissions may be too permissive (acceptable for single-user local app per product brief)
- Evidence: Product brief section 10 specifies "no auth, quotas, or rate limiting" but does mention "sanitize filenames" and "cap upload size"

- Concern: Subprocess injection
- Touchpoints: Pandoc and xelatex version checks in health endpoint
- Mitigation: Use subprocess.run with argument list (never shell=True), set timeout, use configured paths if provided
- Residual risk: Malicious PATH manipulation could execute wrong binary (acceptable in trusted container environment)
- Evidence: CLAUDE.md:260-275 specifies subprocess patterns with list arguments and timeouts

## 12) UX / UI Impact

Not applicable - this phase establishes backend infrastructure only. No user-facing features yet. Frontend will consume /api/health/readyz for readiness indication and /api/docs for API exploration in later phases.

## 13) Deterministic Test Plan

- Surface: Application factory (create_app)
- Scenarios:
  - Given default configuration, When create_app called, Then app instance created successfully with correct blueprints registered at `/api` prefix
  - Given missing directories, When create_app called, Then directories created automatically and writability validated
  - Given directory not writable (permission denied), When create_app called, Then OSError raised and app fails to start
  - Given directory parent not writable, When create_app called, Then OSError raised and app fails to start
  - Given custom settings object, When create_app called with settings parameter, Then app uses provided settings
- Fixtures / hooks: tmp_path for temporary directories, monkeypatch for environment variables and os.access to simulate permission errors
- Gaps: None
- Evidence: `/work/source-backend/app/__init__.py:18-27` shows create_app signature

- Surface: Configuration (Settings)
- Scenarios:
  - Given .env file with OUTPUT_DIR, When Settings loaded, Then OUTPUT_DIR reflects env value
  - Given no .env file, When Settings loaded, Then defaults used for all values
  - Given FLASK_ENV=testing, When Settings loaded, Then is_testing property returns True
- Fixtures / hooks: tmp_path for test .env files, monkeypatch for os.environ
- Gaps: None
- Evidence: `/work/source-backend/app/config.py:18-227` shows Settings class

- Surface: Health check GET /api/health/readyz
- Scenarios:
  - Given Pandoc available, xelatex available, directories writable, When GET /api/health/readyz, Then 200 with ready=true, tool versions populated
  - Given Pandoc not found (CalledProcessError), When GET /api/health/readyz, Then 503 with ready=false, pandoc.available=false, version=null
  - Given Pandoc times out (TimeoutExpired), When GET /api/health/readyz, Then 503 with ready=false, pandoc.available=false, error indicates timeout
  - Given xelatex not found (CalledProcessError), When GET /api/health/readyz, Then 503 with ready=false, xelatex.available=false, version=null
  - Given xelatex times out (TimeoutExpired), When GET /api/health/readyz, Then 503 with ready=false, xelatex.available=false, error indicates timeout
  - Given directory not writable, When GET /api/health/readyz, Then 503 with ready=false, directories show not writable
  - Given shutdown in progress, When GET /api/health/readyz, Then 503 with status="shutting down", ready=false
- Fixtures / hooks: Mock subprocess.run to raise CalledProcessError or TimeoutExpired, mock directory permissions via monkeypatch on temp file write, inject shutdown coordinator
- Gaps: None
- Evidence: `/work/source-backend/app/api/health.py:21-61` shows readyz logic

- Surface: Health check GET /api/health/healthz
- Scenarios:
  - Given any app state, When GET /api/health/healthz, Then always 200 with status=alive
- Fixtures / hooks: Standard client fixture
- Gaps: None
- Evidence: `/work/source-backend/app/api/health.py:64-72` shows healthz always returns 200

- Surface: Error handling decorator
- Scenarios:
  - Given endpoint raises ValidationError, When request processed, Then 400 with validation details
  - Given endpoint raises RecordNotFoundException, When request processed, Then 404 with error message
  - Given endpoint raises InvalidOperationException, When request processed, Then 409 with error message
  - Given endpoint raises generic Exception, When request processed, Then 500 with error message
- Fixtures / hooks: Mock endpoint functions that raise exceptions, inject container
- Gaps: None
- Evidence: `/work/source-backend/app/utils/error_handling.py:47-207` shows exception handling

- Surface: OpenAPI documentation
- Scenarios:
  - Given app configured, When GET /api/docs/openapi.json, Then valid OpenAPI 3.0 spec returned with correct structure
  - Given app configured, When GET /api/docs, Then redirect to /api/docs/swagger/
  - Given OpenAPI spec retrieved, When iterating paths in spec, Then all paths are callable via test client (validates spec matches actual routes)
- Fixtures / hooks: Standard client fixture, JSON validation for OpenAPI schema
- Gaps: None
- Evidence: `/work/source-backend/app/utils/spectree_config.py:14-44` shows SpecTree setup

- Surface: Shutdown coordinator
- Scenarios:
  - Given coordinator initialized, When register_lifetime_notification called, Then callback added to notification list
  - Given coordinator initialized, When SIGTERM received, Then is_shutting_down returns True
  - Given callbacks registered, When shutdown called, Then callbacks invoked with PREPARE_SHUTDOWN then SHUTDOWN
- Fixtures / hooks: ShutdownCoordinator instance, mock callbacks
- Gaps: Cannot test actual signal handlers in pytest (would require subprocess)
- Evidence: `/work/source-backend/app/utils/shutdown_coordinator.py:60-100` shows coordinator

- Surface: Temporary file manager
- Scenarios:
  - Given temp file manager, When create_temp_directory called, Then directory created with timestamp and UUID
  - Given old files in temp dir, When cleanup_old_files called with short threshold (0.001 hours for testing), Then files older than threshold deleted
  - Given cleanup thread running, When shutdown event set, Then thread stops gracefully within timeout
  - Given files younger than threshold, When cleanup_old_files called, Then files preserved (not deleted)
- Fixtures / hooks: tmp_path for temp directories, parameterize TempFileManager constructor with short cleanup_age_hours=0.001 for tests, mock shutdown coordinator, time.sleep to age files beyond threshold
- Gaps: None (using short test threshold avoids need for time mocking while validating age-based deletion logic)
- Evidence: `/work/source-backend/app/utils/temp_file_manager.py:78-100` shows temp file operations

## 14) Implementation Slices

- Slice: Core infrastructure
- Goal: Application factory, configuration, error handling operational
- Touches: `app/__init__.py`, `app/app.py`, `app/config.py`, `app/exceptions.py`, `app/utils/error_handling.py`, `app/utils/flask_error_handlers.py`, `app/utils/spectree_config.py`
- Dependencies: None (greenfield)

- Slice: Dependency injection
- Goal: Service container wired and injectable into endpoints
- Touches: `app/services/container.py`, `app/services/__init__.py`
- Dependencies: Core infrastructure must be complete

- Slice: Shutdown and lifecycle
- Goal: Graceful shutdown and temp file management working
- Touches: `app/utils/shutdown_coordinator.py`, `app/utils/temp_file_manager.py`
- Dependencies: Core infrastructure and DI container

- Slice: Health checks
- Goal: Readyz and healthz endpoints functional
- Touches: `app/api/__init__.py`, `app/api/health.py`, `app/schemas/health_schema.py`
- Dependencies: All previous slices (needs DI, shutdown coordinator)

- Slice: Testing infrastructure
- Goal: All fixtures and test utilities in place
- Touches: `tests/conftest.py`, `tests/api/test_health.py`, `tests/test_config.py`, `tests/utils/test_error_handling.py`
- Dependencies: All previous slices (tests exercise full stack)

## 15) Risks & Open Questions

- Risk: Pandoc or xelatex not available in deployment environment
- Impact: Health checks fail, app marked not ready, no conversions possible
- Mitigation: Dockerfile must install Pandoc and TeX Live, CI tests must verify versions

- Risk: Directory permissions in container environment may be incorrect
- Impact: App fails to start or health checks fail
- Mitigation: Dockerfile sets appropriate permissions, startup script creates directories with correct ownership

- Risk: Shutdown timeout too short for long conversions
- Impact: In-progress conversions interrupted, temp files not cleaned up
- Mitigation: Set graceful shutdown timeout to 10 minutes (600 seconds) as per CLAUDE.md:156-160

- Risk: SpecTree OpenAPI paths conflict with Flask route patterns
- Impact: Documentation may not match actual routes
- Mitigation: Test OpenAPI spec generation, verify all documented routes are callable

- Risk: Error decorator does not handle all exception types
- Impact: Uncaught exceptions leak stack traces to clients
- Mitigation: Catch Exception as final fallback, test with various exception types

- Question: Should health check subprocess timeouts be configurable?
- Why it matters: Different environments may have slower tool startup
- Owner / follow-up: **ANSWERED** - Use fixed 5 second timeout as default; can add HEALTH_CHECK_TIMEOUT to Settings in future if needed

- Question: Should we create directories at startup or only on first use?
- Why it matters: Startup may fail unnecessarily if directories temporarily unavailable
- Owner / follow-up: **ANSWERED** - Create and validate writability at startup per fail fast principle (CLAUDE.md:200-206); prevents app from accepting requests if directories unavailable

- Question: Should temp file cleanup run continuously or on-demand?
- Why it matters: Background thread uses resources even if no conversions happening
- Owner / follow-up: **ANSWERED** - Keep background thread pattern from source for consistency; this phase establishes infrastructure that Phase 3 will use

- Question: How should API blueprint routing be structured with `/api` prefix?
- Why it matters: Affects blueprint organization and OpenAPI path generation
- Owner / follow-up: **ANSWERED** - Use parent blueprint pattern: create `api_bp` with prefix `/api`, register `health_bp` (prefix `/health`) as child, resulting in `/api/health/readyz` routes

- Question: Should shutdown timeout be configurable?
- Why it matters: Different conversion workloads may need different graceful shutdown durations
- Owner / follow-up: **ANSWERED** - Use configurable GRACEFUL_SHUTDOWN_TIMEOUT in Settings with default 600 seconds (10 minutes) per CLAUDE.md:156-160

- Question: What exception type for directory creation failures?
- Why it matters: Affects test scenarios and error handling expectations
- Owner / follow-up: **ANSWERED** - Raise OSError (Python's standard file system error) for both directory creation and writability validation failures

## 16) Confidence

Confidence: High — Plan closely follows proven source architecture patterns with clear adaptations for file-based operations. Requirements are well-defined, no database complexity to manage, testing approach is comprehensive, and source code provides complete reference implementations for all patterns. Main uncertainty is external tool availability which health checks explicitly validate.
