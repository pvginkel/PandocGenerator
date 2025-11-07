# Plan Updates Summary

This document summarizes the changes made to the plan in response to the plan review.

## Issues Addressed

### 1. ✅ API Routing Pattern Clarified

**Original Issue:** Ambiguity about how `/api` prefix is applied (nested blueprints vs individual prefixes)

**Resolution:**
- Updated `app/api/__init__.py` description to specify parent blueprint pattern
- Added step 10 in startup algorithm clarifying exact registration: `api_bp` with prefix `/api` → `health_bp` (prefix `/health`) registered as child → results in `/api/health/readyz`
- Specified SpecTree configuration with path prefix `/api`

**Changed Sections:** 2 (File Map), 5 (Algorithms - Application startup)

---

### 2. ✅ Directory Writability Validation at Startup

**Original Issue:** Directories created at startup but writability only checked in health endpoint, creating window where permissions could change

**Resolution:**
- Added step 6 in startup algorithm: "Validate directory writability by attempting temp file write/delete in each directory"
- Updated derived state invariant to specify writability validated at startup AND re-validated in health checks
- Added consistency section detail: "temp file write for validation uses try/finally to ensure cleanup"
- Updated error handling: startup raises OSError if not writable, preventing app from accepting requests

**Changed Sections:** 5 (Algorithms - Application startup), 6 (Derived State), 7 (Consistency), 8 (Errors), 13 (Test Plan)

---

### 3. ✅ Subprocess Error Handling Separated

**Original Issue:** Health checks mentioned timeout but didn't distinguish CalledProcessError vs TimeoutExpired

**Resolution:**
- Updated health check algorithm steps 3-4 to explicitly catch both exception types with distinct error messages
- Added separate error cases in section 8:
  - "Pandoc not found" (CalledProcessError)
  - "Pandoc hung" (TimeoutExpired)
  - Same for xelatex
- Updated test scenarios to include both exception types:
  - "Given Pandoc not found (CalledProcessError)"
  - "Given Pandoc times out (TimeoutExpired)"

**Changed Sections:** 5 (Algorithms - Health check), 8 (Errors), 13 (Test Plan)

---

### 4. ✅ Directory Creation Failure Test Coverage

**Original Issue:** Plan covered successful directory creation but not failure scenarios

**Resolution:**
- Added test scenarios for application factory:
  - "Given directory not writable (permission denied), When create_app called, Then OSError raised"
  - "Given directory parent not writable, When create_app called, Then OSError raised"
- Updated fixtures to include "monkeypatch for os.access to simulate permission errors"

**Changed Sections:** 13 (Test Plan - Application factory)

---

### 5. ✅ Temp File Cleanup Test Strategy

**Original Issue:** No strategy for testing age-based deletion without long waits or time mocking

**Resolution:**
- Specified parameterized TempFileManager with short cleanup_age_hours=0.001 for tests
- Added scenario: "Given files younger than threshold, When cleanup_old_files called, Then files preserved"
- Updated fixtures: "parameterize TempFileManager constructor with short cleanup_age_hours=0.001 for tests, time.sleep to age files beyond threshold"
- Added gap closure: "using short test threshold avoids need for time mocking while validating age-based deletion logic"

**Changed Sections:** 13 (Test Plan - Temporary file manager)

---

### 6. ✅ OpenAPI Path Validation Test

**Original Issue:** Risk identified but no test scenario validating spec paths match callable routes

**Resolution:**
- Added test scenario: "Given OpenAPI spec retrieved, When iterating paths in spec, Then all paths are callable via test client (validates spec matches actual routes)"
- Updated fixtures: "JSON validation for OpenAPI schema"

**Changed Sections:** 13 (Test Plan - OpenAPI documentation)

---

### 7. ✅ Open Questions Answered

**Original Questions from Review:**
1. How is the `/api` prefix applied?
2. Should both subprocess exceptions be handled separately?
3. What's the integration point for TempFileManager if conversions are out of scope?
4. Should shutdown timeout be configurable?
5. What exception type for directory creation failures?

**Resolutions:**
- All questions moved to section 15 (Risks & Open Questions) with **ANSWERED** prefix
- API prefix: Parent blueprint pattern specified
- Subprocess exceptions: Both CalledProcessError and TimeoutExpired handled separately
- TempFileManager: Infrastructure established in this phase, used by Phase 3
- Shutdown timeout: Configurable via GRACEFUL_SHUTDOWN_TIMEOUT in Settings (default 600s)
- Directory failures: OSError raised for both creation and writability failures

**Changed Sections:** 3 (Data Model - Settings), 15 (Risks & Open Questions)

---

## Summary of Plan Changes

**Sections Modified:**
- Section 2: File Map (API blueprint clarification)
- Section 3: Data Model (added GRACEFUL_SHUTDOWN_TIMEOUT setting)
- Section 5: Algorithms (startup writability validation, health check subprocess errors, blueprint registration)
- Section 6: Derived State (directory invariant with startup validation)
- Section 7: Consistency (directory writability failure handling)
- Section 8: Errors (separate Pandoc/xelatex error cases for CalledProcessError vs TimeoutExpired)
- Section 13: Test Plan (directory failure scenarios, subprocess exception tests, OpenAPI validation, temp cleanup strategy)
- Section 15: Open Questions (answered all questions from review)

**Test Coverage Additions:**
- 2 new app factory test scenarios (permission failures)
- 4 new health check test scenarios (separate subprocess exception types)
- 1 new OpenAPI test scenario (path validation)
- 2 new temp file manager scenarios (age threshold validation)

**Confidence Level:** High - all GO-WITH-CONDITIONS items addressed with concrete specifications

---

## Remaining for Implementation

The plan is now ready for implementation with all ambiguities resolved:

1. ✅ API routing pattern explicitly specified
2. ✅ Directory validation at startup detailed
3. ✅ Subprocess error handling separated and tested
4. ✅ Test strategies defined for all edge cases
5. ✅ All open questions answered

**Next Step:** Begin implementation following the 5 slices defined in section 14.
