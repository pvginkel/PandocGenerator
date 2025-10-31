# Phase 1: Project Structure & Documentation Cleanup

**Goal:** Adapt the inherited project structure and documentation to match the Pandoc converter app requirements.

## 1.1 Update Core Documentation

**Files to modify:**
- `README.md` - Replace electronics inventory content with Pandoc converter overview
- `CLAUDE.md` (or `AGENTS.md`) - Update development guidelines to reflect:
  - No database/models/migrations
  - File-based storage patterns
  - Pandoc subprocess integration patterns
  - Temporary file cleanup requirements
  - Simplified service layer (no BaseService with db session)

**Key changes:**
- Remove all database-related patterns (SQLAlchemy, migrations, test data)
- Update architecture diagram to show: API → Services → File System
- Document file storage conventions (OUTPUT_DIR, trash folder, Windows-style naming)
- Add Pandoc integration patterns and subprocess handling
- Remove graceful shutdown patterns (no background threads initially)
- Simplify dependency injection examples (no database sessions)

## 1.2 Clean Up Command Templates

**Files to review and adapt:**
- `docs/commands/plan_feature.md` - Remove database/model sections
- `docs/commands/review_plan.md` - Remove database validation requirements
- `docs/commands/code_review.md` - Remove model/migration checks

**Updates:**
- Replace database coverage with file system coverage
- Add temp file cleanup validation
- Add Pandoc subprocess testing requirements

## 1.3 Update Agent Descriptions

**Files to review and adapt (recursively in `.claude/`):**
- `.claude/agent-descriptions.md` - Update agent descriptions to reference Pandoc converter context
- `.claude/agents/code-reviewer.md` - Update references from electronics inventory to Pandoc converter
- `.claude/agents/code-writer.md` - Update project context references
- `.claude/agents/plan-writer.md` - Update domain understanding references
- `.claude/agents/plan-reviewer.md` - Update product brief references

**Updates:**
- Replace "Electronics Inventory Backend" with "Pandoc Converter Backend"
- Remove database-specific review criteria (SQLAlchemy models, migrations, etc.)
- Add file system and subprocess validation criteria
- Update product domain references from electronics parts to document conversion
- Keep references to CLAUDE.md and docs/commands/* but note they'll be updated

## 1.4 Update pyproject.toml Dependencies

**Remove:**
- SQLAlchemy, Alembic
- Database drivers (psycopg)
- Database-specific testing tools

**Add:**
- `python-magic` - File type detection with libmagic
- Pandoc-related dependencies (if any Python wrappers needed)

**Keep:**
- Flask, Pydantic, SpectTree, dependency-injector
- pytest, ruff, mypy
- Flask-CORS
