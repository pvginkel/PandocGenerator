# Phase 5: Document List Management

## Overview

This phase implements the document list display with sorting, hover actions, download, copy URL, and delete with undo functionality.

---

## 5.1 Document List Display

**Deliverables:**
- `src/components/document-list/DocumentList.tsx` - List container
- `src/components/document-list/DocumentItem.tsx` - Individual document row
- `src/hooks/useDocuments.ts` - Wraps `GET /documents`
- Display icon, filename
- Sort by modification time (newest first)

**API Integration:**
- `GET /documents` returns list of documents
- Each document: `{ name, size, modified_at, ext, icon }`
- Sort by `modified_at` descending

**UI Layout:**
- Below conversion controls
- Centered
- Show icon (based on `ext`: epub icon, pdf icon)
- Show filename only (no timestamp in UI)

**Test Coverage:**
- Documents load and display
- Sorted newest first
- Icons display correctly

---

## 5.2 Document Hover Actions

**Deliverables:**
- Show delete icon on hover
- Show copy icon on hover
- Always show both icons on coarse pointer devices (touch)
- Tooltip showing generation time on hover

**UI Behavior:**
- Desktop: icons appear on row hover
- Touch devices: icons always visible
- Tooltip with formatted timestamp

**Test Coverage:**
- Hover shows action icons (desktop)
- Icons visible on touch devices
- Tooltip displays timestamp

---

## 5.3 Document Download

**Deliverables:**
- Click filename/row to download document
- `GET /documents/{name}` triggers browser download

**API Integration:**
- `GET /documents/{name}` returns file with download headers

**Test Coverage:**
- Click document triggers download
- File downloads with correct name

---

## 5.4 Copy URL Functionality

**Deliverables:**
- Copy icon button
- Click copies download URL to clipboard
- Show toast: "URL copied"

**Behavior:**
- Copy `http://localhost:3001/api/documents/{name}` to clipboard
- Toast confirmation

**Test Coverage:**
- Click copy icon
- URL copied to clipboard
- Toast shows confirmation

---

## 5.5 Delete with Undo

**Deliverables:**
- Delete icon button
- Immediate delete removes from list
- Show toast with "Undo" button (15s duration)
- Server moves file to trash with 60s expiry
- Clicking Undo restores file

**API Integration:**
- `DELETE /documents/{name}` - Move to trash, returns `{ expires_in: 60 }`
- `POST /documents/undo` with `{ name }` - Restore from trash

**Hooks:**
- `src/hooks/useDeleteDocument.ts` - Wraps delete mutation
- `src/hooks/useUndoDelete.ts` - Wraps undo mutation
- Optimistic UI update (remove from list immediately)
- Revert on undo

**Toast Component:**
- Custom toast with Undo button
- 15-second duration
- Click undo calls restore API

**Server Behavior:**
- File moved to trash folder
- Kept for 60s
- Permanently deleted after 60s if not restored

**Test Coverage:**
- Delete removes document from list
- Toast shows with Undo button
- Undo restores document to list
- Document restored on server
- After 60s, document permanently deleted (if undo not clicked)

---

## Acceptance Criteria

- [ ] Document list displays sorted by newest first
- [ ] Icons shown for ePub/PDF
- [ ] Hover shows delete and copy icons
- [ ] Click filename downloads document
- [ ] Copy icon copies URL and shows toast
- [ ] Delete removes document and shows Undo toast
- [ ] Undo restores document within 15s
- [ ] Instrumentation for list loading and mutations
- [ ] Playwright tests cover all document list workflows

---

## Timeline Estimate

**3-4 days**

---

## Notes

- The delete/undo functionality is critical and requires careful coordination between frontend optimistic updates and backend trash management
- The 15-second frontend toast and 60-second backend trash retention create a grace period
- Always show action icons on touch devices (coarse pointer detection)
- Document list should update automatically after conversions (use TanStack Query cache invalidation)
