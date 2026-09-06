# Phase 4: Conversion Controls

## Overview

This phase implements the two conversion buttons (Generate ePub and Generate PDF) with proper loading states, error handling, and automatic downloads.

---

## 4.1 Generate ePub Button

**Deliverables:**
- `src/components/converter/GenerateButton.tsx` - Reusable button component
- "Generate ePub" button below editor
- Disable both buttons during conversion
- Show spinner on clicked button
- Download file on success
- Show error toast on failure

**API Integration:**
- `POST /convert` with `output_ext=epub`
- Handle streaming file response
- Store server-side in `OUTPUT_DIR`

**Hooks:**
- `src/hooks/useConversion.ts` - Wraps `POST /convert` mutation
- Handle download trigger
- Handle error states

**Test Coverage:**
- Click generates ePub
- File downloads automatically
- File appears in document list
- Error handling shows toast

---

## 4.2 Generate PDF Button

**Deliverables:**
- Same as ePub button, but for PDF
- "Generate PDF" button
- `output_ext=pdf`

**Test Coverage:**
- Click generates PDF
- File downloads automatically
- File appears in document list
- Error handling shows toast

---

## 4.3 Conversion State Management

**Deliverables:**
- Loading state during conversion (spinner)
- Disable both buttons during conversion
- Only show spinner on clicked button
- Re-enable buttons on success/error

**Instrumentation:**
- Emit `Form` test events for conversion start/success/error
- Track conversion in test mode

**Test Coverage:**
- Buttons disabled during conversion
- Spinner shows only on clicked button
- Re-enabled after completion
- Test events emitted correctly

---

## Acceptance Criteria

- [ ] Generate ePub button converts and downloads
- [ ] Generate PDF button converts and downloads
- [ ] Both buttons disabled during conversion
- [ ] Spinner shows on active button
- [ ] Error handling displays toasts
- [ ] Conversion instrumentation working
- [ ] Playwright tests cover conversion workflows

---

## Timeline Estimate

**2-3 days**

---

## Notes

- Both buttons should be large and prominent per the product brief
- The spinner should only appear on the button that was clicked, but both buttons should be disabled
- File download should happen automatically via the browser's download mechanism
- After successful conversion, the document should appear in the document list (which will be implemented in Phase 5)
- Error messages should be user-friendly and actionable
