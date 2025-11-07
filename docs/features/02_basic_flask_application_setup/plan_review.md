# Plan Review: Phase 2 - Basic Flask Application Setup

## 1) Summary & Decision

**Readiness**

The plan demonstrates solid grounding in the source architecture and provides comprehensive coverage of the Flask application setup phase. The research log shows thorough investigation of source patterns, and the plan correctly identifies database removal as the primary adaptation challenge. Test coverage is well-specified across all surfaces, observability is considered, and shutdown coordination is properly integrated. However, several critical gaps exist: missing test coverage for directory creation failures, ambiguity around API prefix routing patterns, incomplete error handling for subprocess timeouts in health checks, and missing validation of temp file cleanup integration with conversion workflows. The plan is implementation-ready with conditions addressing these gaps.

**Decision**

`GO-WITH-CONDITIONS` — Plan is thorough and well-researched with excellent source architecture alignment, but requires clarification on API routing patterns, explicit test scenarios for directory creation failures, and concrete subprocess timeout handling in health checks before implementation begins.

## 2) Conformance & Fit (with evidence)

**Conformance to refs**

- `docs/product_brief.md` — Pass — `plan:47-50` — Correctly excludes conversion logic, document management, and metrics from this phase scope
- `docs/product_brief.md` — Pass — `plan:207-232` — API routing with `/api` prefix matches requirement "All routes must start with /api"
- `CLAUDE.md:23-47` — Pass — `plan:85-148` — Follows layered architecture pattern (API → Service), proper separation of concerns
- `CLAUDE.md:100-173` — Pass — `plan:418-490` — Comprehensive deterministic test plan with Given/When/Then scenarios, fixtures identified
- `CLAUDE.md:175-206` — Pass — `plan:310-347` — Error handling philosophy aligned ("fail fast and fail often"), custom exceptions defined
- `CLAUDE.md:260-275` — Pass — `plan:252-264,409-411` — Subprocess patterns correctly specify argument lists, timeouts, error capture
- `docs/commands/plan_feature.md` — Pass — `plan:0-554` — All required sections present with proper templates filled

**Fit with codebase**

- `app/services/container.py` — `plan:95-104` — Assumes removal of `ContextLocalSingleton` for `db_session` and replacement with simpler providers; plan states "convert to simpler Factory/Singleton providers without database" which aligns with file-based operations
- `app/utils/error_handling.py` — `plan:105-108,454-463` — Proposes removing database rollback logic (lines 58-65 in source) which correctly eliminates `db_session.info['needs_rollback']` pattern; error decorator test scenarios validate this change
- `app/api/health.py` — `plan:129-132,209-214` — Replaces database connectivity checks (source lines 36-61) with Pandoc/xelatex/directory checks; plan specifies subprocess calls with timeout but doesn't detail CalledProcessError vs TimeoutExpired handling
- `app/api/__init__.py` — `plan:125-128` — Gap: Plan states "create main API blueprint with `/api` prefix" but source shows separate health_bp registration at `/health` (source line 18); unclear if health endpoints should be `/api/health/readyz` or `/health/readyz` then prefixed globally
- `app/utils/temp_file_manager.py` — `plan:121-124,386-392` — Plan correctly identifies reuse of cleanup thread pattern from source, but doesn't specify integration point with conversion temp files (source uses temp directories for AI analysis; this project needs temp files for Pandoc input/output)

## 3) Open Questions & Ambiguities

- Question: How is the `/api` prefix applied to all routes - global blueprint prefix or individual blueprint registration?
- Why it matters: Affects whether `health_bp` is defined with `url_prefix="/health"` and then registered under `/api`, or defined with `url_prefix="/api/health"` directly; impacts blueprint organization pattern
- Needed answer: Explicit routing configuration showing how `api_bp` relates to `health_bp` and whether nested blueprints or prefix composition is used

- Question: Should health check subprocess calls handle both CalledProcessError and TimeoutExpired separately?
- Why it matters: Different error messages and logging for "Pandoc not found" vs "Pandoc hung" improve debuggability; plan mentions timeout but doesn't show both exception types in error handling
- Needed answer: Confirm both exception types are caught in readyz implementation with distinct error responses

