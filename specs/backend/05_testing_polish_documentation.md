# Phase 5: Testing, Polish & Documentation Finalization

**Goal:** Ensure comprehensive test coverage, clean up documentation, and verify all acceptance criteria.

## 5.1 Integration Tests

**Files:**
- `tests/test_integration.py`

**Test scenarios:**
- Full workflow: text → convert → store → list → download → delete → undo
- Full workflow: upload file → convert → store → list
- Edge case: multiple conversions with same base name (uniqueness)
- Edge case: delete and undo race condition
- Edge case: trash expiry enforcement

## 5.2 Acceptance Criteria Validation

From product brief §11, verify:
- ✅ Upload works (multipart file handling)
- ✅ Paste text/HTML/image works (request body handling)
- ✅ Editor content works (text field)
- ✅ Conversion shows appropriate feedback (API response)
- ✅ Files download immediately and appear in list
- ✅ List shows filename, icon (from ext)
- ✅ Deletion moves to trash with 60s expiry
- ✅ Undo works within window
- ✅ Sorting by mtime descending
- ✅ Windows-style unique naming

## 5.3 OpenAPI Documentation Review

**Verify:**
- All endpoints documented with examples
- Request/response schemas complete
- Error responses documented (400, 404, 500)
- Multipart form handling documented
- File streaming behavior documented

## 5.4 Error Handling Review

**Ensure coverage:**
- Pandoc not found → clear error message
- xelatex not found → clear error message
- Invalid file type → ValidationException
- Conversion failure → ConversionFailedException
- File not found → FileNotFoundException
- Path traversal attempt → InvalidOperationException
- Disk space issues → appropriate error

## 5.5 Security Review

**Checklist:**
- ✅ Filename sanitization (no path traversal)
- ✅ Upload size limits enforced
- ✅ No remote URL fetching
- ✅ Temp file cleanup (prevent disk filling)
- ✅ CORS properly configured
- ✅ Error messages don't leak system paths

## 5.6 Performance Testing

**Basic checks:**
- Small file conversion (<1s)
- Large file handling (reasonable timeout)
- Multiple simultaneous conversions (no locking issues)
- Memory cleanup after conversion
- Temp file cleanup verified

## 5.7 Documentation Finalization

**Complete:**
- Update README.md with final API documentation
- Document environment variables required
- Document Pandoc/xelatex installation requirements
- Add example curl commands for each endpoint
- Document error codes and troubleshooting

**Delete:**
- `docs/architecture.md` (no longer relevant)
