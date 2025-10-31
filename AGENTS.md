# Development Guidelines - Pandoc Converter Backend

This document defines the code architecture, patterns, and testing requirements for the Pandoc Converter project. Follow these guidelines to ensure consistency and maintainability.

## Project Architecture

This Flask backend implements a **Pandoc document converter** as described in `docs/product_brief.md`. The architecture follows a layered pattern with clear separation of concerns:

```
app/
├── api/          # HTTP endpoints and request handling
├── services/     # Business logic layer
├── schemas/      # Pydantic request/response schemas
└── utils/        # Shared utilities and error handling
```

## Sandbox Environment

- Backend and frontend worktrees are bind-mounted into `/work` inside the container.
- Each repository's `.git` directory is mapped read-only, so staging or committing must happen outside the sandbox.
- The container includes the standard project toolchain; request Dockerfile updates if more tooling is needed.
- With Git safeguarded externally, no additional safety guardrails are enforced beyond the project's own guidelines.

## Code Organization Patterns

### 1. API Layer (`app/api/`)

API endpoints handle HTTP concerns only - no business logic.

**Pattern:**
- Each resource gets its own module (e.g., `convert.py`, `documents.py`)
- Use Flask blueprints with URL prefixes
- Validate requests with Pydantic schemas via `@api.validate`
- Delegate all business logic to service classes
- Handle errors with `@handle_api_errors` decorator
- Return data using response schemas

**Example structure:**
```python
@convert_bp.route("", methods=["POST"])
@api.validate(json=ConvertRequestSchema, resp=SpectreeResponse(HTTP_200=ConvertResponseSchema))
@handle_api_errors
@inject
def convert(conversion_service=Provide[ServiceContainer.conversion_service]):
    data = ConvertRequestSchema.model_validate(request.get_json())
    result = conversion_service.convert(**data.model_dump())
    return ConvertResponseSchema.model_validate(result).model_dump(), 200
```

### 2. Service Layer (`app/services/`)

Services contain all business logic and file system operations using instance-based dependency injection.

**Requirements:**
- Services are instance-based classes
- Return Python objects or file paths, not dicts (unless the result is truly a dict)
- Raise typed exceptions (`RecordNotFoundException`, `InvalidOperationException`)
- No HTTP-specific code (no Flask imports)
- Services can depend on other services via dependency injection
- Handle subprocess calls (e.g., Pandoc) with proper error handling and timeouts

**Example pattern:**
```python
class ConversionService:
    def __init__(self, metrics_service: MetricsService):
        self.metrics_service = metrics_service

    def convert(self, input_path: str, output_format: str) -> str:
        # Validation and business logic here
        start = time.perf_counter()

        try:
            output_path = self._run_pandoc(input_path, output_format)
            duration = time.perf_counter() - start
            self.metrics_service.record_conversion_duration(output_format, duration)
            return output_path
        except subprocess.CalledProcessError as e:
            raise InvalidOperationException(f"Pandoc conversion failed: {e.stderr}")
```

### 3. Schema Layer (`app/schemas/`)

Pydantic schemas for request/response validation.

**Naming conventions:**
- `*RequestSchema` - Request payloads
- `*ResponseSchema` - Full API responses
- `*ListSchema` - Lightweight listings

**Requirements:**
- Use `Field()` with descriptions and examples
- Set `model_config = ConfigDict(from_attributes=True)` when building from objects
- Use `@computed_field` for calculated properties
- Include proper type hints and optional fields

## File Placement Rules

### New Features
When implementing new features:

1. **Services** - Business logic in `app/services/`
2. **Schemas** - Request/response validation in `app/schemas/`
3. **API endpoints** - HTTP layer in `app/api/`

### Utilities
- Error handling: `app/utils/error_handling.py`
- File system helpers: `app/utils/filesystem.py`
- Subprocess helpers: `app/utils/subprocess.py`
- Configuration: `app/config.py`

## Testing Requirements (Definition of Done)

**Every piece of code must have comprehensive tests.** No feature is complete without tests.

### Test Organization
- Tests mirror the `app/` structure in `tests/`
- Test files named `test_{module_name}.py`
- Test classes named `TestServiceName` or `TestApiEndpoint`