- Question: What is the integration point between TempFileManager and conversion workflows if conversions are out of scope?
- Why it matters: If temp file manager cleanup thread runs but no code creates temp files yet, it's untestable dead code; plan should clarify if this is deferred or if health checks use temp files for writability validation
- Needed answer: Specify whether health checks write temp files to validate directories, making TempFileManager immediately testable, or defer cleanup thread to Phase 3

- Question: Should graceful shutdown timeout be configurable via Settings or hardcoded?
- Why it matters: Plan mentions "10 minutes (600 seconds) as per CLAUDE.md:156-160" but source shows `graceful_shutdown_timeout` as constructor parameter, implying configuration; affects Settings schema
- Needed answer: Confirm GRACEFUL_SHUTDOWN_TIMEOUT in Settings or default constant in ShutdownCoordinator

- Question: Are directory creation failures at startup logged and raised, or does app attempt to continue?
- Why it matters: Plan states "startup fails if cannot create" but doesn't specify exception type or logging; affects error handling test scenarios
- Needed answer: Define specific exception type for directory creation failure (likely OSError or custom StartupException) and confirm app.run() never called on failure

## 4) Deterministic Backend Coverage (new/changed behavior only)

- Behavior: Application factory directory creation at startup
- Scenarios:
  - Given OUTPUT_DIR does not exist, When create_app called, Then directory created with parents (`tests/test_app_factory.py::test_creates_missing_directories`)
  - Given TRASH_DIR cannot be created (permission denied), When create_app called, Then app startup fails with OSError (`tests/test_app_factory.py::test_startup_fails_on_permission_error`)
  - Given TEMP_DIR already exists, When create_app called, Then no error raised (`tests/test_app_factory.py::test_existing_directories_ok`)
- Instrumentation: Startup success/failure logs (plan:352-355)
- File system operations: Directory creation with `mkdir(parents=True, exist_ok=True)`, permission error handling, no temp file cleanup or writes at this phase
- Gaps: Plan section 13 (lines 418-426) covers successful directory creation but does not specify failure scenarios; need explicit test for permission denied, parent directory not writable, and disk full
- Evidence: `plan:284-286,304-306,419-426`

- Behavior: Health check subprocess calls for Pandoc/xelatex availability
- Scenarios:
  - Given Pandoc installed, When GET /api/health/readyz, Then subprocess.run succeeds and version captured (`tests/api/test_health.py::test_readyz_pandoc_available`)
  - Given Pandoc not found, When GET /api/health/readyz, Then CalledProcessError caught, 503 returned (`tests/api/test_health.py::test_readyz_pandoc_not_found`)
  - Given Pandoc hangs, When GET /api/health/readyz, Then TimeoutExpired raised after 5s, 503 returned (`tests/api/test_health.py::test_readyz_pandoc_timeout`)
- Instrumentation: Health check pass/fail logs (plan:358-362)
- File system operations: None for subprocess checks; directory writability may use temp file write/delete pattern
- Gaps: Plan specifies subprocess timeout (line 315) but test plan (lines 439-446) only mentions "Mock subprocess.run for tool checks" without distinguishing CalledProcessError vs TimeoutExpired scenarios
- Evidence: `plan:252-264,312-321,439-446`

- Behavior: Temporary file cleanup thread lifecycle
- Scenarios:
  - Given TempFileManager started, When shutdown event set, Then cleanup thread stops within 5s (`tests/utils/test_temp_file_manager.py::test_cleanup_thread_stops_on_shutdown`)
  - Given old files in TEMP_DIR, When cleanup_old_files called, Then files older than threshold deleted (`tests/utils/test_temp_file_manager.py::test_cleanup_old_files`)
- Instrumentation: Cleanup cycle logs (plan:378-383)
- File system operations: Temp directory scan, file deletion based on mtime, thread synchronization via threading.Event
- Gaps: Plan correctly specifies cleanup thread tests (lines 482-489) but doesn't explain how to validate cleanup_age_hours threshold without mocking time or using short test values
- Evidence: `plan:386-392,482-489`

