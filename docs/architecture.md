# Flask Backend Technical Architecture

This document describes the complete technical architecture for building a Flask backend application following modern best practices. Use this as a reference when setting up a new project with similar patterns.

## Table of Contents

1. [Technology Stack](#technology-stack)
2. [Project Structure](#project-structure)
3. [Core Patterns](#core-patterns)
4. [Dependency Injection](#dependency-injection)
5. [Database Architecture](#database-architecture)
6. [API Layer](#api-layer)
7. [Service Layer](#service-layer)
8. [Schema Layer](#schema-layer)
9. [Error Handling](#error-handling)
10. [Testing Infrastructure](#testing-infrastructure)
11. [Database Migrations](#database-migrations)
12. [CLI Tools](#cli-tools)
13. [Configuration Management](#configuration-management)
14. [Application Factory](#application-factory)
15. [Observability & Metrics](#observability--metrics)
16. [Graceful Shutdown](#graceful-shutdown)
17. [Development Workflow](#development-workflow)
18. [Setup Checklist](#setup-checklist)

---

## Technology Stack

### Core Dependencies

```toml
# pyproject.toml
[tool.poetry.dependencies]
python = "^3.12"

# Web Framework
flask = "^3.0.0"
flask-cors = "^4.0.0"
waitress = "^3.0.0"  # Production WSGI server

# Database & ORM
flask-sqlalchemy = "^3.1.0"
alembic = "^1.13.0"
psycopg = {extras = ["binary"], version = "^3.1.0"}  # PostgreSQL driver

# Validation & Documentation
pydantic = "^2.5.0"
pydantic-settings = "^2.1.0"
spectree = "^1.2.0"  # OpenAPI documentation

# Dependency Injection
dependency-injector = "^4.48.1"

# Observability
prometheus-flask-exporter = "^0.23.0"
flask-log-request-id = "^0.10.1"  # Request correlation IDs

# Development Tools
[tool.poetry.group.dev.dependencies]
ruff = "^0.1.0"      # Linting
mypy = "^1.8.0"      # Type checking
pytest = "^7.4.0"    # Testing framework
pytest-cov = "^4.1.0"  # Coverage reporting
```

### Why These Choices?

- **Flask**: Lightweight, flexible web framework with excellent ecosystem
- **SQLAlchemy 2.0**: Modern typed ORM with great PostgreSQL support
- **Pydantic v2**: Fast validation with automatic OpenAPI schema generation
- **dependency-injector**: Explicit, testable dependency management
- **Alembic**: Robust database migration tool integrated with SQLAlchemy
- **SpecTree**: Automatic OpenAPI documentation from Pydantic schemas
- **Prometheus**: Industry-standard metrics format

---

## Project Structure

```
project/
├── alembic/                        # Database migrations
│   ├── versions/                   # Migration files (numbered)
│   │   ├── 001_initial_schema.py
│   │   ├── 002_add_users.py
│   │   └── 003_add_indexes.py
│   ├── env.py                      # Alembic runtime configuration
│   └── script.py.mako             # Migration template
│
├── app/                            # Main application package
│   ├── api/                        # HTTP layer (Flask blueprints)
│   │   ├── __init__.py            # Blueprint registration
│   │   ├── users.py               # User endpoints
│   │   ├── items.py               # Item endpoints
│   │   └── health.py              # Health check
│   │
│   ├── models/                     # Database models (SQLAlchemy)
│   │   ├── __init__.py            # Model exports
│   │   ├── user.py                # User entity
│   │   ├── item.py                # Item entity
│   │   └── base.py                # Shared model utilities
│   │
│   ├── schemas/                    # Request/response validation (Pydantic)
│   │   ├── user.py                # User schemas
│   │   ├── item.py                # Item schemas
│   │   └── common.py              # Shared schemas (pagination, errors)
│   │
│   ├── services/                   # Business logic layer
│   │   ├── __init__.py
│   │   ├── base.py                # BaseService class
│   │   ├── container.py           # DI container configuration
│   │   ├── user_service.py        # User business logic
│   │   ├── item_service.py        # Item business logic
│   │   ├── metrics_service.py     # Prometheus metrics
│   │   └── shutdown_coordinator.py  # Graceful shutdown
│   │
│   ├── utils/                      # Shared utilities
│   │   ├── error_handling.py      # Error decorator
│   │   ├── flask_error_handlers.py  # Flask-level error handlers
│   │   ├── spectree_config.py     # OpenAPI configuration
│   │   └── shutdown_coordinator.py  # Graceful shutdown coordinator
│   │
│   ├── data/                       # Setup & test data
│   │   ├── setup/                 # Initial data (loaded on first migration)
│   │   │   └── seed_data.json
│   │   └── test_data/             # Fixed test dataset for development
│   │       ├── users.json
│   │       └── items.json
│   │
│   ├── __init__.py                 # Application factory (create_app)
│   ├── app.py                      # Custom Flask class
│   ├── cli.py                      # CLI commands (Click)
│   ├── config.py                   # Configuration (Pydantic Settings)
│   ├── database.py                 # Database utilities & migrations
│   ├── exceptions.py               # Domain exceptions
│   └── extensions.py               # Flask extensions (db, etc.)
│
├── tests/                          # Test suite
│   ├── api/                        # API endpoint tests
│   │   ├── test_users_api.py
│   │   └── test_items_api.py
│   ├── services/                   # Service layer tests
│   │   ├── test_user_service.py
│   │   └── test_item_service.py
│   ├── conftest.py                 # Pytest fixtures (session, app, client)
│   ├── testing_utils.py            # Test utilities (stubs, factories)
│   └── test_integration.py         # End-to-end tests
│
├── .env                            # Environment variables (not committed)
├── .env.example                    # Example environment file
├── .env.test                       # Testing environment overrides
├── alembic.ini                     # Alembic configuration
├── pyproject.toml                  # Poetry dependencies & tool config
├── run.py                          # Development server entry point
└── README.md                       # Project documentation
```

### Directory Responsibilities

- **`alembic/`**: Database schema versioning and migrations
- **`app/api/`**: HTTP-only concerns (routing, validation, serialization)
- **`app/models/`**: Database schema definitions (ORM)
- **`app/schemas/`**: Request/response contracts (validation)
- **`app/services/`**: Business logic, orchestration, database transactions
- **`app/utils/`**: Cross-cutting utilities (error handling, config)
- **`tests/`**: Comprehensive test suite mirroring `app/` structure

---

## Core Patterns

### Layered Architecture

```
┌─────────────────────────────────────────┐
│         HTTP Request (JSON)              │
└──────────────┬──────────────────────────┘
               │
┌──────────────▼──────────────────────────┐
│  API Layer (Flask Blueprints)           │
│  - Route definition                      │
│  - Request validation (Pydantic)         │
│  - Response serialization                │
│  - HTTP status codes                     │
└──────────────┬──────────────────────────┘
               │
┌──────────────▼──────────────────────────┐
│  Service Layer (Business Logic)         │
│  - Domain logic                          │
│  - Transaction management                │
│  - Cross-entity orchestration            │
│  - Exception handling                    │
└──────────────┬──────────────────────────┘
               │
┌──────────────▼──────────────────────────┐
│  Model Layer (SQLAlchemy ORM)           │
│  - Database schema                       │
│  - Relationships                         │
│  - Constraints                           │
└──────────────┬──────────────────────────┘
               │
┌──────────────▼──────────────────────────┐
│         Database (PostgreSQL)            │
└──────────────────────────────────────────┘
```

**Key Principles**:
1. **API Layer** never touches database directly
2. **Services** own all business logic
3. **Models** are declarative, no business logic
4. Each layer only depends on layers below

### Request Flow Example

```python
# 1. API Layer (app/api/users.py)
@users_bp.route("", methods=["POST"])
@api.validate(json=UserCreateSchema, resp=SpectreeResponse(HTTP_201=UserResponseSchema))
@handle_api_errors
@inject
def create_user(user_service=Provide[ServiceContainer.user_service]):
    """API endpoint - HTTP concerns only."""
    data = UserCreateSchema.model_validate(request.get_json())  # Validation
    user = user_service.create_user(**data.model_dump())  # Delegate to service
    return UserResponseSchema.model_validate(user).model_dump(), 201  # Serialize

# 2. Service Layer (app/services/user_service.py)
class UserService(BaseService):
    """Service - business logic and database operations."""

    def create_user(self, email: str, name: str) -> User:
        # Business logic validation
        if self._email_exists(email):
            raise InvalidOperationException("create user", "email already exists")

        # Database operations
        user = User(email=email, name=name)
        self.db.add(user)
        self.db.flush()  # Get ID immediately
        return user  # Return model instance, not dict

# 3. Model Layer (app/models/user.py)
class User(db.Model):
    """Model - database schema only."""
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
```

---

## Dependency Injection

### Container Configuration

**File**: `app/services/container.py`

```python
from dependency_injector import containers, providers
from sqlalchemy.orm import Session, sessionmaker
from app.config import Settings
from app.services.base import BaseService
from app.services.user_service import UserService
from app.services.metrics_service import MetricsService

class ServiceContainer(containers.DeclarativeContainer):
    """Centralized dependency injection container.

    Manages all service dependencies and their lifecycles.
    """

    # Core infrastructure
    config = providers.Dependency(instance_of=Settings)
    session_maker = providers.Dependency(instance_of=sessionmaker)

    # Database session (context-local singleton per request)
    db_session = providers.ContextLocalSingleton(
        session_maker.provided.call()
    )

    # Factory services (new instance per injection)
    # Use for stateless services that need database access
    user_service = providers.Factory(
        UserService,
        db=db_session
    )

    item_service = providers.Factory(
        ItemService,
        db=db_session,
        user_service=user_service  # Service can depend on other services
    )

    # Singleton services (shared instance)
    # Use for stateful services, background threads, metrics
    shutdown_coordinator = providers.Singleton(
        ShutdownCoordinator,
        graceful_shutdown_timeout=config.provided.GRACEFUL_SHUTDOWN_TIMEOUT,
    )

    metrics_service = providers.Singleton(
        MetricsService,
        container=providers.Self(),  # Inject the container itself
        shutdown_coordinator=shutdown_coordinator,
    )
```

### Provider Types

**Factory** (`providers.Factory`):
- Creates **new instance** for each injection
- Use for stateless services
- Use when service needs per-request database session
- Example: `UserService`, `ItemService`

**Singleton** (`providers.Singleton`):
- Creates **single shared instance**
- Use for stateful services
- Use for background threads, metrics, caches
- Example: `MetricsService`, `ShutdownCoordinator`

**ContextLocalSingleton** (`providers.ContextLocalSingleton`):
- Thread-safe singleton per context
- Use for database sessions
- Automatically isolated per request

### Wiring Container to API Modules

**File**: `app/__init__.py`

```python
def create_app(settings: Settings | None = None) -> App:
    """Application factory."""
    # ... initialization ...

    # Wire container to API modules to enable @inject decorator
    wire_modules = [
        'app.api.users',
        'app.api.items',
        'app.api.health',
        # Add all API modules that use @inject
    ]
    container.wire(modules=wire_modules)

    app.container = container
    return app
```

### Using Dependency Injection

**In API Endpoints**:

```python
from dependency_injector.wiring import Provide, inject
from app.services.container import ServiceContainer

@users_bp.route("/<int:user_id>", methods=["GET"])
@api.validate(resp=SpectreeResponse(HTTP_200=UserResponseSchema))
@handle_api_errors
@inject  # Enable dependency injection
def get_user(
    user_id: int,
    user_service=Provide[ServiceContainer.user_service]  # Auto-injected
):
    """Endpoint receives service instance automatically."""
    user = user_service.get_user(user_id)
    return UserResponseSchema.model_validate(user).model_dump()
```

**In Service Constructors**:

```python
class ItemService(BaseService):
    """Service with injected dependencies."""

    def __init__(
        self,
        db: Session,  # Injected by container
        user_service: UserService,  # Injected by container
        metrics_service: MetricsServiceProtocol  # Protocol for testability
    ):
        super().__init__(db)
        self.user_service = user_service
        self.metrics_service = metrics_service

    def create_item(self, user_id: int, name: str) -> Item:
        # Use injected service
        user = self.user_service.get_user(user_id)

        item = Item(user_id=user.id, name=name)
        self.db.add(item)
        self.db.flush()

        # Record metrics
        self.metrics_service.record_item_created()

        return item
```

---

## Database Architecture

### SQLAlchemy Setup

**File**: `app/extensions.py`

```python
from flask_sqlalchemy import SQLAlchemy

# Initialize extensions
db = SQLAlchemy()
```

**File**: `app/__init__.py` (initialization)

```python
from app.extensions import db

def create_app(settings: Settings | None = None) -> App:
    app = App(__name__)

    # Configure database
    app.config["SQLALCHEMY_DATABASE_URI"] = settings.DATABASE_URL
    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
        "pool_pre_ping": True,  # Test connections before use
        "pool_recycle": 3600,   # Recycle connections after 1 hour
    }

    # Initialize SQLAlchemy
    db.init_app(app)

    # Import models to register with SQLAlchemy
    from app import models

    return app
```

### Session Management

**Per-Request Session Pattern**:

```python
def create_app(settings: Settings | None = None) -> App:
    # ... initialization ...

    with app.app_context():
        from sqlalchemy.orm import Session, sessionmaker

        # Create session factory
        SessionLocal: sessionmaker[Session] = sessionmaker(
            class_=Session,
            bind=db.engine,
            autoflush=True,           # Auto-flush before queries
            expire_on_commit=False,   # Keep objects usable after commit
        )

    # Provide session factory to container
    container.session_maker.override(SessionLocal)

    # Automatic session management
    @app.teardown_request
    def close_session(exc):
        """Automatically commit or rollback at end of request."""
        try:
            db_session = container.db_session()
            needs_rollback = db_session.info.get('needs_rollback', False)

            if exc or needs_rollback:
                db_session.rollback()
            else:
                db_session.commit()

            db_session.info.pop('needs_rollback', None)
            db_session.close()
        finally:
            container.db_session.reset()  # Clear context-local singleton

    return app
```

**How It Works**:
1. Each request gets a fresh session from context-local singleton
2. Session automatically commits on successful request
3. Session automatically rolls back on exception
4. Error decorator can flag session for rollback via `info['needs_rollback']`
5. Session is always cleaned up in `finally` block

### Model Definition Pattern

**File**: `app/models/user.py`

```python
from datetime import datetime
from sqlalchemy import String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.extensions import db

class User(db.Model):
    """User model with typed columns and relationships."""

    __tablename__ = "users"

    # Primary key
    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True
    )

    # String columns with constraints
    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
        index=True  # Add index for lookups
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    bio: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    # Timestamps (server-side defaults)
    created_at: Mapped[datetime] = mapped_column(
        nullable=False,
        server_default=func.now()
    )

    updated_at: Mapped[datetime] = mapped_column(
        nullable=False,
        server_default=func.now(),
        onupdate=func.now()
    )

    # Relationships
    items: Mapped[list["Item"]] = relationship(
        "Item",
        back_populates="user",
        cascade="all, delete-orphan",  # Delete items when user is deleted
        lazy="selectin"  # Eager load with single query
    )

    def __repr__(self) -> str:
        """String representation for debugging."""
        return f"<User {self.id}: {self.email}>"
```

**File**: `app/models/item.py`

```python
from sqlalchemy import ForeignKey, String, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.extensions import db

class Item(db.Model):
    """Item model with foreign key relationship."""

    __tablename__ = "items"

    id: Mapped[int] = mapped_column(primary_key=True)

    # Foreign key
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    name: Mapped[str] = mapped_column(String(200), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")

    # Relationships
    user: Mapped["User"] = relationship(
        "User",
        back_populates="items",
        lazy="selectin"
    )

    def __repr__(self) -> str:
        return f"<Item {self.id}: {self.name}>"
```

### Query Patterns (SQLAlchemy 2.0)

**File**: `app/services/user_service.py`

```python
from sqlalchemy import select, and_, or_, func, delete, update
from app.models.user import User
from app.exceptions import RecordNotFoundException

class UserService(BaseService):

    def get_user(self, user_id: int) -> User:
        """Get single user by ID."""
        stmt = select(User).where(User.id == user_id)
        user = self.db.execute(stmt).scalar_one_or_none()

        if not user:
            raise RecordNotFoundException("User", user_id)

        return user

    def get_users_by_email_domain(self, domain: str) -> list[User]:
        """Get multiple users with filter."""
        stmt = select(User).where(User.email.like(f"%@{domain}"))
        return list(self.db.execute(stmt).scalars().all())

    def count_users(self) -> int:
        """Get scalar value."""
        stmt = select(func.count(User.id))
        return self.db.execute(stmt).scalar() or 0

    def update_user_name(self, user_id: int, new_name: str) -> User:
        """Update with ORM object."""
        user = self.get_user(user_id)
        user.name = new_name
        # No explicit commit needed - happens in teardown
        return user

    def bulk_delete_inactive_users(self, days: int) -> int:
        """Bulk delete with Core statement."""
        cutoff_date = datetime.now() - timedelta(days=days)
        stmt = delete(User).where(User.last_login < cutoff_date)
        result = self.db.execute(stmt)
        return result.rowcount
```

**Query Execution Methods**:
- `scalar_one_or_none()`: Single result or None (most common)
- `scalar_one()`: Single result or raise exception
- `scalar()`: Single scalar value (for COUNT, SUM, etc.)
- `scalars().all()`: Multiple results as list
- `all()`: Multiple rows as tuples
- `first()`: First result or None

### Lazy Loading Strategies

```python
# selectin - Single additional query for all related objects (preferred)
items: Mapped[list["Item"]] = relationship("Item", lazy="selectin")

# joined - JOIN in same query (use for single object lookups)
user: Mapped["User"] = relationship("User", lazy="joined")

# lazy (default) - Query on attribute access (N+1 problem risk)
items: Mapped[list["Item"]] = relationship("Item", lazy="lazy")

# noload - Never load (access raises error)
items: Mapped[list["Item"]] = relationship("Item", lazy="noload")
```

**Recommendation**: Use `lazy="selectin"` for most relationships.

---

## API Layer

### Blueprint Structure

**File**: `app/api/__init__.py`

```python
from flask import Blueprint, jsonify

# Main API blueprint
api_bp = Blueprint("api", __name__, url_prefix="/api")

@api_bp.route("/health")
def health_check():
    """Health check endpoint."""
    return jsonify({"status": "healthy"})

# Import and register resource blueprints
from app.api.users import users_bp
from app.api.items import items_bp

api_bp.register_blueprint(users_bp)
api_bp.register_blueprint(items_bp)
```

**File**: `app/__init__.py` (registration)

```python
def create_app(settings: Settings | None = None) -> App:
    # ... initialization ...

    # Register main API blueprint
    from app.api import api_bp
    app.register_blueprint(api_bp)

    return app
```

### Resource Blueprint Pattern

**File**: `app/api/users.py`

```python
from dependency_injector.wiring import Provide, inject
from flask import Blueprint, request
from spectree import Response as SpectreeResponse

from app.schemas.user import (
    UserCreateSchema,
    UserUpdateSchema,
    UserResponseSchema,
    UserListSchema
)
from app.schemas.common import ErrorResponseSchema
from app.services.container import ServiceContainer
from app.utils.error_handling import handle_api_errors
from app.utils.spectree_config import api

# Create blueprint
users_bp = Blueprint("users", __name__, url_prefix="/users")

@users_bp.route("", methods=["POST"])
@api.validate(
    json=UserCreateSchema,
    resp=SpectreeResponse(
        HTTP_201=UserResponseSchema,
        HTTP_400=ErrorResponseSchema
    )
)
@handle_api_errors
@inject
def create_user(user_service=Provide[ServiceContainer.user_service]):
    """Create new user.

    The docstring appears in OpenAPI documentation.
    """
    # 1. Parse and validate request
    data = UserCreateSchema.model_validate(request.get_json())

    # 2. Delegate to service
    user = user_service.create_user(**data.model_dump())

    # 3. Serialize response
    return UserResponseSchema.model_validate(user).model_dump(), 201


@users_bp.route("/<int:user_id>", methods=["GET"])
@api.validate(resp=SpectreeResponse(HTTP_200=UserResponseSchema))
@handle_api_errors
@inject
def get_user(
    user_id: int,  # URL parameter
    user_service=Provide[ServiceContainer.user_service]
):
    """Get user by ID."""
    user = user_service.get_user(user_id)
    return UserResponseSchema.model_validate(user).model_dump()


@users_bp.route("", methods=["GET"])
@api.validate(resp=SpectreeResponse(HTTP_200=list[UserListSchema]))
@handle_api_errors
@inject
def list_users(user_service=Provide[ServiceContainer.user_service]):
    """List users with pagination."""
    # Query parameters
    limit = request.args.get("limit", default=50, type=int)
    offset = request.args.get("offset", default=0, type=int)

    users = user_service.list_users(limit=limit, offset=offset)
    return [UserListSchema.model_validate(u).model_dump() for u in users]


@users_bp.route("/<int:user_id>", methods=["PATCH"])
@api.validate(
    json=UserUpdateSchema,
    resp=SpectreeResponse(HTTP_200=UserResponseSchema)
)
@handle_api_errors
@inject
def update_user(
    user_id: int,
    user_service=Provide[ServiceContainer.user_service]
):
    """Update user details."""
    data = UserUpdateSchema.model_validate(request.get_json())
    user = user_service.update_user(user_id, **data.model_dump(exclude_unset=True))
    return UserResponseSchema.model_validate(user).model_dump()


@users_bp.route("/<int:user_id>", methods=["DELETE"])
@api.validate(resp=SpectreeResponse(HTTP_204=None))
@handle_api_errors
@inject
def delete_user(
    user_id: int,
    user_service=Provide[ServiceContainer.user_service]
):
    """Delete user."""
    user_service.delete_user(user_id)
    return "", 204
```

### Decorator Order (Critical!)

**ALWAYS apply decorators in this exact order**:

```python
@blueprint.route()        # 1. Flask route (must be first)
@api.validate()          # 2. SpecTree validation
@handle_api_errors       # 3. Error handling
@inject                  # 4. Dependency injection (must be last)
def endpoint(...):
    pass
```

### API Layer Responsibilities

**DO**:
- ✅ Define HTTP routes and methods
- ✅ Validate request bodies with Pydantic schemas
- ✅ Parse query parameters and URL parameters
- ✅ Serialize responses with Pydantic schemas
- ✅ Return appropriate HTTP status codes
- ✅ Delegate ALL business logic to services

**DON'T**:
- ❌ Access database directly
- ❌ Implement business logic
- ❌ Catch exceptions (let `@handle_api_errors` do it)
- ❌ Import SQLAlchemy models
- ❌ Perform calculations or validation beyond schema validation

---

## Service Layer

### Base Service Class

**File**: `app/services/base.py`

```python
from sqlalchemy.orm import Session

class BaseService:
    """Base class for all services requiring database access.

    Provides access to database session via self.db.
    """

    def __init__(self, db: Session):
        """Initialize service with database session.

        Args:
            db: SQLAlchemy session (injected by container)
        """
        self.db = db
```

**When to Use**:
- All services that need database access should inherit from `BaseService`
- Services without database access can be plain classes

### Service Implementation Pattern

**File**: `app/services/user_service.py`

```python
from sqlalchemy import select
from app.exceptions import RecordNotFoundException, InvalidOperationException
from app.models.user import User
from app.services.base import BaseService

class UserService(BaseService):
    """Service for user management operations.

    Handles all business logic related to users.
    """

    def create_user(self, email: str, name: str, bio: str | None = None) -> User:
        """Create a new user.

        Args:
            email: User email address (must be unique)
            name: User display name
            bio: Optional biography

        Returns:
            User: Created user model instance

        Raises:
            InvalidOperationException: If email already exists
        """
        # Business logic validation
        if self._email_exists(email):
            raise InvalidOperationException(
                "create user",
                f"email {email} is already registered"
            )

        # Create and persist
        user = User(email=email, name=name, bio=bio)
        self.db.add(user)
        self.db.flush()  # Get ID immediately if needed

        return user  # Return model, NOT dict

    def get_user(self, user_id: int) -> User:
        """Get user by ID.

        Raises:
            RecordNotFoundException: If user not found
        """
        stmt = select(User).where(User.id == user_id)
        user = self.db.execute(stmt).scalar_one_or_none()

        if not user:
            raise RecordNotFoundException("User", user_id)

        return user

    def update_user(self, user_id: int, **updates) -> User:
        """Update user with only provided fields.

        Args:
            user_id: User ID
            **updates: Fields to update (email, name, bio)

        Returns:
            User: Updated user model
        """
        user = self.get_user(user_id)

        # Apply updates
        for field_name, value in updates.items():
            if hasattr(user, field_name):
                setattr(user, field_name, value)

        return user

    def delete_user(self, user_id: int) -> None:
        """Delete user.

        Args:
            user_id: User ID

        Raises:
            RecordNotFoundException: If user not found
        """
        user = self.get_user(user_id)
        self.db.delete(user)

    def list_users(self, limit: int = 50, offset: int = 0) -> list[User]:
        """List users with pagination."""
        stmt = select(User).limit(limit).offset(offset).order_by(User.created_at.desc())
        return list(self.db.execute(stmt).scalars().all())

    # Private helper methods
    def _email_exists(self, email: str) -> bool:
        """Check if email is already registered."""
        stmt = select(User).where(User.email == email)
        return self.db.execute(stmt).scalar_one_or_none() is not None
```

### Service with Dependencies

**File**: `app/services/item_service.py`

```python
from app.models.item import Item
from app.services.base import BaseService
from app.services.user_service import UserService
from app.services.metrics_service import MetricsServiceProtocol

class ItemService(BaseService):
    """Service with injected service dependencies."""

    def __init__(
        self,
        db: Session,
        user_service: UserService,  # Service dependency
        metrics_service: MetricsServiceProtocol  # Protocol for testability
    ):
        super().__init__(db)
        self.user_service = user_service
        self.metrics_service = metrics_service

    def create_item(self, user_id: int, name: str, quantity: int = 0) -> Item:
        """Create item for user."""
        # Use injected service
        user = self.user_service.get_user(user_id)  # Validates user exists

        # Business logic
        item = Item(user_id=user.id, name=name, quantity=quantity)
        self.db.add(item)
        self.db.flush()

        # Record metrics
        self.metrics_service.increment_counter("items_created_total")

        return item
```

### Service Patterns & Best Practices

**DO**:
- ✅ Return SQLAlchemy model instances, NOT dicts
- ✅ Raise typed exceptions from `app.exceptions`
- ✅ Use `self.db.flush()` to get IDs immediately
- ✅ Implement business logic validation
- ✅ Use descriptive method names (`create_user`, not `add`)
- ✅ Add comprehensive docstrings

**DON'T**:
- ❌ Import Flask modules (no `request`, `jsonify`, etc.)
- ❌ Return dictionaries (let API layer serialize)
- ❌ Catch exceptions unless you can handle them
- ❌ Call `self.db.commit()` (happens automatically in teardown)
- ❌ Access `request` object or HTTP-specific code

---

## Schema Layer

### Schema Naming Conventions

- `*CreateSchema` - Creating new resources
- `*UpdateSchema` - Updating existing resources (all fields optional)
- `*ResponseSchema` - Full API responses with relationships
- `*ListSchema` - Lightweight listings (minimal fields)
- `*QuerySchema` - Complex query parameters

### Schema Definition Pattern

**File**: `app/schemas/user.py`

```python
from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, EmailStr, computed_field

class UserCreateSchema(BaseModel):
    """Schema for creating a new user."""

    email: EmailStr = Field(
        ...,  # Required
        description="User email address (must be unique)",
        json_schema_extra={"example": "user@example.com"}
    )

    name: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="User display name",
        json_schema_extra={"example": "John Doe"}
    )

    bio: str | None = Field(
        None,  # Optional
        max_length=1000,
        description="User biography",
        json_schema_extra={"example": "Software developer from San Francisco"}
    )


class UserUpdateSchema(BaseModel):
    """Schema for updating user - all fields optional."""

    email: EmailStr | None = None
    name: str | None = Field(None, min_length=1, max_length=100)
    bio: str | None = Field(None, max_length=1000)


class UserResponseSchema(BaseModel):
    """Full user response with relationships."""

    model_config = ConfigDict(
        from_attributes=True,  # Enable ORM mode (critical!)
        json_schema_extra={
            "example": {
                "id": 1,
                "email": "user@example.com",
                "name": "John Doe",
                "bio": "Software developer",
                "created_at": "2025-01-15T10:30:00Z",
                "item_count": 5
            }
        }
    )

    id: int
    email: str
    name: str
    bio: str | None
    created_at: datetime
    updated_at: datetime

    # Computed field from model property
    @computed_field
    @property
    def item_count(self) -> int:
        """Number of items owned by user."""
        # Assumes User model has `items` relationship
        return len(self.items) if hasattr(self, 'items') else 0


class UserListSchema(BaseModel):
    """Lightweight schema for user listings."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    name: str
    created_at: datetime
```

**File**: `app/schemas/common.py`

```python
from pydantic import BaseModel, Field

class ErrorResponseSchema(BaseModel):
    """Standard error response format."""

    error: str = Field(..., description="Error message")
    details: dict = Field(default_factory=dict, description="Additional error details")
    code: str | None = Field(None, description="Error code for programmatic handling")
    correlationId: str | None = Field(None, description="Request correlation ID")


class PaginationSchema(BaseModel):
    """Pagination parameters."""

    limit: int = Field(50, ge=1, le=100, description="Number of items to return")
    offset: int = Field(0, ge=0, description="Number of items to skip")


class PaginatedResponseSchema(BaseModel):
    """Paginated response wrapper."""

    items: list = Field(..., description="List of items")
    total: int = Field(..., description="Total number of items")
    limit: int = Field(..., description="Items per page")
    offset: int = Field(..., description="Items skipped")
```

### Field Validation

```python
from pydantic import BaseModel, Field, field_validator, model_validator

class UserCreateSchema(BaseModel):
    email: EmailStr  # Built-in email validation
    age: int = Field(..., ge=0, le=150)  # Constraints
    username: str = Field(..., min_length=3, max_length=20, pattern=r'^[a-zA-Z0-9_]+$')

    @field_validator('username')
    @classmethod
    def username_no_admin(cls, v: str) -> str:
        """Field-level validation."""
        if 'admin' in v.lower():
            raise ValueError('Username cannot contain "admin"')
        return v

    @model_validator(mode='after')
    def check_password_match(self):
        """Model-level validation (cross-field)."""
        if self.password != self.password_confirm:
            raise ValueError('Passwords do not match')
        return self
```

### ORM Integration

**Critical**: Always set `model_config = ConfigDict(from_attributes=True)` for response schemas:

```python
class UserResponseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)  # Required!

    id: int
    email: str
    name: str

# Usage
user = user_service.get_user(1)  # Returns SQLAlchemy model
response = UserResponseSchema.model_validate(user)  # Converts to Pydantic model
return response.model_dump()  # Converts to dict for JSON
```

---

## Error Handling

### Domain Exceptions

**File**: `app/exceptions.py`

```python
class BusinessLogicException(Exception):
    """Base exception for all business logic errors."""

    def __init__(self, message: str, error_code: str) -> None:
        self.message = message
        self.error_code = error_code
        super().__init__(message)


class RecordNotFoundException(BusinessLogicException):
    """Raised when a requested resource is not found."""

    def __init__(self, resource_type: str, identifier: str | int) -> None:
        message = f"{resource_type} {identifier} was not found"
        super().__init__(message, error_code="RECORD_NOT_FOUND")


class InvalidOperationException(BusinessLogicException):
    """Raised when an operation cannot be performed."""

    def __init__(self, operation: str, cause: str) -> None:
        self.operation = operation
        self.cause = cause
        message = f"Cannot {operation} because {cause}"
        super().__init__(message, error_code="INVALID_OPERATION")


class ValidationException(BusinessLogicException):
    """Raised for business logic validation failures."""

    def __init__(self, field: str, reason: str) -> None:
        message = f"Validation failed for {field}: {reason}"
        super().__init__(message, error_code="VALIDATION_ERROR")
```

### Error Handling Decorator

**File**: `app/utils/error_handling.py`

```python
import functools
import logging
from flask import current_app, jsonify
from sqlalchemy.exc import IntegrityError
from pydantic import ValidationError

from app.exceptions import (
    RecordNotFoundException,
    InvalidOperationException,
    ValidationException
)

logger = logging.getLogger(__name__)

def handle_api_errors(func):
    """Decorator to handle common API errors consistently.

    Apply to all API endpoints for standardized error responses.
    """

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)

        except Exception as e:
            # Mark session for rollback
            try:
                container = current_app.container
                db_session = container.db_session()
                db_session.info['needs_rollback'] = True
            except Exception:
                pass  # Container may not be available in all contexts

            # Log all exceptions
            logger.error(
                "Exception in %s: %s",
                func.__name__,
                str(e),
                exc_info=True
            )

            # Handle specific exception types
            try:
                raise

            except RecordNotFoundException as e:
                return _build_error_response(
                    e.message,
                    {"message": "The requested resource could not be found"},
                    code=e.error_code,
                    status_code=404
                )

            except InvalidOperationException as e:
                return _build_error_response(
                    e.message,
                    {"message": "The requested operation cannot be performed", "operation": e.operation},
                    code=e.error_code,
                    status_code=409
                )

            except ValidationException as e:
                return _build_error_response(
                    e.message,
                    {"message": "Validation failed"},
                    code=e.error_code,
                    status_code=400
                )

            except ValidationError as e:
                # Pydantic validation errors
                return _build_error_response(
                    "Request validation failed",
                    {"errors": e.errors()},
                    code="VALIDATION_ERROR",
                    status_code=400
                )

            except IntegrityError as e:
                # Database constraint violations
                error_msg = str(e.orig) if hasattr(e, 'orig') else str(e)
                return _build_error_response(
                    "Database constraint violation",
                    {"message": error_msg},
                    code="INTEGRITY_ERROR",
                    status_code=409
                )

            except Exception as e:
                # Catch-all for unexpected errors
                return _build_error_response(
                    "Internal server error",
                    {"message": str(e)},
                    code="INTERNAL_ERROR",
                    status_code=500
                )

    return wrapper


def _build_error_response(
    error: str,
    details: dict,
    code: str | None = None,
    status_code: int = 400
):
    """Build standardized error response."""
    response_data = {
        "error": error,
        "details": details
    }

    if code:
        response_data["code"] = code

    # Add correlation ID if available
    try:
        from flask_log_request_id import current_request_id
        correlation_id = current_request_id()
        if correlation_id:
            response_data["correlationId"] = correlation_id
    except Exception:
        pass

    return jsonify(response_data), status_code
```

### Flask-Level Error Handlers

**File**: `app/utils/flask_error_handlers.py`

```python
from flask import Flask, jsonify

def register_error_handlers(app: Flask) -> None:
    """Register Flask-level error handlers."""

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            "error": "Not found",
            "details": {"message": "The requested URL was not found"}
        }), 404

    @app.errorhandler(405)
    def method_not_allowed(error):
        return jsonify({
            "error": "Method not allowed",
            "details": {"message": "The method is not allowed for the requested URL"}
        }), 405

    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({
            "error": "Internal server error",
            "details": {"message": "An unexpected error occurred"}
        }), 500
```

### Error Response Format

All errors return JSON in this format:

```json
{
  "error": "User 123 was not found",
  "details": {
    "message": "The requested resource could not be found"
  },
  "code": "RECORD_NOT_FOUND",
  "correlationId": "abc123-def456-789"
}
```

---

## Testing Infrastructure

### Pytest Configuration

**File**: `pyproject.toml`

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = ["test_*.py"]
python_classes = ["Test*"]
python_functions = ["test_*"]
addopts = [
    "-v",  # Verbose output
    "--strict-markers",  # Error on unknown markers
    "--tb=short",  # Short traceback format
]
markers = [
    "integration: Integration tests requiring external services",
    "slow: Slow-running tests",
]
```

### Core Test Fixtures

**File**: `tests/conftest.py`

```python
import pytest
import sqlite3
from typing import Generator
from flask import Flask
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app import create_app
from app.config import Settings
from app.database import upgrade_database
from app.services.container import ServiceContainer


@pytest.fixture(scope="session")
def test_settings() -> Settings:
    """Test configuration settings."""
    return Settings(
        DATABASE_URL="sqlite:///:memory:",
        FLASK_ENV="testing",
        SECRET_KEY="test-secret-key",
        DEBUG=False,
        TESTING=True,
    )


@pytest.fixture(scope="session")
def template_connection() -> Generator[sqlite3.Connection, None, None]:
    """Create template database with migrations applied.

    This database is created once per test session and then cloned
    for each test, avoiding migration overhead.
    """
    conn = sqlite3.connect(":memory:", check_same_thread=False)

    # Create settings for template
    settings = Settings(
        DATABASE_URL="sqlite://",
        FLASK_ENV="testing",
    )
    settings.SQLALCHEMY_ENGINE_OPTIONS = {
        "poolclass": StaticPool,
        "creator": lambda: conn,
    }

    # Create app and apply migrations
    template_app = create_app(settings)
    with template_app.app_context():
        upgrade_database(recreate=True)

    yield conn
    conn.close()


@pytest.fixture
def app(test_settings: Settings, template_connection: sqlite3.Connection) -> Flask:
    """Create Flask app for testing with fresh database.

    Each test gets a completely isolated database by cloning the template.
    """
    # Clone template database
    clone_conn = sqlite3.connect(":memory:", check_same_thread=False)
    template_connection.backup(clone_conn)

    # Configure settings to use cloned database
    settings = test_settings.model_copy()
    settings.SQLALCHEMY_ENGINE_OPTIONS = {
        "poolclass": StaticPool,
        "creator": lambda: clone_conn,
    }

    app = create_app(settings)

    try:
        yield app
    finally:
        # Cleanup
        with app.app_context():
            from app.extensions import db
            db.session.remove()
        clone_conn.close()


@pytest.fixture
def client(app: Flask):
    """Flask test client for making HTTP requests."""
    return app.test_client()


@pytest.fixture
def container(app: Flask) -> ServiceContainer:
    """Access to the DI container for service testing."""
    return app.container


@pytest.fixture
def session(container: ServiceContainer) -> Generator[Session, None, None]:
    """Database session for tests.

    Automatically commits on success, rolls back on exception.
    """
    session = container.db_session()

    exc = None
    try:
        yield session
    except Exception as e:
        exc = e

    if exc:
        session.rollback()
    else:
        session.commit()

    session.close()
    container.db_session.reset()
```

### Service Test Pattern

**File**: `tests/services/test_user_service.py`

```python
import pytest
from flask import Flask
from sqlalchemy.orm import Session

from app.exceptions import RecordNotFoundException, InvalidOperationException
from app.models.user import User
from app.services.container import ServiceContainer


class TestUserService:
    """Test cases for UserService."""

    def test_create_user_minimal(
        self,
        app: Flask,
        session: Session,
        container: ServiceContainer
    ):
        """Test creating user with minimal required fields."""
        with app.app_context():
            user_service = container.user_service()

            user = user_service.create_user(
                email="test@example.com",
                name="Test User"
            )

            assert isinstance(user, User)
            assert user.id is not None
            assert user.email == "test@example.com"
            assert user.name == "Test User"
            assert user.bio is None

    def test_create_user_full_data(
        self,
        app: Flask,
        session: Session,
        container: ServiceContainer
    ):
        """Test creating user with all fields."""
        with app.app_context():
            user_service = container.user_service()

            user = user_service.create_user(
                email="full@example.com",
                name="Full User",
                bio="A comprehensive biography"
            )

            assert user.email == "full@example.com"
            assert user.name == "Full User"
            assert user.bio == "A comprehensive biography"

    def test_create_user_duplicate_email(
        self,
        app: Flask,
        session: Session,
        container: ServiceContainer
    ):
        """Test error when creating user with duplicate email."""
        with app.app_context():
            user_service = container.user_service()

            # Create first user
            user_service.create_user(email="dup@example.com", name="User 1")
            session.commit()

            # Attempt duplicate
            with pytest.raises(InvalidOperationException) as exc_info:
                user_service.create_user(email="dup@example.com", name="User 2")

            assert "email" in str(exc_info.value).lower()

    def test_get_user_success(
        self,
        app: Flask,
        session: Session,
        container: ServiceContainer
    ):
        """Test retrieving existing user."""
        with app.app_context():
            user_service = container.user_service()

            created_user = user_service.create_user(
                email="get@example.com",
                name="Get User"
            )
            session.commit()

            retrieved_user = user_service.get_user(created_user.id)

            assert retrieved_user.id == created_user.id
            assert retrieved_user.email == created_user.email

    def test_get_user_not_found(
        self,
        app: Flask,
        session: Session,
        container: ServiceContainer
    ):
        """Test error when user doesn't exist."""
        with app.app_context():
            user_service = container.user_service()

            with pytest.raises(RecordNotFoundException):
                user_service.get_user(99999)

    def test_update_user(
        self,
        app: Flask,
        session: Session,
        container: ServiceContainer
    ):
        """Test updating user fields."""
        with app.app_context():
            user_service = container.user_service()

            user = user_service.create_user(
                email="update@example.com",
                name="Old Name"
            )
            session.commit()

            updated_user = user_service.update_user(
                user.id,
                name="New Name",
                bio="New bio"
            )

            assert updated_user.name == "New Name"
            assert updated_user.bio == "New bio"
            assert updated_user.email == "update@example.com"  # Unchanged

    def test_delete_user(
        self,
        app: Flask,
        session: Session,
        container: ServiceContainer
    ):
        """Test deleting user."""
        with app.app_context():
            user_service = container.user_service()

            user = user_service.create_user(
                email="delete@example.com",
                name="Delete Me"
            )
            session.commit()

            user_service.delete_user(user.id)
            session.commit()

            with pytest.raises(RecordNotFoundException):
                user_service.get_user(user.id)
```

### API Test Pattern

**File**: `tests/api/test_users_api.py`

```python
import json
from flask.testing import FlaskClient


class TestUsersApi:
    """Test cases for users API endpoints."""

    def test_create_user_success(self, client: FlaskClient, session):
        """Test successful user creation."""
        response = client.post(
            "/api/users",
            json={
                "email": "api@example.com",
                "name": "API User",
                "bio": "Testing the API"
            },
            content_type="application/json"
        )

        assert response.status_code == 201
        data = response.get_json()
        assert data["email"] == "api@example.com"
        assert data["name"] == "API User"
        assert "id" in data
        assert "created_at" in data

    def test_create_user_validation_error(self, client: FlaskClient):
        """Test validation error response."""
        response = client.post(
            "/api/users",
            json={
                "email": "invalid-email",  # Invalid format
                "name": ""  # Too short
            },
            content_type="application/json"
        )

        assert response.status_code == 400
        data = response.get_json()
        assert "error" in data
        assert "details" in data

    def test_get_user_success(self, client: FlaskClient, session, container):
        """Test retrieving user by ID."""
        # Create user via service
        with client.application.app_context():
            user_service = container.user_service()
            user = user_service.create_user(
                email="get@example.com",
                name="Get User"
            )
            session.commit()
            user_id = user.id

        # Retrieve via API
        response = client.get(f"/api/users/{user_id}")

        assert response.status_code == 200
        data = response.get_json()
        assert data["id"] == user_id
        assert data["email"] == "get@example.com"

    def test_get_user_not_found(self, client: FlaskClient):
        """Test 404 response for non-existent user."""
        response = client.get("/api/users/99999")

        assert response.status_code == 404
        data = response.get_json()
        assert data["code"] == "RECORD_NOT_FOUND"

    def test_list_users_pagination(self, client: FlaskClient, session, container):
        """Test user listing with pagination."""
        # Create multiple users
        with client.application.app_context():
            user_service = container.user_service()
            for i in range(15):
                user_service.create_user(
                    email=f"user{i}@example.com",
                    name=f"User {i}"
                )
            session.commit()

        # Test pagination
        response = client.get("/api/users?limit=10&offset=0")
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 10

        response = client.get("/api/users?limit=10&offset=10")
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 5
```

### Test Coverage Goals

- ✅ **Service tests**: 100% coverage of business logic
- ✅ **API tests**: All endpoints with success/error paths
- ✅ **Model tests**: Constraints and relationships
- ✅ **Integration tests**: End-to-end workflows

---

## Database Migrations

### Alembic Configuration

**File**: `alembic/env.py`

```python
import os
from logging.config import fileConfig
from alembic import context
from sqlalchemy import engine_from_config, pool

# Import all models
import app.models
from app.extensions import db

# Alembic Config object
config = context.config

# Interpret the config file for Python logging
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Metadata for autogenerate
target_metadata = db.metadata


def get_url() -> str:
    """Get database URL from environment."""
    url = os.getenv("DATABASE_URL")
    if url:
        return url
    return config.get_main_option("sqlalchemy.url", "")


def run_migrations_online() -> None:
    """Run migrations in 'online' mode."""
    configuration = config.get_section(config.config_ini_section)
    if configuration is not None:
        configuration["sqlalchemy.url"] = get_url()

    # Check for externally provided connection
    existing_connection = config.attributes.get("connection")
    if existing_connection is not None:
        context.configure(
            connection=existing_connection,
            target_metadata=target_metadata
        )
        with context.begin_transaction():
            context.run_migrations()
        return

    # Create new connection
    connectable = engine_from_config(
        configuration or {},
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata
        )
        with context.begin_transaction():
            context.run_migrations()


run_migrations_online()
```

### Creating Migrations

```bash
# Generate migration automatically from model changes
poetry run alembic revision --autogenerate -m "add users table"

# Create empty migration for manual changes
poetry run alembic revision -m "add custom index"

# Apply all pending migrations
poetry run alembic upgrade head

# Rollback one migration
poetry run alembic downgrade -1

# Show current revision
poetry run alembic current

# Show migration history
poetry run alembic history
```

### Migration File Pattern

**File**: `alembic/versions/001_create_users_table.py`

```python
"""Create users table

Revision ID: 001
Revises:
Create Date: 2025-01-15 10:00:00.000000
"""
import sqlalchemy as sa
from alembic import op

# Revision identifiers
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Apply migration."""
    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('email', sa.String(255), nullable=False),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('bio', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('email')
    )

    # Add indexes
    op.create_index('ix_users_email', 'users', ['email'])


def downgrade() -> None:
    """Rollback migration."""
    op.drop_index('ix_users_email', table_name='users')
    op.drop_table('users')
```

### Migration Best Practices

1. **Number migrations**: Use `001_`, `002_`, `003_` prefix for easy ordering
2. **Descriptive names**: Clearly describe what the migration does
3. **Always test downgrade**: Ensure rollback works correctly
4. **Small migrations**: One logical change per migration
5. **Add indexes**: Performance-critical indexes in separate migration

---

## CLI Tools

### CLI Structure

**File**: `app/cli.py`

```python
import argparse
import sys
from flask import Flask

from app import create_app
from app.database import (
    upgrade_database,
    get_current_revision,
    get_pending_migrations,
)


def create_parser() -> argparse.ArgumentParser:
    """Create CLI argument parser."""
    parser = argparse.ArgumentParser(
        description="Application CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # upgrade-db command
    upgrade_parser = subparsers.add_parser(
        "upgrade-db",
        help="Apply database migrations",
    )
    upgrade_parser.add_argument(
        "--recreate",
        action="store_true",
        help="Drop all tables and recreate from scratch",
    )
    upgrade_parser.add_argument(
        "--yes-i-am-sure",
        action="store_true",
        help="Required confirmation for --recreate",
    )

    # load-test-data command
    load_parser = subparsers.add_parser(
        "load-test-data",
        help="Load fixed test dataset",
    )
    load_parser.add_argument(
        "--yes-i-am-sure",
        action="store_true",
        help="Required confirmation",
    )

    return parser


def handle_upgrade_db(app: Flask, recreate: bool, confirmed: bool):
    """Handle upgrade-db command."""
    with app.app_context():
        # Safety check
        if recreate and not confirmed:
            print("❌ --recreate requires --yes-i-am-sure flag")
            sys.exit(1)

        # Show status
        current = get_current_revision()
        pending = get_pending_migrations()

        print(f"📊 Current revision: {current or 'none'}")
        print(f"📊 Pending migrations: {len(pending)}")

        # Apply migrations
        applied = upgrade_database(recreate=recreate)

        if applied:
            print(f"✅ Applied {len(applied)} migration(s)")
            for revision, description in applied:
                print(f"   • {revision}: {description}")
        else:
            print("✅ Database is up to date")


def main():
    """CLI entry point."""
    parser = create_parser()
    args = parser.parse_args()

    # Create app
    app = create_app()

    # Dispatch command
    if args.command == "upgrade-db":
        handle_upgrade_db(app, args.recreate, args.yes_i_am_sure)
    elif args.command == "load-test-data":
        handle_load_test_data(app, args.yes_i_am_sure)
    else:
        parser.print_help()
        sys.exit(1)

    sys.exit(0)
```

### CLI Usage

```bash
# Apply pending migrations
poetry run python -m app.cli upgrade-db

# Recreate database from scratch
poetry run python -m app.cli upgrade-db --recreate --yes-i-am-sure

# Load test data
poetry run python -m app.cli load-test-data --yes-i-am-sure
```

---

## Configuration Management

### Pydantic Settings

**File**: `app/config.py`

```python
from functools import lru_cache
from pathlib import Path
from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",  # Ignore unknown variables
    )

    # Flask settings
    SECRET_KEY: str = Field(
        default="dev-secret-key-CHANGE-IN-PRODUCTION",
        description="Flask secret key for sessions"
    )
    FLASK_ENV: str = Field(default="development")
    DEBUG: bool = Field(default=True)
    TESTING: bool = Field(default=False)

    # Database settings
    DATABASE_URL: str = Field(
        default="postgresql+psycopg://user:pass@localhost:5432/dbname",
        description="Database connection string"
    )

    # CORS settings
    CORS_ORIGINS: list[str] = Field(
        default=["http://localhost:3000"],
        description="Allowed CORS origins"
    )

    # Observability
    LOG_LEVEL: str = Field(default="INFO")

    # Graceful shutdown
    GRACEFUL_SHUTDOWN_TIMEOUT: int = Field(
        default=600,
        description="Timeout in seconds for graceful shutdown"
    )

    @model_validator(mode="after")
    def apply_environment_defaults(self):
        """Apply environment-specific configuration."""
        if self.FLASK_ENV == "production":
            self.DEBUG = False

        if self.FLASK_ENV == "testing":
            self.TESTING = True

        return self

    @property
    def SQLALCHEMY_DATABASE_URI(self) -> str:
        """Alias for Flask-SQLAlchemy compatibility."""
        return self.DATABASE_URL

    @property
    def is_testing(self) -> bool:
        """Check if running in test mode."""
        return self.FLASK_ENV == "testing"

    @property
    def is_production(self) -> bool:
        """Check if running in production."""
        return self.FLASK_ENV == "production"


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
```

### Environment Files

**`.env.example`**:
```bash
# Flask
SECRET_KEY=your-secret-key-here
FLASK_ENV=development
DEBUG=True

# Database
DATABASE_URL=postgresql+psycopg://user:password@localhost:5432/myapp

# CORS
CORS_ORIGINS=["http://localhost:3000", "http://localhost:8080"]

# Logging
LOG_LEVEL=INFO
```

**`.env.test`**:
```bash
# Testing overrides
DATABASE_URL=sqlite:///:memory:
FLASK_ENV=testing
DEBUG=False
```

---

## Application Factory

### Custom Flask Class

**File**: `app/app.py`

```python
from flask import Flask
from app.services.container import ServiceContainer


class App(Flask):
    """Custom Flask application class with type hints."""

    container: ServiceContainer
```

### Application Factory

**File**: `app/__init__.py`

```python
from flask import Flask
from flask_cors import CORS

from app.app import App
from app.config import Settings, get_settings
from app.extensions import db


def create_app(settings: Settings | None = None) -> App:
    """Create and configure Flask application.

    Args:
        settings: Configuration settings (uses defaults if None)

    Returns:
        Configured Flask application instance
    """
    app = App(__name__)

    # Load configuration
    if settings is None:
        settings = get_settings()
    app.config.from_object(settings)

    # Initialize extensions
    db.init_app(app)

    # Import models to register with SQLAlchemy
    from app import models

    # Configure CORS
    CORS(app, origins=settings.CORS_ORIGINS)

    # Initialize session factory
    with app.app_context():
        from sqlalchemy.orm import Session, sessionmaker

        SessionLocal: sessionmaker[Session] = sessionmaker(
            class_=Session,
            bind=db.engine,
            autoflush=True,
            expire_on_commit=False,
        )

    # Initialize service container
    from app.services.container import ServiceContainer

    container = ServiceContainer()
    container.config.override(settings)
    container.session_maker.override(SessionLocal)

    # Wire container to API modules
    wire_modules = [
        'app.api.users',
        'app.api.items',
        'app.api.health',
    ]
    container.wire(modules=wire_modules)

    app.container = container

    # Setup SpecTree for OpenAPI
    from app.utils.spectree_config import configure_spectree
    configure_spectree(app)

    # Register error handlers
    from app.utils.flask_error_handlers import register_error_handlers
    register_error_handlers(app)

    # Register blueprints
    from app.api import api_bp
    app.register_blueprint(api_bp)

    # Request ID tracking
    from flask_log_request_id import RequestID
    RequestID(app)

    # Automatic session management
    @app.teardown_request
    def close_session(exc):
        try:
            db_session = container.db_session()
            needs_rollback = db_session.info.get('needs_rollback', False)

            if exc or needs_rollback:
                db_session.rollback()
            else:
                db_session.commit()

            db_session.info.pop('needs_rollback', None)
            db_session.close()
        finally:
            container.db_session.reset()

    return app
```

---

## Observability & Metrics

### Metrics Service

**File**: `app/services/metrics_service.py`

```python
import threading
import time
from prometheus_client import Counter, Gauge, Histogram, generate_latest


class MetricsService:
    """Service for Prometheus metrics collection."""

    def __init__(self, container: "ServiceContainer"):
        self.container = container
        self._update_thread = None
        self._stop_event = threading.Event()

        # Initialize metrics
        self.initialize_metrics()

    def initialize_metrics(self):
        """Create Prometheus metric objects."""
        # Gauges - current state
        self.users_total = Gauge(
            'app_users_total',
            'Total number of registered users'
        )

        # Counters - cumulative totals
        self.requests_total = Counter(
            'app_requests_total',
            'Total HTTP requests',
            ['method', 'endpoint', 'status']
        )

        # Histograms - distributions
        self.request_duration = Histogram(
            'app_request_duration_seconds',
            'HTTP request duration',
            ['method', 'endpoint']
        )

    def update_user_metrics(self):
        """Update user count metric."""
        session = self.container.db_session()
        try:
            count = session.query(User).count()
            self.users_total.set(count)
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            self.container.db_session.reset()

    def get_metrics_text(self) -> str:
        """Return Prometheus metrics in text format."""
        return generate_latest().decode('utf-8')
```

### Metrics Endpoint

**File**: `app/api/metrics.py`

```python
from flask import Blueprint, Response
from dependency_injector.wiring import Provide, inject
from app.services.container import ServiceContainer

metrics_bp = Blueprint("metrics", __name__, url_prefix="/metrics")


@metrics_bp.route("", methods=["GET"])
@inject
def get_metrics(metrics_service=Provide[ServiceContainer.metrics_service]):
    """Prometheus metrics endpoint."""
    metrics_text = metrics_service.get_metrics_text()
    return Response(metrics_text, mimetype='text/plain')
```

---

## Graceful Shutdown

**File**: `app/utils/shutdown_coordinator.py`

```python
import signal
import threading
import time
from enum import Enum


class LifetimeEvent(str, Enum):
    """Lifecycle events for services."""
    PREPARE_SHUTDOWN = "prepare-shutdown"
    SHUTDOWN = "shutdown"
    AFTER_SHUTDOWN = "after-shutdown"


class ShutdownCoordinator:
    """Coordinator for graceful application shutdown."""

    def __init__(self, graceful_shutdown_timeout: int):
        self._timeout = graceful_shutdown_timeout
        self._shutting_down = False
        self._lock = threading.RLock()
        self._notifications = []
        self._waiters = {}

    def initialize(self) -> None:
        """Setup signal handlers."""
        signal.signal(signal.SIGTERM, self._handle_shutdown_signal)
        signal.signal(signal.SIGINT, self._handle_shutdown_signal)

    def register_lifetime_notification(self, callback):
        """Register callback for lifecycle events."""
        with self._lock:
            self._notifications.append(callback)

    def register_shutdown_waiter(self, name: str, handler):
        """Register blocking shutdown handler."""
        with self._lock:
            self._waiters[name] = handler

    def is_shutting_down(self) -> bool:
        """Check if shutdown initiated."""
        with self._lock:
            return self._shutting_down

    def _handle_shutdown_signal(self, signum: int, frame):
        """SIGTERM/SIGINT handler."""
        with self._lock:
            if self._shutting_down:
                return
            self._shutting_down = True

        # Phase 1: Notify services to stop new work
        for callback in self._notifications:
            try:
                callback(LifetimeEvent.PREPARE_SHUTDOWN)
            except Exception:
                pass

        # Phase 2: Wait for active work to complete
        start_time = time.perf_counter()
        for name, waiter in self._waiters.items():
            remaining = self._timeout - (time.perf_counter() - start_time)
            if remaining <= 0:
                break
            waiter(remaining)

        # Phase 3: Final cleanup
        for callback in self._notifications:
            try:
                callback(LifetimeEvent.SHUTDOWN)
            except Exception:
                pass
```

---

## Development Workflow

### Initial Setup

```bash
# Clone repository
git clone <repo-url>
cd project

# Install dependencies
poetry install

# Setup environment
cp .env.example .env
# Edit .env with your configuration

# Initialize database
poetry run python -m app.cli upgrade-db

# Optional: Load test data
poetry run python -m app.cli load-test-data --yes-i-am-sure
```

### Running Development Server

**File**: `run.py`

```python
from app import create_app

if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=5000, debug=True)
```

```bash
# Run development server
poetry run python run.py

# Access application
# API: http://localhost:5000/api/
# OpenAPI docs: http://localhost:5000/api/docs/swagger/
# Health check: http://localhost:5000/api/health
```

### Code Quality

```bash
# Linting
poetry run ruff check .
poetry run ruff check . --fix  # Auto-fix

# Type checking
poetry run mypy .

# Run tests
poetry run pytest

# Run tests with coverage
poetry run pytest --cov=app --cov-report=html
# View coverage: open htmlcov/index.html
```

### Adding a New Feature

1. **Model** (`app/models/feature.py`)
2. **Migration** (`poetry run alembic revision --autogenerate -m "add feature"`)
3. **Service** (`app/services/feature_service.py`)
4. **Schemas** (`app/schemas/feature.py`)
5. **API** (`app/api/features.py`)
6. **Tests** (`tests/services/test_feature_service.py`, `tests/api/test_features_api.py`)
7. **Update container** (`app/services/container.py`)
8. **Wire module** (`app/__init__.py`)

---

## Setup Checklist

Use this checklist when setting up a new project:

### Project Structure
- [ ] Create directory structure (`app/`, `tests/`, `alembic/`)
- [ ] Initialize Poetry (`poetry init`)
- [ ] Add core dependencies to `pyproject.toml`
- [ ] Create `.gitignore` (Python, virtual envs, `.env`)

### Core Files
- [ ] `app/extensions.py` - SQLAlchemy initialization
- [ ] `app/config.py` - Pydantic Settings
- [ ] `app/exceptions.py` - Domain exceptions
- [ ] `app/app.py` - Custom Flask class
- [ ] `app/__init__.py` - Application factory
- [ ] `app/services/base.py` - BaseService class
- [ ] `app/services/container.py` - DI container
- [ ] `app/utils/error_handling.py` - Error decorator
- [ ] `app/utils/flask_error_handlers.py` - Flask error handlers
- [ ] `app/utils/spectree_config.py` - OpenAPI configuration

### Database
- [ ] Initialize Alembic (`poetry run alembic init alembic`)
- [ ] Configure `alembic/env.py`
- [ ] Create `app/database.py` utilities
- [ ] Create initial migration

### Testing
- [ ] `tests/conftest.py` - Core fixtures
- [ ] `tests/testing_utils.py` - Test utilities
- [ ] Configure pytest in `pyproject.toml`
- [ ] Setup coverage configuration

### CLI
- [ ] `app/cli.py` - CLI commands
- [ ] Add `upgrade-db` command
- [ ] Add `load-test-data` command

### Configuration
- [ ] `.env.example` - Example environment file
- [ ] `.env.test` - Testing environment
- [ ] Create `.env` (not committed)

### Development
- [ ] `run.py` - Development server
- [ ] Configure ruff in `pyproject.toml`
- [ ] Configure mypy in `pyproject.toml`
- [ ] Create `README.md`

### First Feature
- [ ] Create first model
- [ ] Create first service
- [ ] Create first API endpoint
- [ ] Write tests
- [ ] Verify OpenAPI docs work

---

## Summary

This architecture provides:

- **Clear separation of concerns** through layered architecture
- **Type safety** with Pydantic and SQLAlchemy 2.0
- **Testability** via dependency injection and database cloning
- **Maintainability** through consistent patterns
- **Observability** with Prometheus metrics and request tracking
- **Reliability** with graceful shutdown and error handling
- **Developer experience** with automatic OpenAPI docs and CLI tools

Follow these patterns consistently to build a robust, scalable Flask backend application.