### Service Testing
**Required test coverage for services:**
- ✅ All public methods
- ✅ Success paths with various input combinations
- ✅ Error conditions and exception handling
- ✅ Edge cases (empty data, boundary conditions)
- ✅ Subprocess failures and timeout scenarios

**Example service test structure:**
```python
class TestConversionService:
    def test_convert_markdown_to_epub(self, app: Flask, container: ServiceContainer, tmp_path: Path):
        # Get service instance from container
        service = container.conversion_service()
        input_file = tmp_path / "test.md"
        input_file.write_text("# Hello World")

        result = service.convert(str(input_file), "epub")
        assert Path(result).exists()
        assert result.endswith(".epub")

    def test_convert_invalid_format(self, app: Flask, container: ServiceContainer, tmp_path: Path):
        # Test error handling
        service = container.conversion_service()
        input_file = tmp_path / "test.txt"
        input_file.write_text("test")

        with pytest.raises(InvalidOperationException):
            service.convert(str(input_file), "invalid_format")
```

### API Testing
**Required test coverage for APIs:**
- ✅ All HTTP endpoints and methods
- ✅ Request validation (invalid payloads, missing fields)
- ✅ Response format validation
- ✅ HTTP status codes
- ✅ Error responses

### File System Testing
- ✅ Temp file cleanup (verify temp files are removed after operations)
- ✅ Output directory operations (verify files are written to correct location)
- ✅ Trash folder operations (verify soft-delete and undo mechanics)
- ✅ Filename conflict resolution (verify Windows-style unique naming)

### Readability Comments
- Add short "guidepost" comments in non-trivial functions to outline the flow or highlight invariants.
- Keep existing explanatory comments unless they are clearly wrong; prefer updating over deleting.
- Focus on intent-level commentary (why/what) rather than narrating obvious statements (how).

## Code Quality Standards

### Linting and Formatting
Before committing, run:
```bash
poetry run ruff check .      # Linting
poetry run mypy .           # Type checking
poetry run pytest          # Full test suite
```

### Type Hints
- Use type hints for all function parameters and return types

### Time Measurements
- **NEVER use `time.time()` for measuring durations or relative time**
- Always use `time.perf_counter()` for duration measurements and performance timing
- `time.time()` is only appropriate for absolute timestamps (e.g., logging when something occurred)
- Example:
  ```python
  # WRONG - time.time() can be affected by system clock adjustments
  start = time.time()
  do_work()
  duration = time.time() - start

  # CORRECT - perf_counter() is monotonic and precise
  start = time.perf_counter()
  do_work()
  duration = time.perf_counter() - start
  ```

### Error Handling Philosophy
- **Fail fast and fail often** - Don't swallow exceptions or hide errors from users
- Use custom exceptions from `app.exceptions`
- Include context in error messages
- Let `@handle_api_errors` convert exceptions to HTTP responses
- **Avoid defensive try/catch blocks** that silently continue on errors
- If an operation fails, the user should know about it immediately

## File System Patterns

### Atomic File Writes
- Use temp file + atomic rename pattern to avoid partial writes
- Write to temp file, then use `os.replace()` for atomic rename
- Example:
  ```python
  temp_path = output_dir / f".tmp_{uuid.uuid4()}"
  temp_path.write_bytes(data)
  final_path = output_dir / filename
  os.replace(temp_path, final_path)  # Atomic on POSIX systems
  ```

### Temp File Cleanup
- Always clean up temporary files, even on error paths
- Use context managers or try/finally blocks
- Example:
  ```python
  temp_file = None
  try:
      temp_file = tempfile.NamedTemporaryFile(delete=False)
      # Use temp_file...
  finally:
      if temp_file and Path(temp_file.name).exists():
          Path(temp_file.name).unlink()
  ```

### Filename Sanitization
- **CRITICAL**: Sanitize all user-provided filenames to prevent path traversal
- Strip directory components, reject ".." segments, reject absolute paths
- Only use the basename of any user input
- Example:
  ```python
  def sanitize_filename(filename: str) -> str:
      # Get basename only (strip paths)
      base = os.path.basename(filename)
      # Reject dangerous patterns
      if ".." in base or base.startswith("/"):
          raise InvalidOperationException("Invalid filename")
      return base
  ```

