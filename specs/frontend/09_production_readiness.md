# Phase 9: Production Readiness

## Overview

This phase prepares the application for production deployment with performance optimization, security hardening, and final quality assurance.

---

## 9.1 Performance Optimization

**Deliverables:**
- Code splitting (if needed)
- Lazy loading for CodeMirror (large library)
- Optimize bundle size
- Lighthouse audit (aim for 90+ scores)

**Optimizations:**
- Lazy load CodeMirror on first use
- Tree-shake unused dependencies
- Minimize Tailwind CSS output

---

## 9.2 Build & Deployment

**Deliverables:**
- Production build configuration
- Environment variable handling for production
- Docker support (optional, handled externally per brief)
- Build verification script

**Build Steps:**
1. `pnpm generate:api:build` - Use cached OpenAPI spec
2. `pnpm generate:routes` - Generate route tree
3. `pnpm check` - Type check and lint
4. `vite build` - Production build
5. `pnpm verify:build` - Verify build artifacts

**Test Coverage:**
- Production build completes without errors
- Preview mode works correctly
- Environment variables applied correctly

---

## 9.3 Security Hardening

**Deliverables:**
- File upload size limits enforced
- Filename sanitization (strip paths, refuse `..` segments)
- Content Security Policy headers
- Rate limiting considerations (noted in brief as out of scope, but document)

**Security Notes:**
- No remote URL fetching (per brief)
- All uploads sanitized server-side
- No code execution vulnerabilities

---

## 9.4 Final QA & Handoff

**Deliverables:**
- Manual QA pass on all features
- Cross-browser testing (Chrome, Firefox, Safari)
- Performance benchmarks
- Deployment guide

**QA Checklist:**
- [ ] Upload works for all file types
- [ ] Paste works for text, HTML, images
- [ ] Drag & drop smooth and functional
- [ ] Editor syntax highlighting works
- [ ] ePub generation works
- [ ] PDF generation works
- [ ] Document list displays and updates
- [ ] Download works
- [ ] Copy URL works
- [ ] Delete with Undo works
- [ ] All errors handled gracefully
- [ ] Mobile experience smooth
- [ ] Keyboard navigation works
- [ ] Playwright suite green

---

## Acceptance Criteria

- [ ] Production build optimized and verified
- [ ] Security hardening complete
- [ ] Cross-browser testing complete
- [ ] Performance meets targets
- [ ] Deployment guide written
- [ ] Final QA sign-off

---

## Timeline Estimate

**2-3 days**

---

## Dependencies & Prerequisites

### Backend API Requirements

The backend must implement:
- `POST /convert` with multipart support
- `GET /documents` with sorting
- `GET /documents/{name}` for downloads
- `DELETE /documents/{name}` for trash
- `POST /documents/undo` for restore
- OpenAPI specification at `/api/docs/openapi.json`

### External Dependencies

- **Pandoc ≥ 3.x** on backend server
- **xelatex** (TeX Live minimal) for PDF generation
- **libmagic + python-magic** for file type detection
- **Node.js 18+** and **pnpm** for frontend
- **Playwright browsers** for testing

---

## Success Metrics

### Functional Requirements
- [ ] All three input methods work (upload, paste, editor)
- [ ] Both output formats work (ePub, PDF)
- [ ] Document list displays with sorting
- [ ] Delete with 15s undo works
- [ ] Copy URL to clipboard works
- [ ] Windows-style unique naming implemented

### Quality Requirements
- [ ] TypeScript strict mode passes
- [ ] All Playwright tests green
- [ ] No console errors in production build
- [ ] Mobile-responsive design verified
- [ ] Keyboard navigation complete
- [ ] Lighthouse score 90+ (performance, accessibility, best practices)

### Documentation Requirements
- [ ] All contributor docs updated to converter domain
- [ ] Test documentation complete with examples
- [ ] README reflects final feature set
- [ ] No references to Electronics Inventory remain

---

## Notes

- This is the final polish phase before launch
- Focus on production-grade quality and performance
- Document any known limitations or future enhancements
- Ensure deployment instructions are clear and complete