- Behavior: Error decorator without database rollback
- Scenarios:
  - Given endpoint raises RecordNotFoundException, When request processed, Then 400 returned without db_session access (`tests/utils/test_error_handling.py::test_record_not_found_no_rollback`)
  - Given endpoint raises generic Exception, When request processed, Then 500 returned without db_session.info access (`tests/utils/test_error_handling.py::test_generic_exception_no_db`)
- Instrumentation: Exception logging with stack trace (plan:366-369)
- File system operations: None (error handling only)
- Gaps: None; test scenarios (lines 454-463) correctly validate exception handling
- Evidence: `plan:105-108,268-277,454-463`

- Behavior: Shutdown coordinator signal handling and waiter coordination
- Scenarios:
  - Given coordinator initialized, When shutdown() called, Then is_shutting_down returns True (`tests/utils/test_shutdown_coordinator.py::test_shutdown_sets_flag`)
  - Given lifetime notification registered, When shutdown() called, Then callback invoked with PREPARE_SHUTDOWN, SHUTDOWN, AFTER_SHUTDOWN events (`tests/utils/test_shutdown_coordinator.py::test_lifetime_notifications`)
  - Given shutdown waiter registered, When shutdown() called, Then waiter called with timeout and completion awaited (`tests/utils/test_shutdown_coordinator.py::test_shutdown_waiter_blocks`)
- Instrumentation: Shutdown initiation logs, waiter completion logs (plan:372-376)
- File system operations: None (lifecycle coordination only)
- Gaps: Plan notes "Cannot test actual signal handlers in pytest (would require subprocess)" at line 479; acceptable gap with rationale
- Evidence: `plan:295-301,473-480`

## 5) Adversarial Sweep (must find ≥3 credible issues or declare why none exist)

**Major — Directory creation assumes permissions without validation before app starts accepting requests**

**Evidence:** `plan:284-286,304-306` — "Ensure output/trash/temp directories exist (create if missing)" during startup, then "If directories cannot be created, log error and raise exception to prevent app startup"

**Why it matters:** The plan specifies directory creation at startup but the health check (readyz) validates writability via temp file writes (plan:257-261). If directories are created at startup but become read-only between startup and first health check (e.g., external process changes permissions, mount becomes read-only), health checks will fail but app is already running. This violates the invariant "Directories must exist and be writable before app accepts requests" (plan:285).

**Fix suggestion:** Add explicit writability validation immediately after directory creation in startup flow (before registering blueprints). Attempt temp file write in each directory during `create_app`, not just during health checks. Health checks then re-validate rather than validate for first time.

**Confidence:** High

---

**Major — Health check subprocess timeout handling incomplete for both error types**

**Evidence:** `plan:252-264,315-321,439-446` — "Check Pandoc availability by running `pandoc --version` (subprocess with timeout)" and "Subprocess timeout (5 seconds) prevents hanging, catch CalledProcessError and TimeoutExpired" but test scenarios only mention "Mock subprocess.run for tool checks" without distinguishing exception types

**Why it matters:** `subprocess.run` with `timeout=5` raises `TimeoutExpired` if process hangs, and `CalledProcessError` if process exits non-zero. The plan mentions both in error handling section (line 316) but test plan (line 444) only mentions mocking subprocess.run generically. Without explicit test scenarios for timeout vs not-found, the implementation may only catch one exception type, causing uncaught exceptions to leak 500 errors instead of 503.

**Fix suggestion:** Add explicit test scenarios in section 13: "Given Pandoc times out, When GET /api/health/readyz, Then TimeoutExpired caught and 503 returned with timeout error" and "Given Pandoc exits non-zero, When GET /api/health/readyz, Then CalledProcessError caught and 503 returned with version check error". Update error handling section to show try/except with both exception types.

**Confidence:** High

---

**Major — API blueprint registration pattern ambiguous between nested blueprints and global prefix**

**Evidence:** `plan:125-128,207-214` — "Create main API blueprint with `/api` prefix and register health blueprint" but also "GET /api/health/readyz" and source shows `health_bp = Blueprint("health", __name__, url_prefix="/health")` (source-backend/app/api/health.py:18)

