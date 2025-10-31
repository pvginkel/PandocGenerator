# Phase 4: Document Management Features

**Goal:** Implement listing, downloading, and deletion of converted documents with undo functionality.

## 4.1 File Storage Service

**Files:**
- `app/services/file_storage_service.py`

**Methods:**
- `list_documents(directory: Path) -> list[DocumentInfo]`
  - Scan OUTPUT_DIR
  - Sort by modification time descending
  - Return file metadata (name, size, modified_at, ext)
- `get_document(filename: str) -> Path`
  - Validate filename (no path traversal)
  - Return path if exists
  - Raise FileNotFoundException if not found
- `delete_document(filename: str) -> dict`
  - Move file to TRASH_DIR
  - Record deletion timestamp
  - Return expiry info (60s)
- `undo_delete(filename: str) -> None`
  - Restore from TRASH_DIR to OUTPUT_DIR
  - Raise FileNotFoundException if not in trash or already purged
- `cleanup_expired_trash(trash_dir: Path, max_age_seconds: int = 60) -> int`
  - Delete files older than 60s from trash
  - Return count of deleted files
  - Run periodically (background thread or manual trigger)

**File metadata structure:**
```python
class DocumentInfo:
    name: str
    size: int  # bytes
    modified_at: datetime
    ext: str  # "epub" or "pdf"
    icon: str  # frontend can determine from ext
```

**Tests:**
- Test listing empty directory
- Test listing with multiple files
- Test sorting by mtime
- Test file deletion (moves to trash)
- Test undo within 60s window
- Test undo after expiry (should fail)
- Test trash cleanup
- Test path traversal prevention

## 4.2 Icon Mapping Utility

**Files:**
- `app/utils/file_icons.py`

**Simple mapping:**
```python
def get_icon_for_extension(ext: str) -> str:
    return {
        "epub": "book",
        "pdf": "document",
    }.get(ext.lower(), "file")
```

## 4.3 Document Management API

**Files:**
- `app/api/documents.py`
- `app/schemas/documents.py`

**Schemas:**
```python
class DocumentListSchema(BaseModel):
    name: str
    size: int
    modified_at: datetime
    ext: str
    icon: str

class DeleteResponseSchema(BaseModel):
    expires_in: int  # seconds

class UndoRequestSchema(BaseModel):
    name: str
```

**Endpoints:**
- `GET /documents`
  - List all documents sorted by mtime desc
  - Return list of DocumentListSchema
- `GET /documents/{name}`
  - Download specific document
  - Stream file with proper content-type
  - Return 404 if not found
- `DELETE /documents/{name}`
  - Move to trash with 60s expiry
  - Return DeleteResponseSchema
- `POST /documents/undo`
  - Body: `{"name": "filename.ext"}`
  - Restore from trash
  - Return 200 on success, 404 if not found/expired

**Tests:**
- Test listing documents
- Test downloading existing document
- Test downloading nonexistent document (404)
- Test deleting document
- Test undo successful
- Test undo after file purged (404)
- Test undo nonexistent file (404)
- Test filename validation (path traversal)

## 4.4 Trash Cleanup Background Task (Optional)

**Decision point:** Do we need automatic trash cleanup?

**Option A (Simple):** No background thread, manual cleanup
- Document API includes cleanup hint in response
- Frontend can trigger periodic cleanup
- Simpler, no shutdown coordination needed

**Option B (Background):** Periodic cleanup thread
- `app/services/trash_cleanup_service.py`
- Run every 30s, delete files older than 60s
- Requires graceful shutdown integration
- More complex but truly automatic

**Recommendation:** Start with Option A (manual), add Option B if needed.
