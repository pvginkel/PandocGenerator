# Pandoc Converter Backend

```
 ██████╗  ██████╗  ███╗   ██╗ ██╗   ██╗ ███████╗ ██████╗  ████████╗
██╔════╝ ██╔═══██╗ ████╗  ██║ ██║   ██║ ██╔════╝ ██╔══██╗ ╚══██╔══╝
██║      ██║   ██║ ██╔██╗ ██║ ██║   ██║ █████╗   ██████╔╝    ██║
██║      ██║   ██║ ██║╚██╗██║ ╚██╗ ██╔╝ ██╔══╝   ██╔══██╗    ██║
╚██████╗ ╚██████╔╝ ██║ ╚████║  ╚████╔╝  ███████╗ ██║  ██║    ██║
 ╚═════╝  ╚═════╝  ╚═╝  ╚═══╝   ╚═══╝   ╚══════╝ ╚═╝  ╚═╝    ╚═╝
```

🔧 **Built entirely using [Claude Code](https://claude.ai/code)** - Anthropic's AI-powered development environment

## Project Overview

A **lightweight local web application** for converting text and files into ePub or PDF documents via Pandoc. This Flask backend provides a simple API for converting various input formats (Markdown, HTML, uploaded files, pasted images) into polished ePub or PDF outputs.

**Target Audience**: Individual users running locally on their LAN
**Key Benefits**:
- Single-screen interface with upload, paste, or type input
- Automatic file type detection using libmagic
- Pandoc-powered conversion with XeLaTeX PDF engine
- Windows-style unique filename handling
- Delete with 60-second undo functionality
- Background cleanup for temporary files and trash

## Features

- **Multiple Input Methods**: Upload files, paste clipboard content (text/HTML/images), or type in a CodeMirror editor
- **Flexible Output Formats**: Generate ePub or PDF from any input source
- **Type Detection**: Automatic file type detection for extensionless inputs using libmagic
- **Smart Naming**: Windows-style filename conflict resolution with (1), (2)... suffixes
- **Document Management**: List, download, and delete generated documents
- **Undo Support**: 60-second recovery window for deleted files
- **Observability**: Prometheus metrics for conversion tracking and system health

## Architecture Overview

Modern Flask backend with layered architecture following clean separation of concerns:

```
app/
├── api/          # HTTP endpoints (Flask blueprints)
├── services/     # Business logic layer with dependency injection
├── schemas/      # Pydantic request/response validation
└── utils/        # Shared utilities and error handling
```

**Design Principles**:
- Instance-based services with dependency injection
- Comprehensive error handling with typed exceptions
- API-first design with OpenAPI documentation
- Fail-fast philosophy for immediate error feedback
- File system operations with atomic writes

## Getting Started

### Prerequisites
- Python 3.12+
- Poetry for dependency management
- Pandoc 3.x or later
- TeX Live minimal (for XeLaTeX PDF engine)
- libmagic for file type detection

### Development Setup

1. **Install dependencies**:
```bash
poetry install
```

2. **Environment configuration**:
```bash
cp .env.example .env
# Edit .env with your output directory path
```

3. **Run development server**:
```bash
python run.py
```

The API will be available at `http://localhost:5000` with interactive documentation at `/docs`.

## API Documentation

**OpenAPI Documentation**: Available at `/docs` when server is running
**Auto-generated**: Uses Spectree for comprehensive API documentation
**Validation**: All requests/responses validated with Pydantic v2 schemas

Key API endpoints:
- `POST /api/convert` - Convert text/file/paste to ePub or PDF
- `GET /api/documents` - List all generated documents (sorted newest-first)
- `GET /api/documents/{name}` - Download a specific document
- `DELETE /api/documents/{name}` - Delete document (move to trash with 60s undo)
- `POST /api/documents/undo` - Restore a deleted document within 60s window

## Technology Stack

**Core Framework**: Flask 3.0 with modern Python patterns
**Conversion Engine**: Pandoc 3.x with XeLaTeX for PDF generation
**Type Detection**: libmagic via python-magic
**Validation**: Pydantic v2 for request/response schemas
**Testing**: pytest with comprehensive service and API coverage
**Code Quality**: Ruff for linting, MyPy for type checking
**Observability**: Prometheus metrics for conversion tracking

**Key Dependencies**:
- `dependency-injector` - Service container and dependency injection
- `spectree` - OpenAPI documentation generation
- `python-magic` - File type detection via libmagic
- External: `pandoc`, `xelatex`, TeX Live fonts (Noto/DejaVu)

## Development Workflow

### Code Quality Standards
```bash
poetry run ruff check .      # Linting
poetry run mypy .           # Type checking
poetry run pytest          # Full test suite
```

### Testing Requirements
**Definition of Done**: Every feature requires comprehensive tests covering:
- ✅ All service methods with success and error paths
- ✅ API endpoints with request/response validation
- ✅ File system operations (temp files, output directory, trash)
- ✅ Edge cases and boundary conditions

## Configuration

### Environment Variables
- `OUTPUT_DIR` - Directory for storing generated documents (required)
- `TEMP_DIR` - Directory for temporary conversion files (optional, defaults to system temp)
- `TRASH_DIR` - Directory for deleted files awaiting permanent purge (optional, defaults to OUTPUT_DIR/.trash)
- `TRASH_EXPIRY_SECONDS` - Time before permanent deletion (optional, defaults to 60)

### File System Layout
```
OUTPUT_DIR/
├── document.epub           # Generated documents
├── document (1).epub       # Duplicate name handling
└── .trash/                 # Soft-deleted files
    └── document.pdf        # Awaiting permanent deletion or undo
```

## Security Considerations

- **Filename Sanitization**: All user-provided filenames are sanitized to prevent path traversal attacks
- **Upload Size Limits**: Configure via web server to prevent disk exhaustion
- **Subprocess Safety**: Pandoc invoked with argument lists (never shell=True) to prevent command injection
- **Single-User Design**: No authentication, quotas, or rate limiting (assumes trusted local use)

## Contributing

This project follows strict code organization patterns and testing requirements as defined in [AGENTS.md](AGENTS.md).

**Pull Request Process**:
1. Fork the repository and create a feature branch
2. Follow established architecture patterns (API → Service → Schema layers)
3. Write comprehensive tests for all new functionality
4. Ensure all code quality checks pass
5. Submit PR with clear description of changes

**Code Standards**:
- Use dependency injection for service dependencies
- Follow typed exception handling patterns
- Maintain API-first design with proper schema validation
- Include thorough error handling with context
- Use `time.perf_counter()` for timing measurements (never `time.time()`)

## Research Project Notice

⚠️ **Experimental Software**: This is a research and development project for exploring modern document conversion workflows. While functional and well-tested, it's designed for single-user local use and may not be suitable for production enterprise environments.

**Focus Areas**:
- Simple, opinionated Pandoc conversion workflows
- File-based document management with undo support
- Modern Flask architecture with dependency injection
- Comprehensive observability for single-user applications

## License

MIT License - see [LICENSE](LICENSE) file for details.

---

**🚀 Developed with Claude Code** - Showcasing AI-assisted software development capabilities