**Why it matters:** Two possible implementations: (1) global `api_bp` with prefix `/api` registers `health_bp` with prefix `/health`, resulting in `/api/health/readyz`, or (2) `health_bp` defined with prefix `/api/health` and registered directly on app. The source uses pattern (1) with global prefix, but plan doesn't specify which pattern to follow. Wrong choice breaks routing tests and OpenAPI path generation.

**Fix suggestion:** Clarify in section 2 (File Map) and section 4 (API Surface) whether `app/api/__init__.py` creates a parent `api_bp` blueprint that all other blueprints register to, or whether each blueprint includes `/api` in its own prefix. Specify exact Flask registration calls (e.g., `api_bp.register_blueprint(health_bp)` vs `app.register_blueprint(health_bp)`).

**Confidence:** High

---

**Major — Temp file cleanup age threshold untestable without time mocking**

**Evidence:** `plan:386-392,482-489` — "Continuous background thread with sleep interval (every hour)" and "Given old files in temp dir, When cleanup_old_files called, Then files older than threshold deleted" but cleanup_age_hours is configured (plan:47 mentions source uses hours), requiring files to age naturally or time mocking

**Why it matters:** Test scenario "test_cleanup_old_files" at plan:485 requires creating files older than `cleanup_age_hours` threshold to validate deletion logic. Without mocking `datetime.now()` or using very short test-only thresholds (e.g., 0.001 hours = 3.6 seconds), tests must either sleep for hours (impractical) or won't actually validate age-based deletion (just validate directory scan).

**Fix suggestion:** Update test plan to specify either (1) parameterize TempFileManager with short cleanup_age_hours for tests (e.g., 0.001), or (2) use pytest-mock to mock `datetime.now()` and fake file timestamps. Add this detail to fixtures/hooks in test plan section 13.

**Confidence:** Medium — testable with standard patterns but plan should be explicit

---

**Minor — OpenAPI path validation deferred without concrete test scenario**

**Evidence:** `plan:533-534` — "Risk: SpecTree OpenAPI paths conflict with Flask route patterns" with mitigation "Test OpenAPI spec generation, verify all documented routes are callable" but test plan (lines 466-471) only validates "/api/docs/openapi.json returns valid spec" without route callability check

**Why it matters:** If SpecTree generates paths like `/health/readyz` but actual routes are `/api/health/readyz` due to blueprint prefix composition, OpenAPI spec will be wrong. Plan identifies this risk but doesn't translate it into a test scenario that validates spec paths match callable routes.

**Fix suggestion:** Add test scenario to section 13: "Given app configured with SpecTree, When GET /api/docs/openapi.json, Then all paths in spec are callable via test client GET/POST". This ensures OpenAPI spec reflects actual routing.

**Confidence:** Medium

---

**Checks attempted:**
- File system race conditions on directory creation (startup thread safety)
- Subprocess shell injection via PATH manipulation (subprocess.run with list arguments prevents this)
- Orphaned temp files from cleanup thread shutdown (plan correctly uses threading.Event and join)
- Error decorator database session access after removal (correctly removed per plan)
- Signal handler reentrancy (ShutdownCoordinator uses RLock correctly per source)
- Health check denial-of-service via slow subprocess (timeout mitigates)

**Evidence:** `plan:302-308,386-392,409-411`

**Why the plan holds:** The plan correctly identifies and mitigates most file system and subprocess risks by following source patterns (shutdown coordination with locks, temp cleanup with threading.Event, subprocess timeouts and argument lists). The identified issues are primarily test coverage gaps and ambiguities in API routing, not fundamental design flaws.

## 6) Derived-Value & Persistence Invariants (stacked entries)