### Windows-Style Unique Naming
- If a filename already exists, append (1), (2), etc. before the extension
- Example: `document.epub` → `document (1).epub` → `document (2).epub`
- Implement as a helper function in `app/utils/filesystem.py`

### File Sorting by Modification Time
- Use `os.path.getmtime()` to get file modification timestamps
- Sort descending (newest first) for document listings
- Set mtime at file creation time to represent document generation moment

## Subprocess Patterns

### Pandoc Invocation
- **CRITICAL**: Never use `shell=True` - always pass arguments as a list
- Use `subprocess.run()` with `check=True` and `capture_output=True`
- Set reasonable timeouts to prevent hanging conversions
- Example:
  ```python
  result = subprocess.run(
      ["pandoc", input_path, "-o", output_path, "--pdf-engine=xelatex"],
      check=True,
      capture_output=True,
      text=True,
      timeout=60  # 60 second timeout
  )
  ```

### Error Handling
- Catch `subprocess.CalledProcessError` for Pandoc failures
- Include stderr output in error messages for debugging
- Catch `subprocess.TimeoutExpired` for hung conversions
- Clean up temp files even when subprocess fails

### Type Detection with libmagic
- Use `python-magic` library for file type detection
- Detect type for extensionless files before conversion
- Example:
  ```python
  import magic

  mime = magic.from_file(file_path, mime=True)
  if mime == "text/html":
      input_format = "html"
  elif mime == "text/markdown":
      input_format = "markdown"
  ```

## Development Workflow

1. **Plan** - Understand requirements from `docs/product_brief.md`
2. **Service** - Implement business logic with comprehensive error handling
3. **Test services** - Write thorough service tests first
4. **Schemas** - Define request/response validation schemas
5. **API** - Create HTTP endpoints that delegate to services
6. **Test APIs** - Validate HTTP behavior and response formats
7. **Lint/Type check** - Ensure code quality standards
8. **Integration test** - Verify end-to-end functionality

## Key Project Concepts

Reference `docs/product_brief.md` for domain understanding:

- **Inputs**: Upload files, paste clipboard content (text/HTML/images), or type in editor
- **Outputs**: ePub or PDF documents generated via Pandoc
- **Type detection**: Automatic format detection using libmagic
- **File storage**: Single OUTPUT_DIR with Windows-style unique naming
- **Deletion with undo**: 60-second recovery window via trash folder
- **Sorting**: Documents sorted by modification time (newest first)

## Prometheus Metrics Infrastructure

The application includes a comprehensive Prometheus metrics system for operational monitoring:

### Available Metrics Infrastructure
- **MetricsService** (`app/services/metrics_service.py`) - Central service for managing all metrics
- **`/metrics` endpoint** - Prometheus scraping endpoint via `app/api/metrics.py`
- **Background metric updates** - Automatic collection of conversion and system metrics

### Using Metrics in New Features
When implementing features that need operational visibility:

1. **Add metrics to MetricsService** - Define new Prometheus metrics (Gauges, Counters, Histograms)
2. **Update metrics in business logic** - Call `metrics_service` methods when events occur
3. **Use appropriate metric types**:
   - `Gauge` - Current state values (active conversions, document count)
   - `Counter` - Cumulative totals (conversions completed, errors)
   - `Histogram` - Duration measurements (conversion latency, Pandoc execution time)

**Example pattern:**
```python
# In service method
start = time.perf_counter()
# Do conversion...
duration = time.perf_counter() - start
self.metrics_service.record_conversion_duration(output_format, duration)
self.metrics_service.increment_counter("conversions_total", labels={"format": output_format, "status": "success"})
```

**Expected metrics include:**
- Conversion statistics (total conversions, success/failure rates by format)
- Document storage (total documents, storage size, trash count)
- Performance tracking (conversion duration, Pandoc execution time)
- System metrics (HTTP requests, response times, exceptions)

## Dependencies

