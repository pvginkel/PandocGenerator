# Phase 3: Core Conversion Features

**Goal:** Implement the main conversion workflow: input processing → Pandoc conversion → file output.

## 3.1 File Type Detection Service

**Files:**
- `app/services/file_detection_service.py`

**Methods:**
- `detect_file_type(file_data: bytes, filename: str | None) -> str`
  - Use python-magic (libmagic) for detection
  - Trust file extension if present
  - Return MIME type or extension
- `is_supported_input(file_type: str) -> bool`
  - Validate input type is convertible by Pandoc

**Tests:**
- Test with various file types (txt, md, docx, html, images)
- Test with no extension (rely on magic)
- Test with misleading extensions

## 3.2 Conversion Service

**Files:**
- `app/services/conversion_service.py`

**Methods:**
- `convert_to_epub(input_file: Path, output_name: str) -> Path`
- `convert_to_pdf(input_file: Path, output_name: str) -> Path`
- `prepare_input(source_type: str, content: bytes | str, filename: str | None) -> Path`
  - Handle text (default to Markdown)
  - Handle HTML
  - Handle uploaded files
  - Handle images (wrap in Markdown stub)
- `cleanup_temp_files(file_paths: list[Path]) -> None`

**Pandoc integration:**
- Execute Pandoc as subprocess
- Capture stdout/stderr for error reporting
- Set proper PDF engine (`--pdf-engine=xelatex`)
- Handle conversion failures gracefully
- Use temporary files for intermediate steps

**Tests:**
- Test Markdown → ePub
- Test Markdown → PDF
- Test HTML → ePub
- Test HTML → PDF
- Test image → PDF (wrapped in Markdown)
- Test DOCX → ePub
- Test conversion failures
- Test subprocess error handling

## 3.3 Filename Service

**Files:**
- `app/services/filename_service.py`

**Methods:**
- `generate_base_name(source_type: str, original_filename: str | None, date: datetime) -> str`
  - Upload → use original filename
  - Editor → `"Markdown - DD mon YYYY"`
  - Paste text → `"Pasted text - DD mon YYYY"`
  - Paste HTML → `"Pasted HTML - DD mon YYYY"`
  - Paste image → `"Pasted image - DD mon YYYY"`
- `ensure_unique_filename(base_name: str, extension: str, directory: Path) -> str`
  - Windows-style: `file.epub`, `file (1).epub`, `file (2).epub`
- `sanitize_filename(filename: str) -> str`
  - Strip paths, reject `..` segments
  - Handle special characters

**Tests:**
- Test all base name patterns
- Test uniqueness numbering
- Test path traversal prevention
- Test special character handling

## 3.4 Conversion API Endpoint

**Files:**
- `app/api/convert.py`
- `app/schemas/convert.py`

**Schemas:**
```python
class ConvertRequestSchema(BaseModel):
    output_ext: Literal["epub", "pdf"]
    # One of:
    text: str | None = None
    html: str | None = None
    # Note: file upload handled via multipart, not in JSON schema

class ConvertResponseSchema(BaseModel):
    # Streaming response, so this may be minimal
    filename: str
    size: int
```

**Endpoint:**
- `POST /convert`
  - Accept multipart form data
  - Validate input (must have one of: file, text, html, image)
  - Generate base filename
  - Prepare input file
  - Convert via ConversionService
  - Ensure unique filename
  - Store in OUTPUT_DIR
  - Stream file to client
  - Clean up temp files

**Tests:**
- Test text conversion (Markdown)
- Test HTML conversion
- Test file upload conversion
- Test image paste conversion
- Test missing input validation
- Test invalid output_ext
- Test file streaming
