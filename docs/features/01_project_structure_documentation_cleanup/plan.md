# Phase 1: Project Structure & Documentation Cleanup — Technical Plan

## 0) Research Log & Findings

**Research Areas:**
- Current documentation structure (README.md, CLAUDE.md/AGENTS.md, docs/commands/*, .claude/agents/*)
- Product brief requirements for Pandoc converter vs current Electronics Inventory content
- Template structures in planning, review, and code review command files
- Agent descriptions and their references to project context
- Architecture documentation patterns

**Key Findings:**
1. **Symlink structure**: CLAUDE.md is a symlink to AGENTS.md (line: `CLAUDE.md -> AGENTS.md`), so changes to AGENTS.md automatically reflect in CLAUDE.md
2. **Heavy database orientation**: Current docs extensively reference SQLAlchemy models, Alembic migrations, test data management, S3 storage patterns
3. **Template consistency**: All command templates (plan_feature.md, review_plan.md, code_review.md) follow similar XML-template pattern and reference database-specific concerns
4. **Agent references**: All agents reference "Electronics Inventory Backend" and database-specific validation criteria
5. **No implementation code yet**: Repository contains only documentation, no `app/` directory or `pyproject.toml` exists
6. **Architecture doc exists**: `/work/backend/docs/architecture.md` (2653 lines) provides comprehensive Flask + SQLAlchemy reference architecture

**Conflicts Identified & Resolutions:**
- **Conflict**: Product brief describes file-based Pandoc converter, but all docs describe database-driven inventory system
- **Resolution**: Systematically replace database patterns with file system patterns while preserving general Flask/Pydantic/testing structure
- **Conflict**: Command templates assume migrations and test data; Pandoc app has neither
- **Resolution**: Remove database-specific sections, replace with file system validation and temp file cleanup checks

## 1) Intent & Scope

**User intent**

Transform the inherited Electronics Inventory Backend project structure and documentation to serve as the foundation for a Pandoc document converter application. This involves updating all documentation, templates, and agent descriptions to reflect file-based storage patterns, Pandoc subprocess integration, and simplified service architecture without database dependencies.

**Prompt quotes**

From plan_summary.md:
- "Adapt the inherited project structure and documentation to match the Pandoc converter app requirements"
- "Remove all database-related patterns (SQLAlchemy, migrations, test data)"
- "Update architecture diagram to show: API → Services → File System"
- "Replace 'Electronics Inventory Backend' with 'Pandoc Converter Backend'"

From product_brief.md:
- "A tiny local web app to turn text or files into ePub or PDF via Pandoc"
- "Single output directory on the server, configurable via env var (e.g., OUTPUT_DIR)"
- "Flask service with one conversion endpoint; call Pandoc via subprocess"

**In scope**

- Update README.md to describe Pandoc converter instead of electronics inventory
- Rewrite AGENTS.md to remove database patterns and add file system + Pandoc patterns
- Clean up command templates (plan_feature.md, review_plan.md, code_review.md) to remove database validation
- Update all agent descriptions in .claude/agents/ to reference Pandoc converter context
- Update dependency list documentation in AGENTS.md (remove SQLAlchemy/Alembic, add python-magic)
- Note: docs/architecture.md will be deleted once base setup is complete (inherited inventory doc, not needed for Pandoc converter)

**Out of scope**

- Creating actual pyproject.toml file (deferred to Phase 2: Basic Flask Application Setup)
- Implementing any Python code
- Creating file system utilities or Pandoc integration code
- Frontend documentation updates (separate frontend repository)
- Docker/deployment configuration updates

**Assumptions / constraints**

- Documentation changes must be complete and internally consistent before code implementation begins
- All XML template tags in command files must remain intact (templates are instructions for LLMs)
- Existing doc structure (docs/commands/, docs/features/, .claude/) should be preserved
- Product brief at docs/product_brief.md is canonical and should not be modified
- Architecture patterns (dependency injection, Flask blueprints, Pydantic schemas) remain valid even without database
- **Confirmed**: docs/architecture.md will be deleted once base setup is complete (inherited from Electronics Inventory project)
- **Confirmed**: Prometheus metrics infrastructure should be retained and documented for the Pandoc converter
- **Confirmed**: Graceful shutdown patterns should be retained for background tasks (trash cleanup, temp file cleanup)

## 2) Affected Areas & File Map (with repository evidence)

- Area: /work/backend/README.md
- Why: Replace Electronics Inventory content with Pandoc converter overview
- Evidence: README.md:1-193 — "Electronics Inventory Backend", "hobby electronics parts inventory system", references to "4-character unique part IDs", SQLAlchemy models, PostgreSQL, S3 storage, Alembic migrations

- Area: /work/backend/AGENTS.md (via symlink CLAUDE.md)
- Why: Remove database patterns (models, migrations, BaseService with db session), add file system patterns, Pandoc subprocess handling, temp file cleanup
- Evidence: AGENTS.md:1-523 — "Electronics Inventory project", sections on "Model Layer", "Database Patterns", "S3 Storage Consistency", "Test Data Management", "Database Initialization & Type Sync", "Graceful Shutdown Integration", "Prometheus Metrics Infrastructure"

- Area: /work/backend/docs/commands/plan_feature.md
- Why: Remove database-specific sections (Data Model with DB tables, migrations, test data), add file system validation
- Evidence: plan_feature.md:90-102 — Data Model template references "DB tables/columns", "migrations/test data/DI wiring/storage updates"; plan_feature.md:253-262 — Test plan template mentions "migrations/test data"

- Area: /work/backend/docs/commands/review_plan.md
- Why: Remove database validation requirements, S3 blob checks, migration verification
- Evidence: review_plan.md:6-12 — References "Electronics Inventory Backend Development Guidelines"; review_plan.md:143-146 — "Focus on invariants: ensure filtering... doesn't corrupt inventory state, leave hanging migrations, or orphan S3 blobs/test data"

- Area: /work/backend/docs/commands/code_review.md
- Why: Remove model/migration checks, S3 validation, test data drift detection
- Evidence: code_review.md:111-117 — Adversarial sweep checks "Migrations/test data: schema drift, missing Alembic revision, dataset not updated"; code_review.md:173-179 — "Migrations & seed data: every schema change needs Alembic revision and updated app/data/test_data/"

- Area: /work/backend/.claude/agents/plan-writer.md
- Why: Update backend planning considerations to remove database concerns, add file system patterns
- Evidence: plan-writer.md:46-55 — "Data Model: SQLAlchemy models with relationships, constraints, migrations", "Database: Migration strategy, test data updates, transaction management"

- Area: /work/backend/.claude/agents/plan-reviewer.md
- Why: Update backend review focus to remove database-specific checks
- Evidence: plan-reviewer.md:39-47 — "Data Model: Are SQLAlchemy relationships, constraints, and migrations properly considered?", "Database Concerns: Are migrations, test data updates, and session management addressed?"

- Area: /work/backend/.claude/agents/code-writer.md
- Why: Update implementation principles to remove database workflow, add file system patterns
- Evidence: code-writer.md:6-7 — References "SQLAlchemy", code-writer.md:36-44 — "Models: SQLAlchemy with typed annotations", "Database Changes: Create Alembic migrations", "Update test data files in app/data/test_data/"

- Area: /work/backend/.claude/agents/code-reviewer.md
- Why: Update review focus areas to remove database validation
- Evidence: code-reviewer.md:6 — "Electronics Inventory Backend project", code-reviewer.md:61-68 — "Database: Check transaction boundaries, proper session usage, flush/commit patterns, relationship configurations", "Migrations: Verify Alembic migrations exist"

- Area: /work/backend/.claude/agent-descriptions.md
- Why: No changes needed - contains only meta-instructions about not replicating documentation
- Evidence: agent-descriptions.md:1-44 — Pure agent definition metadata, no project-specific content

- Area: /work/backend/docs/architecture.md
- Why: Will be deleted once base setup is complete (inherited from Electronics Inventory project, not applicable to Pandoc converter)
- Evidence: architecture.md:1-2653 — Comprehensive Flask + SQLAlchemy reference spanning 2653 lines, heavily database-focused

## 3) Data Model / Contracts

**Note**: This phase deals only with documentation updates. No actual data models or API contracts are being implemented.

- Entity / contract: Documentation references to "Data Model"
- Shape: Change from "SQLAlchemy models with relationships, constraints, migrations" to "File system entities (documents, temp files, trash folder) with naming conventions and cleanup policies"
- Refactor strategy: Global find/replace across doc files where "Data Model" sections should describe file structures instead of database tables
- Evidence: plan_feature.md:90-102, AGENTS.md:74-86, code-writer.md:36

- Entity / contract: Documentation references to "Persistence"
- Shape: Change from "database writes, migrations, test data" to "file system writes, temp file cleanup, trash expiry"
- Refactor strategy: Replace "persistence" language to mean "durable file storage" rather than "database records"
- Evidence: review_plan.md:73-83, code_review.md:111-117

- Entity / contract: Documentation references to "Test fixtures"
- Shape: Change from "database fixtures, session fixtures, test data JSON files" to "temp directory fixtures, mock Pandoc fixtures, file cleanup fixtures"
- Refactor strategy: Update test documentation to reflect pytest fixtures that provide temp directories and mock subprocess calls
- Evidence: plan_feature.md:249-262, AGENTS.md:119-168

## 4) API / Integration Surface

**Note**: This phase updates documentation only; no actual APIs are implemented.

- Surface: Documentation of API layer patterns
- Inputs: Current docs describe endpoints with database-backed services (part_service, inventory_service)
- Outputs: Updated docs should describe endpoints with file-based services (conversion_service, document_service)
- Errors: Error handling philosophy remains (fail-fast, typed exceptions), but remove references to transaction rollback
- Evidence: AGENTS.md:27-49 shows API pattern with @inject decorator; examples reference database services

- Surface: Documentation of integration points (external tools)
- Inputs: Current docs mention S3 storage integration, database connection
- Outputs: Updated docs should mention Pandoc subprocess integration, libmagic type detection, file system operations
- Errors: Add subprocess failure modes, temp file cleanup failures, disk space constraints
- Evidence: product_brief.md:108-122 describes Pandoc integration; AGENTS.md:229-233 shows S3 patterns to replace

## 5) Algorithms & State Machines (step-by-step)

**Note**: Documentation-level description of what the docs should describe, not implementation.

- Flow: Document conversion workflow (as documented in updated guides)
- Steps:
  1. Receive upload/paste/text via API endpoint
  2. Write input to temp file (or use directly if already a file)
  3. Detect file type with libmagic if no extension
  4. Invoke Pandoc subprocess with appropriate flags
  5. Write output to OUTPUT_DIR with Windows-style unique naming
  6. Stream output to client
  7. Clean up temp files
- States / transitions: None (synchronous request/response pattern)
- Hotspots: Subprocess execution time (seconds), temp file cleanup on failure paths
- Evidence: product_brief.md:104-122 describes conversion logic; AGENTS.md:235-244 shows current workflow for database-driven features

- Flow: Document deletion with undo (as documented in updated guides)
- Steps:
  1. Move file to trash folder
  2. Record expiry timestamp (current time + 60s)
  3. Return expiry info to client
  4. Background worker (or on-access check) purges expired files
  5. If undo requested within window, move file back
- States / transitions: File states: active → trash (with expiry) → deleted OR trash → active (undo)
- Hotspots: Background cleanup scheduling, race conditions on undo
- Evidence: product_brief.md:35 describes undo mechanism; AGENTS.md:384-437 shows graceful shutdown patterns for background work

- Flow: Temp file cleanup (as documented in updated guides)
- Steps:
  1. Create temp file for input processing
  2. Track temp file handle or path
  3. On success or failure, ensure temp file is removed
  4. Use context managers (with statement) or try/finally blocks
- States / transitions: Temp file lifecycle: created → used → deleted
- Hotspots: Orphaned temp files on crash/error, disk space exhaustion
- Evidence: No current guidance; needs to be added to AGENTS.md

## 6) Derived State & Invariants (stacked bullets)

- Derived value: Windows-style unique filename
  - Source: Base filename from user input (upload name, or "Markdown - DD mon YYYY"), OUTPUT_DIR directory scan for conflicts
  - Writes / cleanup: Write output file with (1), (2)... suffix if name exists; no cleanup needed (files stay until user deletes)
  - Guards: File system race condition check (rare in single-user app), output directory must exist and be writable
  - Invariant: No two files in OUTPUT_DIR have identical names at rest (may have transient duplicates during atomic rename)
  - Evidence: product_brief.md:56-65 describes naming scheme; doc updates must explain this as a file system invariant

- Derived value: File modification time as creation timestamp
  - Source: File system mtime at write time represents document creation moment
  - Writes / cleanup: Set mtime when writing output file; used for sorting in GET /documents
  - Guards: File system must support mtime; no manual mtime updates after creation
  - Invariant: Sorting by mtime descending yields newest-first order matching user expectation
  - Evidence: product_brief.md:67-69 describes mtime sorting; doc updates must explain as derived sort key

- Derived value: Trash expiry timestamp
  - Source: Current time + 60 seconds when file moved to trash
  - Writes / cleanup: Triggers permanent file deletion after 60s unless undo called
  - Guards: System clock must be monotonic (use time.perf_counter or time.time appropriately); background task must run
  - Invariant: Files in trash are either (1) within expiry window and restorable, or (2) past expiry and purged
  - Evidence: product_brief.md:100-102 describes 60s undo window; doc updates must explain expiry mechanism

## 7) Consistency, Transactions & Concurrency

**Note**: File-based system has different consistency model than database transactions.

- Transaction scope: File system operations (write, rename, delete) are atomic at OS level; no multi-step transactions
- Atomic requirements: Output file write should use temp file + atomic rename to avoid partial writes; trash move should be atomic
- Retry / idempotency: Conversion requests are idempotent if output naming is deterministic (same input → same output name); undo is idempotent within expiry window
- Ordering / concurrency controls: Single-user app assumes no concurrency; OUTPUT_DIR operations are serial per request; file system provides basic locking
- Evidence: product_brief.md:133-137 states "No job queue or concurrency controls (assume light, sporadic use)"; doc updates must clarify file system atomicity patterns

## 8) Errors & Edge Cases

- Failure: Pandoc subprocess fails (unsupported input format, corrupted file, Pandoc crash)
- Surface: POST /convert endpoint
- Handling: Catch subprocess error, return 400 or 500 with error message from Pandoc stderr, clean up temp files
- Guardrails: Validate input type before calling Pandoc, limit input file size, timeout on subprocess
- Evidence: product_brief.md:151 mentions "Testing: happy-path conversions"; doc updates must add error case guidance

- Failure: Output directory not writable (permissions, disk full)
- Surface: POST /convert endpoint, on startup
- Handling: Check OUTPUT_DIR on startup (fail fast if missing/unwritable), return 500 if write fails during conversion
- Guardrails: Startup validation, disk space check before conversion (optional), clear error message to user
- Evidence: product_brief.md:52-54 defines OUTPUT_DIR; doc updates must add directory validation

- Failure: File not found in trash during undo
- Surface: POST /documents/undo endpoint
- Handling: Return 404 if file not in trash or already purged
- Guardrails: Check expiry timestamp before attempting restore
- Evidence: product_brief.md:102 states "if already purged or not found, return 404"; doc updates must clarify trash lifecycle

- Failure: Temp file orphaned on crash or exception
- Surface: All conversion flows
- Handling: Use context managers (with statement) or try/finally to ensure cleanup; periodic cleanup task for old temp files
- Guardrails: Temp file age threshold (e.g., delete temp files older than 1 hour), clear temp file naming pattern
- Evidence: No current guidance; doc updates must add temp file cleanup section to AGENTS.md

- Failure: Filename sanitization bypass (path traversal, absolute paths)
- Surface: POST /convert with user-provided filename
- Handling: Strip path components, reject ".." segments, reject absolute paths, only use basename
- Guardrails: Filename validation function, refuse dangerous characters
- Evidence: product_brief.md:133-137 states "sanitize filenames (strip paths), refuse absolute paths and .. segments"; doc updates must emphasize security

## 9) Observability / Telemetry

**Note**: Prometheus metrics infrastructure will be retained (user confirmed). Update docs to replace inventory-specific metrics with conversion-specific metrics.

- Signal: conversion_requests_total
- Type: Counter
- Trigger: Increment on each POST /convert request (label: format=epub|pdf, status=success|failure)
- Labels / fields: format (epub/pdf), status (success/failure/error), content_type (markdown/html/image/file)
- Consumer: Prometheus dashboard showing conversion volume and success rate
- Evidence: AGENTS.md:256-288 describes MetricsService pattern; doc updates must replace inventory metrics with conversion metrics

- Signal: conversion_duration_seconds
- Type: Histogram
- Trigger: Record duration of Pandoc subprocess execution
- Labels / fields: format (epub/pdf), content_type
- Consumer: Grafana dashboard showing conversion latency distribution
- Evidence: AGENTS.md:273-280 shows histogram example; doc updates must use time.perf_counter for subprocess timing

- Signal: documents_total
- Type: Gauge
- Trigger: Update on GET /documents response (count of files in OUTPUT_DIR)
- Labels / fields: None (simple count)
- Consumer: Dashboard showing storage usage trend
- Evidence: AGENTS.md:282-288 shows gauge for inventory counts; doc updates must replace with document counts

- Signal: trash_files_total
- Type: Gauge
- Trigger: Update when files moved to/from trash
- Labels / fields: None
- Consumer: Dashboard showing undo usage patterns
- Evidence: New metric; doc updates must add to metrics guidance

- Signal: temp_file_cleanup_failures_total
- Type: Counter
- Trigger: Increment when temp file cleanup fails
- Labels / fields: reason (permission_denied, file_not_found)
- Consumer: Alert on cleanup failures indicating file system issues
- Evidence: New metric; doc updates must add to metrics guidance

## 10) Background Work & Shutdown

- Worker / job: Trash cleanup background task
- Trigger cadence: Periodic (e.g., every 10 seconds) or on-access check during GET /documents
- Responsibilities: Scan trash folder, delete files past 60s expiry, log deletions
- Shutdown handling: Register with ShutdownCoordinator, finish current cleanup cycle, no new scans during shutdown
- Evidence: product_brief.md:100-102 describes 60s purge; AGENTS.md:384-437 shows shutdown coordinator pattern to retain

- Worker / job: Temp file cleanup background task (optional, can be inline)
- Trigger cadence: Periodic (e.g., every 5 minutes) or inline with try/finally
- Responsibilities: Delete orphaned temp files older than threshold (e.g., 1 hour)
- Shutdown handling: If background task, register with ShutdownCoordinator; prefer inline cleanup
- Evidence: No current guidance; doc updates must add temp file cleanup pattern

**Note**: Graceful shutdown infrastructure (ShutdownCoordinator) will be retained (user confirmed). It's needed for trash cleanup and temp file cleanup background tasks.

## 11) Security & Permissions (if applicable)

- Concern: Filename injection (path traversal, absolute paths)
- Touchpoints: POST /convert endpoint receiving user-provided filenames
- Mitigation: Strip path components, reject ".." and "/", only use basename, validate against allowed characters
- Residual risk: User can still provide unusual Unicode characters; rely on OS file system to reject invalid names
- Evidence: product_brief.md:133-137 states "sanitize filenames (strip paths), refuse absolute paths and .. segments"; doc updates must emphasize this

- Concern: Subprocess injection via Pandoc arguments
- Touchpoints: Conversion service building Pandoc command line
- Mitigation: Use subprocess with argument list (not shell=True), never interpolate user input into shell commands, only pass file paths
- Residual risk: Pandoc itself may have vulnerabilities; keep Pandoc version updated
- Evidence: product_brief.md:151 mentions Pandoc invocation; doc updates must add subprocess security guidance

- Concern: Disk exhaustion (large uploads or many conversions)
- Touchpoints: POST /convert, OUTPUT_DIR storage
- Mitigation: Cap upload size via web server config (product_brief.md:133-137), periodic cleanup or quota (out of scope for Phase 1)
- Residual risk: Single-user app assumes trust; no quota enforcement planned
- Evidence: product_brief.md:133-137 mentions "cap upload size via web server"; doc updates should note this

## 12) UX / UI Impact (if applicable)

**Note**: This phase is backend documentation only; no UI changes. Document what UI patterns backend docs should reference.

- Entry point: Documentation should reference single-screen UI (not implemented in backend)
- Change: Remove references to multi-page inventory UI, replace with single-screen converter UI
- User interaction: Docs should describe upload/paste/type → convert → download flow
- Dependencies: Frontend (separate repo) will consume backend APIs; backend docs should describe API contracts
- Evidence: product_brief.md:71-76 describes UI layout; backend docs should reference this as context

## 13) Deterministic Test Plan (new/changed behavior only)

**Note**: No code is being implemented; this describes what test guidance the updated docs should provide.

- Surface: Updated documentation test guidance
- Scenarios:
  - Given docs describe conversion service, When developer reads docs, Then they understand Pandoc subprocess pattern
  - Given docs describe temp file cleanup, When developer reads docs, Then they know to use try/finally or context managers
  - Given docs describe file system validation, When developer reads docs, Then they understand filename sanitization requirements
- Fixtures / hooks: Updated docs should describe temp directory fixtures, mock subprocess fixtures, file system test utilities
- Gaps: No gaps; this phase only updates documentation
- Evidence: AGENTS.md:119-168 describes test requirements; update to reflect file-based testing

- Surface: Test plan template in plan_feature.md
- Scenarios:
  - Given template describes test coverage, When planner fills it out, Then they include Pandoc subprocess tests
  - Given template describes fixtures, When planner fills it out, Then they mention temp directory cleanup
- Fixtures / hooks: Template should prompt for file system fixtures instead of database fixtures
- Gaps: None
- Evidence: plan_feature.md:244-262 describes test plan template section

## 14) Implementation Slices (only if large)

- Slice: Update core project documentation (README.md, AGENTS.md)
- Goal: Establish new project identity and high-level patterns
- Touches: README.md (full rewrite), AGENTS.md (major sections rewritten)
- Dependencies: None; can be done first

- Slice: Update command templates (plan_feature.md, review_plan.md, code_review.md)
- Goal: Remove database validation, add file system validation prompts
- Touches: All three command templates in docs/commands/
- Dependencies: Should be done after core docs to maintain consistency

- Slice: Update agent descriptions
- Goal: Align agent prompts with new project context
- Touches: All .md files in .claude/agents/
- Dependencies: Should be done after command templates to reference updated templates

- Slice: Delete architecture.md (deferred)
- Goal: Remove inherited Electronics Inventory architecture documentation
- Touches: docs/architecture.md (deletion only)
- Dependencies: Will be deleted once base setup is complete; not part of Phase 1 core work

## 15) Risks & Open Questions

- Risk: Inconsistent updates leave mixed database/file-system language in docs
- Impact: Developers confused about architecture, implement wrong patterns
- Mitigation: Comprehensive grep for database terms (SQLAlchemy, Alembic, migration, models/, test_data/, BaseService) after updates; cross-check all files

- Risk: XML template tags in command files get corrupted during edits
- Impact: Plan/review templates malfunction, agents produce malformed output
- Mitigation: Avoid editing template tag syntax; only change content between tags; validate template structure after edits

- Risk: Agent descriptions reference non-existent or outdated sections in command templates
- Impact: Agents fail to follow updated templates, produce incorrect plans/reviews
- Mitigation: Update agents after command templates; ensure agent descriptions reference correct section names

- Risk: Over-simplification loses valuable patterns (dependency injection, error handling, testing)
- Impact: Developers lack guidance for non-database aspects of Flask app
- Mitigation: Preserve and adapt patterns that apply to any Flask app (DI, schemas, API layer, testing); only remove database-specific patterns

- Risk: Metrics and shutdown patterns might seem excessive for "simple" app
- Impact: Developers might question or remove valuable observability and cleanup infrastructure
- Mitigation: **Confirmed with user**: retain Prometheus metrics and graceful shutdown patterns; they provide value even for single-user apps with background tasks

## 16) Confidence (one line)

Confidence: High — Documentation-only phase with clear source (product brief) and target (file-based Pandoc app); no code dependencies; comprehensive research of all affected files completed; risks are mechanical (grep/replace consistency) rather than conceptual.