- **Flask** - Web framework
- **Pydantic** - Request/response validation
- **SpectTree** - OpenAPI documentation generation
- **python-magic** - File type detection via libmagic
- **pytest** - Testing framework
- **dependency-injector** - Dependency injection container
- **prometheus-flask-exporter** - Prometheus metrics integration
- **External tools**: Pandoc 3.x, XeLaTeX (TeX Live), libmagic

Focus on creating well-tested, maintainable code that follows these established patterns. The goal is a reliable document conversion service that handles edge cases gracefully and provides excellent observability.

## Dependency Injection

### Service Container

The project uses `dependency-injector` to manage service dependencies through a centralized container (`app/services/container.py`):

```python
class ServiceContainer(containers.DeclarativeContainer):
    # Configuration providers
    config = providers.Configuration()

    # Service providers
    metrics_service = providers.Singleton(MetricsService)
    conversion_service = providers.Factory(
        ConversionService,
        metrics_service=metrics_service
    )
    document_service = providers.Factory(
        DocumentService,
        metrics_service=metrics_service
    )
```

### Service Dependencies

Services that depend on other services receive them via constructor injection:

```python
class ConversionService:
    def __init__(self, metrics_service: MetricsService):
        self.metrics_service = metrics_service
```

### API Injection

API endpoints use the `@inject` decorator to receive services:

```python
from dependency_injector.wiring import Provide, inject
from app.services.container import ServiceContainer

@inject
def convert(conversion_service=Provide[ServiceContainer.conversion_service]):
    # Use injected service instance
    return conversion_service.convert(...)
```

### Container Wiring

The service container is wired to API modules in the application factory (`app/__init__.py`):

```python
# Initialize service container
container = ServiceContainer()
container.wire(modules=[
    'app.api.convert', 'app.api.documents', 'app.api.metrics'
])
```

## Graceful Shutdown Integration

Services with background threads or long-running operations must integrate with the graceful shutdown coordinator to ensure clean shutdowns.

### When to Integrate

Services need shutdown integration if they:
- Run background threads (trash cleanup, temp file cleanup, metrics updates)
- Have long-running operations that should complete before shutdown
- Need to stop accepting new requests during shutdown

### Integration Patterns

**Constructor pattern:**
```python
def __init__(self, shutdown_coordinator: ShutdownCoordinatorProtocol, ...):
    self.shutdown_coordinator = shutdown_coordinator
    # Register for notifications and/or waiters
```

**Two registration types:**

1. **Lifetime notifications** (immediate, non-blocking):
   ```python
   shutdown_coordinator.register_lifetime_notification(self._on_lifetime_event)

   def _on_lifetime_event(self, event: LifetimeEvent) -> None:
       match event:
           case LifetimeEvent.PREPARE_SHUTDOWN:
               # Stop accepting new work, set shutdown flags
           case LifetimeEvent.SHUTDOWN:
               # Final cleanup
   ```

2. **Shutdown waiters** (block shutdown until complete):
   ```python
   shutdown_coordinator.register_shutdown_waiter("ServiceName", self._wait_for_completion)

   def _wait_for_completion(self, timeout: float) -> bool:
       # Wait for operations to complete within timeout
       # Return True if ready, False if timeout
   ```

### Examples

- **TrashCleanupService**: Uses both notification (stop background thread) and waiter (finish current cleanup cycle)
- **MetricsService**: Uses only notification (stop background thread, record shutdown metrics)
- **TempFileManager**: Uses only notification (stop cleanup thread, final cleanup pass)

### Testing

- Use `StubShutdownCoordinator` for unit tests (dependency injection only)
- Use `TestShutdownCoordinator` for integration tests (simulates shutdown behavior)
- Both available in `tests.testing_utils`

## Command Templates

The repository includes command templates for specific development workflows:

- When writing a product brief: @docs/commands/create_brief.md
- When planning a new feature: @docs/commands/plan_feature.md
- When reviewing a plan: @docs/commands/review_plan.md
- When doing code review: @docs/commands/code_review.md
- When planning or implementing a new feature, reference the product brief at @docs/product_brief.md

Use these files when the user asks you to perform the applicable action.