- Derived value: Directory existence and writability
  - Source dataset: Configuration values (OUTPUT_DIR, TRASH_DIR, TEMP_DIR) from Settings, file system state checked via os.access or temp file write
  - Write / cleanup triggered: Startup creates directories with mkdir(parents=True, exist_ok=True), health check validates writability via temp file write/delete
  - Guards: Startup raises exception if cannot create (plan:305), health check returns 503 if not writable (plan:326)
  - Invariant: All three directories (OUTPUT_DIR, TRASH_DIR, TEMP_DIR) must exist and be writable before app reports ready=true; writability must persist across lifetime
  - Evidence: `plan:284-286,305-306,324-327`

- Derived value: External tool availability (Pandoc, xelatex)
  - Source dataset: System PATH or configured PANDOC_PATH/XELATEX_PATH, subprocess execution results
  - Write / cleanup triggered: None (read-only check via subprocess.run --version)
  - Guards: Subprocess timeout (5 seconds per plan:315) prevents hanging, CalledProcessError and TimeoutExpired caught (plan:316)
  - Invariant: Both Pandoc and xelatex must execute successfully with --version flag for app to report ready=true; failure of either tool returns 503
  - Evidence: `plan:252-264,288-293,312-321`

- Derived value: Shutdown state propagation
  - Source dataset: ShutdownCoordinator._shutting_down flag set by signal handler or drain endpoint
  - Write / cleanup triggered: Shutdown flag triggers lifetime notifications (PREPARE_SHUTDOWN, SHUTDOWN, AFTER_SHUTDOWN), waiter blocking, temp file cleanup thread stop
  - Guards: RLock protects _shutting_down flag writes (source shutdown_coordinator.py:71,107), is_shutting_down() provides thread-safe read access
  - Invariant: Once _shutting_down=True, readyz returns 503 (plan:333), no new conversions should start (deferred to Phase 3), cleanup threads must stop within timeout
  - Evidence: `plan:295-301,332-334,386-392`

- Derived value: Temp file cleanup age threshold
  - Source dataset: Configuration cleanup_age_hours, file system mtime from stat(), current time from datetime.now()
  - Write / cleanup triggered: Cleanup thread scans TEMP_DIR every hour, deletes directories where created_time < (now - cleanup_age_hours)
  - Guards: Cleanup thread uses threading.Event with wait(interval) to allow graceful stop (source temp_file_manager.py:142), shutil.rmtree wrapped in try/except to prevent single failure from stopping cleanup
  - Invariant: Temp directories older than cleanup_age_hours are eventually deleted (within one cleanup interval); cleanup must not delete files younger than threshold
  - Evidence: `plan:386-392,98-105 in source temp_file_manager.py`

> All entries represent read-heavy derived values (directory checks, tool checks, shutdown state reads) or guarded cleanup operations (temp file deletion with exception handling, shutdown coordination with locks). No filtered views drive persistent writes without guards at this phase.

## 7) Risks & Mitigations (top 3)

- Risk: Pandoc or xelatex not available in deployment environment causes all health checks to fail, preventing pod from becoming ready in Kubernetes
- Mitigation: Dockerfile must install Pandoc 3.x and TeX Live with xelatex, CI tests must verify tool versions before deployment, add startup log showing detected tool versions for debugging
- Evidence: `plan:520-522`

- Risk: API routing pattern mismatch between blueprint registration and OpenAPI spec generation breaks documentation accuracy
- Mitigation: Clarify blueprint nesting strategy (parent api_bp vs individual prefixes), add integration test validating all OpenAPI paths are callable, test both Swagger UI rendering and direct spec JSON accuracy
- Evidence: `plan:533-534,125-128,207-232` (see Adversarial Sweep Major finding #3)

- Risk: Directory writability can change between startup validation and health check execution, allowing app to run but report not ready
- Mitigation: Perform writability validation (temp file write/delete) immediately after directory creation in startup flow, not just in health checks; health checks then re-validate as ongoing monitoring
- Evidence: `plan:284-286,324-327` (see Adversarial Sweep Major finding #1)

## 8) Confidence

Confidence: Medium — Plan demonstrates thorough research and excellent alignment with source architecture patterns, but API routing ambiguity and missing test coverage for directory failures introduce implementation uncertainty; addressing the GO-WITH-CONDITIONS items (clarify routing pattern, add permission failure tests, separate subprocess exception handling) would raise confidence to High.
