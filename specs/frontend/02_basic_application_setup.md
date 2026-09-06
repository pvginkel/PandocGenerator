# Phase 2: Basic Application Setup

## Overview

This phase establishes the foundational React application structure, build tooling, API client generation, core UI components, test mode infrastructure, and Playwright configuration. At the end of this phase, you should have a working React app that can be built and tested.

---

## 2.1 Initialize React Application Structure

**Deliverables:**
- Set up `src/` directory structure
- Create root layout in `src/routes/__root.tsx`
- Create home route in `src/routes/index.tsx`
- Set up `src/main.tsx` with providers
- Configure test mode infrastructure

**Directory structure:**
```
src/
├── components/
│   ├── layout/          # App shell (minimal, single screen)
│   ├── ui/              # Reusable UI primitives (Button, Toast, Spinner)
│   ├── converter/       # Conversion controls (Upload, Editor, Generate buttons)
│   └── document-list/   # Document list with delete/copy actions
├── hooks/               # Domain hooks (useDocuments, useConversion)
├── lib/
│   ├── api/
│   │   ├── generated/   # Auto-generated from OpenAPI
│   │   └── api-error.ts
│   ├── test/            # Test instrumentation
│   ├── config/          # Test mode detection
│   └── utils/           # Utilities (cn, date formatting, etc.)
├── contexts/
│   └── toast-context.tsx
├── routes/
│   ├── __root.tsx       # Root layout with providers
│   └── index.tsx        # Single-screen converter UI
└── types/
    └── test-events.ts
```

---

## 2.2 Configure Build Tooling

**Deliverables:**
- Configure `vite.config.ts` with backend proxy
- Set up `tsconfig.json` (app, node, playwright)
- Configure `eslint.config.js`
- Set up `tailwind.config.js` and `postcss.config.js`
- Create `tsr.config.json` for TanStack Router

**Notes:**
- Backend will run on port 5001 (dev) and 5101 (test)
- Frontend runs on port 3001 (dev) and 3101 (test)
- Proxy `/api/*` requests to backend

---

## 2.3 Set Up API Client Generation

**Deliverables:**
- Create `scripts/generate-api.js`
- Create `scripts/fetch-openapi.js`
- Add `generate:api` and `generate:api:build` scripts to `package.json`
- Set up OpenAPI cache directory

**API Endpoints (from product brief):**
- `POST /convert` - Convert text/file to ePub/PDF
- `GET /documents` - List stored documents
- `GET /documents/{name}` - Download a document
- `DELETE /documents/{name}` - Delete a document (move to trash)
- `POST /documents/undo` - Restore from trash

---

## 2.4 Create Core UI Components

**Deliverables:**
- `src/components/ui/button.tsx` - Button with variants
- `src/components/ui/toast.tsx` - Toast notifications using Radix UI
- `src/components/ui/spinner.tsx` - Loading spinner
- `src/contexts/toast-context.tsx` - Toast provider

**Notes:**
- Use Radix UI primitives (@radix-ui/react-toast, etc.)
- Follow Tailwind design token patterns from architecture.md

---

## 2.5 Set Up Test Mode Infrastructure

**Deliverables:**
- `src/lib/config/test-mode.ts` - Test mode detection
- `src/lib/test/console-policy.ts` - Console error instrumentation
- `src/lib/test/error-instrumentation.ts` - Error event tracking
- `src/types/test-events.ts` - Test event type definitions
- Wire up test mode in `src/main.tsx`

---

## 2.6 Configure Playwright

**Deliverables:**
- Create `playwright.config.ts`
- Create `tests/support/fixtures.ts`
- Create `scripts/testing-server.sh`
- Create `.env.test` template
- Add Playwright scripts to `package.json`

**Notes:**
- Tests run against real backend (no mocking policy)
- Managed services spawn both frontend and backend

---

## 2.7 Delete Architecture Reference

**Deliverables:**
- Delete `docs/architecture.md` once setup is complete

---

## Acceptance Criteria

- [ ] React app runs with `pnpm dev`
- [ ] Build completes successfully with `pnpm build`
- [ ] API client generation works (`pnpm generate:api`)
- [ ] Playwright setup validated (`pnpm playwright test`)
- [ ] Test mode instrumentation functional
- [ ] Basic toast notifications working
- [ ] `docs/architecture.md` deleted

---

## Timeline Estimate

**2-3 days**

---

## Reference

Follow the patterns described in `docs/architecture.md` (to be deleted after this phase) for:
- Vite configuration with custom plugins
- TypeScript project references setup
- TanStack Router configuration
- API client generation scripts
- Test mode infrastructure patterns
