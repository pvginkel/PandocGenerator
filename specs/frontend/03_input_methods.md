# Phase 3: Input Methods

## Overview

This phase implements all three input methods for the converter: file upload, drag & drop, and clipboard paste. It also integrates the CodeMirror editor for text input with syntax highlighting.

---

## 3.1 File Upload Component

**Deliverables:**
- `src/components/converter/FileUpload.tsx` - Upload button
- Handle file selection via button click
- Display selected filename
- Clear selection functionality

**API Integration:**
- Send file via `POST /convert` with `multipart/form-data`
- Include `output_ext` field (epub or pdf)

**Test Coverage:**
- Upload various file types (txt, md, docx, html, jpg)
- Verify filename displayed
- Verify file sent to backend

---

## 3.2 Drag & Drop Overlay

**Deliverables:**
- Global drag & drop listener on window
- Full-screen overlay with "Drop file" message
- Fade UI and show overlay on dragenter
- Hide overlay and process file on drop
- Handle drag leave/exit

**Behavior:**
- On drag over window: fade background, show overlay
- On drop: process file, hide overlay
- On drag leave: restore UI, hide overlay

**Test Coverage:**
- Drag file over window triggers overlay
- Drop file processes upload
- Drag leave hides overlay

---

## 3.3 Clipboard Paste Handler

**Deliverables:**
- Global Ctrl+V listener
- Handle text paste (plain text and HTML)
- Handle image paste (PNG, JPEG, WebP)
- Display pasted content appropriately

**Behavior:**
- Text paste: populate editor with content
- HTML paste: send as HTML to backend via `POST /convert`
- Image paste: preview and send as image data

**API Integration:**
- Text → `POST /convert` with `text` field
- HTML → `POST /convert` with `html` field
- Image → `POST /convert` with `image` field (Base64 or Blob)

**Test Coverage:**
- Paste plain text into editor
- Paste HTML (converts properly)
- Paste image (shows preview, converts to PDF/ePub)

---

## 3.4 CodeMirror Editor

**Deliverables:**
- Install CodeMirror 6 (`@codemirror/state`, `@codemirror/view`, etc.)
- `src/components/converter/Editor.tsx` - CodeMirror wrapper
- Language detection for syntax highlighting
- Default to Markdown
- Placeholder: `# Start typing here...`

**Features:**
- Auto-detect language from content (for syntax highlighting only)
- Default to Markdown when ambiguous
- Handle paste events in editor
- Resize to content (or fixed height with scroll)

**Test Coverage:**
- Type Markdown content
- Syntax highlighting works for common languages
- Paste into editor populates content

---

## Acceptance Criteria

- [ ] Upload button selects and displays files
- [ ] Drag & drop overlay appears and processes files
- [ ] Ctrl+V pastes text, HTML, and images
- [ ] CodeMirror editor displays with Markdown highlighting
- [ ] All input methods populate content correctly
- [ ] Playwright tests cover all input workflows

---

## Timeline Estimate

**3-4 days**

---

## Notes

- All three input methods should be available and work independently
- The editor should be the default input method when the page loads
- Drag & drop should work anywhere on the window, not just in a specific drop zone
- Clipboard paste should work globally when no specific input is focused
- CodeMirror is a large library - consider lazy loading (but defer optimization to Phase 9)
