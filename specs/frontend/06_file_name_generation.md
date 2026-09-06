# Phase 6: File Name Generation

## Overview

This phase implements Windows-style unique file naming on the backend. This is primarily a backend feature, but the frontend will display the generated names.

---

## 6.1 Implement Windows-Style Unique Naming

**Backend Work:**
- Base name from input source:
  - Upload: use uploaded filename (sans extension)
  - Big text box: `Markdown - DD mon YYYY`
  - Paste text/HTML: `Pasted text - DD mon YYYY`
  - Paste image: `Pasted image - DD mon YYYY`
- Final name: `<basename>.<ext>` (e.g., `document.epub`)
- If exists: append `(1)`, `(2)`, etc. before extension
- Examples: `file.epub`, `file (1).epub`, `file (2).epub`

**Frontend Consideration:**
- No frontend changes needed (handled server-side)
- Document list will show generated names

**Test Coverage:**
- Upload same file twice → `file.epub`, `file (1).epub`
- Generate from text box twice → `Markdown - 30 oct 2025.pdf`, `Markdown - 30 oct 2025 (1).pdf`
- Verify unique naming works across ePub and PDF

---

## Acceptance Criteria

- [ ] Duplicate filenames get unique suffixes
- [ ] Base names correctly derived from input source
- [ ] Naming convention works across ePub and PDF formats
- [ ] Frontend displays generated names correctly
- [ ] Playwright tests verify unique naming behavior

---

## Timeline Estimate

**1 day** (backend-focused)

---

## Notes

- This is primarily a backend implementation
- Frontend needs to test that the naming convention works correctly
- The naming format follows Windows conventions rather than Unix (spaces instead of underscores, parentheses for duplicates)
- Date format is `DD mon YYYY` (e.g., "30 oct 2025")
