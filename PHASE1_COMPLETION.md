# AgentForge - Phase 1 Completion Document

**Version:** 1.0  
**Date:** February 12, 2026  
**Purpose:** Bridge the gap from "code written" to "production ready"

This document covers the **REMAINING Phase 1 work** to integrate all components, test end-to-end flows, and prepare for production launch.

---

## Overview

**Status:** Code written, needs integration and testing  
**Goal:** Production-ready MVP with core features  
**Timeline:** 2-3 weeks  
**Total Tasks:** 52 tasks across 6 categories

### Task Breakdown by Category

| Category | Tasks | Est. Hours | Priority |
|----------|-------|------------|----------|
| 1. Database Setup | 7 | 18-22 | P0 |
| 2. Docker & Local Dev | 7 | 20-24 | P0 |
| 3. Backend Integration | 11 | 32-38 | P0 |
| 4. Frontend Integration | 10 | 28-34 | P0 |
| 5. End-to-End Testing | 8 | 24-30 | P0 |
| 6. Pre-Launch Checklist | 9 | 28-36 | P1 |
| **TOTAL** | **52** | **150-184** | **~3 weeks** |

---

## 1. Database Setup (7 tasks, 18-22 hours)

### TASK-P1C-001: Initialize Alembic Migration System

**Type:** Infra  
**Priority:** P0 (blocker)  
**Estimate:** 2 hours  
**Dependencies:** None

**Description:**
Set up Alembic for database migrations with proper configuration for multiple environments.

**Acceptance Criteria:**
- [ ] Alembic initialized in `backend/` directory
- [ ] `alembic.ini` configured with database URL from env vars
- [ ] `alembic/env.py` imports all SQLAlchemy models
- [ ] `alembic/versions/` directory created
- [ ] `.env` template includes `DATABASE_URL`
- [ ] Migration templates configured

**Technical Notes:**
- Run: `alembic init alembic`
- Update `alembic.ini`: `sqlalchemy.url = ${DATABASE_URL}`
- In `env.py`, import: `from app.db.base import Base` and set `target_metadata = Base.metadata`
- Add to `.gitignore`: `alembic/versions/*.pyc`

**Files to Create/Modify:**
- `backend/alembic.ini`
- `backend/alembic/env.py`
- `backend/alembic/script.py.mako`
- `backend/.env.example`

---

### TASK-P1C-002: Generate Initial Database Migration

**Type:** Backend  
**Priority:** P0 (blocker)  
**Estimate:** 3 hours  
**Dependencies:** TASK-P1C-001

**Description:**
Create the initial migration that sets up all database tables, constraints, and indexes.

**Acceptance Criteria:**
- [ ] Migration generated with all tables from models
- [ ] All foreign key constraints included
- [ ] All indexes created (see list below)
- [ ] Enum types properly defined
- [ ] Migration tested on fresh database
- [ ] Migration rollback tested

**Technical Notes:**
- Run: `alembic revision --autogenerate -m "Initial schema"`
- Review generated migration carefully
- Add manual indexes for:
  - `users.clerk_id` (unique)
  - `users.email`
  - `files.vector_status`
  - `chat_sessions.user_id, last_message_at` (composite)
  - `chat_messages.session_id, created_at` (composite)
  - `usage.user_id, date` (composite, unique)

**Files to Create/Modify:**
- `backend/alembic/versions/001_initial_schema.py`

---

### TASK-P1C-003: Create Database Seed Script

**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 3 hours  
**Dependencies:** TASK-P1C-002

**Description:**
Create script to seed database with pre-built agent templates and sample data for development.

**Acceptance Criteria:**
- [ ] Script creates 3 pre-built agent templates (PDF Analyzer, Hindi Assistant, Data Analyst)
- [ ] Script is idempotent (safe to run multiple times)
- [ ] Script can be run via: `python scripts/seed_data.py`
- [ ] Includes optional test user creation
- [ ] Includes sample workspace/folder structure for testing
- [ ] Logs all operations clearly

**Technical Notes:**
- Store templates as JSON in `backend/data/agent_templates.json`
- Check for existing templates before inserting
- Use transactions for atomic operations
- Template IDs should be stable across runs

**Files to Create/Modify:**
- `backend/scripts/seed_data.py`
- `backend/data/agent_templates.json`
- `backend/scripts/__init__.py`

---

### TASK-P1C-004: Add Database Indexes for Performance

**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 2 hours  
**Dependencies:** TASK-P1C-002

**Description:**
Create migration to add performance indexes on frequently queried columns.

**Acceptance Criteria:**
- [ ] Index on `workspaces.user_id`
- [ ] Index on `folders.workspace_id`
- [ ] Index on `files.folder_id`
- [ ] Index on `agents.workspace_id`
- [ ] Composite index on `chat_sessions (user_id, last_message_at DESC)`
- [ ] Composite index on `chat_messages (session_id, created_at ASC)`
- [ ] Index on `integrations.user_id`
- [ ] Migration tested with EXPLAIN ANALYZE

**Technical Notes:**
- Run: `alembic revision -m "Add performance indexes"`
- Use `CREATE INDEX CONCURRENTLY` for production (add manually)
- Test query performance before/after
- Document expected query patterns

**Files to Create/Modify:**
- `backend/alembic/versions/002_add_performance_indexes.py`

---

### TASK-P1C-005: Configure Database Connection Pooling

**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 2 hours  
**Dependencies:** TASK-P1C-001

**Description:**
Configure SQLAlchemy connection pooling with proper settings for production.

**Acceptance Criteria:**
- [ ] Pool size configured (default: 20)
- [ ] Max overflow configured (default: 10)
- [ ] Pool timeout configured (default: 30s)
- [ ] Pool recycle configured (default: 3600s)
- [ ] Pool pre-ping enabled
- [ ] All settings configurable via environment variables
- [ ] Connection pool monitoring added to health check

**Technical Notes:**
- Update `app/db/session.py`
- Settings:
  ```python
  pool_size=20,
  max_overflow=10,
  pool_timeout=30,
  pool_recycle=3600,
  pool_pre_ping=True
  ```
- Add env vars: `DB_POOL_SIZE`, `DB_MAX_OVERFLOW`, etc.

**Files to Create/Modify:**
- `backend/app/db/session.py`
- `backend/app/core/config.py`
- `backend/.env.example`

---

### TASK-P1C-006: Create Database Reset Script

**Type:** Infra  
**Priority:** P2 (medium)  
**Estimate:** 2 hours  
**Dependencies:** TASK-P1C-002, TASK-P1C-003

**Description:**
Create script to reset database to clean state for development/testing.

**Acceptance Criteria:**
- [ ] Script drops all tables
- [ ] Script runs migrations from scratch
- [ ] Script seeds data
- [ ] Script asks for confirmation before proceeding
- [ ] Script backs up existing data (optional flag)
- [ ] Works with: `./scripts/reset_db.sh`

**Technical Notes:**
- Use `alembic downgrade base` then `alembic upgrade head`
- Add flag: `--no-seed` to skip seeding
- Add flag: `--backup` to create SQL dump first
- Color-coded output (warnings in red)

**Files to Create/Modify:**
- `backend/scripts/reset_db.sh`
- `backend/scripts/reset_db.py` (Python alternative)

---

### TASK-P1C-007: Implement Database Health Check

**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 2 hours  
**Dependencies:** TASK-P1C-005

**Description:**
Add database connectivity and health check to `/health` endpoint.

**Acceptance Criteria:**
- [ ] Health check attempts database query
- [ ] Returns connection pool stats
- [ ] Returns migration status (current revision)
- [ ] Responds within 5 seconds
- [ ] Handles database down gracefully
- [ ] Includes in main health endpoint response

**Technical Notes:**
- Query: `SELECT 1` to test connectivity
- Get pool stats from `engine.pool.status()`
- Get current migration: `alembic current`
- Return:
  ```json
  {
    "database": {
      "status": "healthy",
      "pool_size": 5,
      "pool_overflow": 0,
      "migration": "abc123"
    }
  }
  ```

**Files to Create/Modify:**
- `backend/app/api/v1/health.py`
- `backend/app/services/health_service.py`

---

## 2. Docker & Local Dev (7 tasks, 20-24 hours)

### TASK-P1C-008: Create Complete docker-compose.yml

**Type:** Infra  
**Priority:** P0 (blocker)  
**Estimate:** 4 hours  
**Dependencies:** None

**Description:**
Create full-stack docker-compose with PostgreSQL, Qdrant, Redis, backend, frontend, and Celery.

**Acceptance Criteria:**
- [ ] All services defined: postgres, qdrant, redis, backend, celery, frontend
- [ ] Proper health checks for all services
- [ ] Volume mounts for persistence
- [ ] Network configuration for inter-service communication
- [ ] Environment variable management
- [ ] Service dependencies properly configured
- [ ] Works with: `docker-compose up -d`

**Technical Notes:**
- Place in root directory: `docker-compose.yml`
- Use named volumes: `postgres_data`, `qdrant_data`, `redis_data`
- Backend mounts code for hot reload
- Frontend mounts code for hot reload
- All services in same network
- Reference: DEVOPS_GUIDE.md Section 1.4

**Files to Create/Modify:**
- `docker-compose.yml` (root)
- `docker-compose.override.yml` (local overrides)

---

### TASK-P1C-009: Create Backend Dockerfile

**Type:** Infra  
**Priority:** P0 (blocker)  
**Estimate:** 3 hours  
**Dependencies:** None

**Description:**
Create production-ready multi-stage Dockerfile for FastAPI backend.

**Acceptance Criteria:**
- [ ] Multi-stage build (builder + runtime)
- [ ] Python 3.11-slim base image
- [ ] All dependencies installed
- [ ] Non-root user created
- [ ] Health check included
- [ ] Optimized layer caching
- [ ] Image size < 500MB

**Technical Notes:**
- Use multi-stage to reduce size
- Install system deps: `gcc`, `postgresql-client`
- Create user: `useradd -m -u 1000 appuser`
- Copy only requirements first for caching
- EXPOSE 8000
- CMD: `["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]`

**Files to Create/Modify:**
- `backend/Dockerfile`
- `backend/.dockerignore`

---

### TASK-P1C-010: Create Frontend Dockerfile

**Type:** Infra  
**Priority:** P0 (blocker)  
**Estimate:** 3 hours  
**Dependencies:** None

**Description:**
Create production and development Dockerfiles for Next.js frontend.

**Acceptance Criteria:**
- [ ] Production Dockerfile with multi-stage build
- [ ] Development Dockerfile for hot reload
- [ ] Node 20-alpine base image
- [ ] All dependencies installed
- [ ] Build artifacts optimized
- [ ] Image size < 300MB (production)
- [ ] Environment variables passed correctly

**Technical Notes:**
- Production: Build static assets, serve with standalone server
- Development: Mount source, run `npm run dev`
- Use `.dockerignore` to exclude `node_modules`, `.next`
- Production CMD: `["node", "server.js"]`
- Dev CMD: `["npm", "run", "dev"]`

**Files to Create/Modify:**
- `frontend/Dockerfile` (production)
- `frontend/Dockerfile.dev` (development)
- `frontend/.dockerignore`

---

### TASK-P1C-011: Create Local Dev Start Script

**Type:** Infra  
**Priority:** P1 (high)  
**Estimate:** 2 hours  
**Dependencies:** TASK-P1C-008

**Description:**
Create convenience script to start entire local development environment.

**Acceptance Criteria:**
- [ ] Script checks for Docker running
- [ ] Script checks for .env files
- [ ] Script starts all Docker services
- [ ] Script waits for services to be healthy
- [ ] Script runs database migrations
- [ ] Script seeds data (optional flag)
- [ ] Provides URLs to access services

**Technical Notes:**
- Bash script: `scripts/dev_start.sh`
- Check Docker: `docker info`
- Wait for health: `docker-compose ps` and parse
- Run migrations: `docker-compose exec backend alembic upgrade head`
- Output URLs: Frontend (3000), Backend (8000), Qdrant (6333)

**Files to Create/Modify:**
- `scripts/dev_start.sh`
- `scripts/dev_stop.sh`
- `README.md` (add quick start instructions)

---

### TASK-P1C-012: Configure Hot Reload for Backend

**Type:** Infra  
**Priority:** P1 (high)  
**Estimate:** 2 hours  
**Dependencies:** TASK-P1C-008, TASK-P1C-009

**Description:**
Ensure backend code changes auto-reload in Docker during development.

**Acceptance Criteria:**
- [ ] Volume mount for `backend/app` directory
- [ ] Uvicorn runs with `--reload` flag
- [ ] Changes to .py files trigger reload
- [ ] Reload time < 3 seconds
- [ ] No permission issues with mounted files
- [ ] Works on macOS, Linux, and Windows (WSL)

**Technical Notes:**
- In `docker-compose.yml`, mount: `./backend:/app`
- Command: `uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload`
- For macOS: Consider `:cached` flag for performance
- Watch excludes: `__pycache__`, `*.pyc`, `.pytest_cache`

**Files to Create/Modify:**
- `docker-compose.yml`
- `backend/Dockerfile` (dev command)

---

### TASK-P1C-013: Configure Hot Reload for Frontend

**Type:** Infra  
**Priority:** P1 (high)  
**Estimate:** 2 hours  
**Dependencies:** TASK-P1C-008, TASK-P1C-010

**Description:**
Ensure frontend code changes auto-reload in Docker with Fast Refresh.

**Acceptance Criteria:**
- [ ] Volume mount for `frontend/` directory
- [ ] Next.js Fast Refresh working
- [ ] Changes to .tsx/.ts files trigger reload
- [ ] Reload time < 2 seconds
- [ ] CSS changes hot-reload without full refresh
- [ ] `node_modules` excluded from mount

**Technical Notes:**
- In `docker-compose.yml`, mount: `./frontend:/app`
- Exclude: `/app/node_modules`, `/app/.next`
- Set env: `WATCHPACK_POLLING=true` for Windows/macOS
- Command: `npm run dev`

**Files to Create/Modify:**
- `docker-compose.yml`
- `frontend/next.config.js` (add webpack polling if needed)

---

### TASK-P1C-014: Create Environment Management Script

**Type:** Infra  
**Priority:** P2 (medium)  
**Estimate:** 2 hours  
**Dependencies:** TASK-P1C-001

**Description:**
Create script to validate and manage environment variables across environments.

**Acceptance Criteria:**
- [ ] Script validates all required env vars are set
- [ ] Script checks for missing variables
- [ ] Script can copy `.env.example` to `.env`
- [ ] Script can switch between environments (dev/staging/prod)
- [ ] Script prints current configuration (masked secrets)
- [ ] Works with: `./scripts/check_env.sh`

**Technical Notes:**
- Parse `.env.example` for required vars
- Check if vars exist in current environment
- Mask secrets in output: `AWS_SECRET_ACCESS_KEY=***`
- Support commands: `check`, `copy`, `switch <env>`, `show`

**Files to Create/Modify:**
- `scripts/check_env.sh`
- `scripts/env_manager.py` (Python alternative)

---

## 3. Backend Integration (11 tasks, 32-38 hours)

### TASK-P1C-015: Wire All API Routers in main.py

**Type:** Backend  
**Priority:** P0 (blocker)  
**Estimate:** 2 hours  
**Dependencies:** None

**Description:**
Register all API routers in FastAPI app with proper prefixes and tags.

**Acceptance Criteria:**
- [ ] All routers imported in `app/main.py`
- [ ] Routers registered with `app.include_router()`
- [ ] Proper URL prefixes: `/api/v1/workspaces`, `/api/v1/agents`, etc.
- [ ] Tags assigned for OpenAPI docs grouping
- [ ] Router order optimized for performance
- [ ] Health endpoint at root: `/health`

**Technical Notes:**
- Import from: `app.api.v1.auth`, `app.api.v1.workspaces`, etc.
- Prefix all with `/api/v1` except health
- Tags: `["Authentication"]`, `["Workspaces"]`, `["Files"]`, etc.
- Order: auth first, then resources

**Files to Create/Modify:**
- `backend/app/main.py`
- `backend/app/api/v1/router.py` (consolidate imports)

---

### TASK-P1C-016: Implement Dependency Injection for Database

**Type:** Backend  
**Priority:** P0 (blocker)  
**Estimate:** 3 hours  
**Dependencies:** TASK-P1C-005

**Description:**
Set up FastAPI dependency injection for database sessions.

**Acceptance Criteria:**
- [ ] `get_db()` dependency function created
- [ ] Yields SQLAlchemy session
- [ ] Session closes after request (finally block)
- [ ] All endpoints use `db: Session = Depends(get_db)`
- [ ] Transactions commit on success, rollback on error
- [ ] No session leaks

**Technical Notes:**
- In `app/api/deps.py`:
  ```python
  def get_db():
      db = SessionLocal()
      try:
          yield db
      finally:
          db.close()
  ```
- Update all endpoints to inject `db`

**Files to Create/Modify:**
- `backend/app/api/deps.py`
- All endpoint files: `app/api/v1/*.py`

---

### TASK-P1C-017: Implement Authentication Dependency

**Type:** Backend  
**Priority:** P0 (blocker)  
**Estimate:** 3 hours  
**Dependencies:** TASK-P1C-016

**Description:**
Create dependency to verify JWT tokens and extract current user.

**Acceptance Criteria:**
- [ ] `get_current_user()` dependency function created
- [ ] Verifies Clerk JWT token from Authorization header
- [ ] Extracts user ID from token
- [ ] Fetches User from database
- [ ] Returns User object
- [ ] Returns 401 if token invalid/missing
- [ ] All protected endpoints use this dependency

**Technical Notes:**
- In `app/api/deps.py`:
  ```python
  async def get_current_user(
      authorization: str = Header(...),
      db: Session = Depends(get_db)
  ) -> User:
      # Verify JWT with Clerk
      # Extract clerk_id
      # Fetch user from DB
      # Return user
  ```
- Use `python-jose` or Clerk SDK for verification

**Files to Create/Modify:**
- `backend/app/api/deps.py`
- `backend/app/core/security.py` (JWT verification logic)

---

### TASK-P1C-018: Add Global Error Handling Middleware

**Type:** Backend  
**Priority:** P0 (blocker)  
**Estimate:** 3 hours  
**Dependencies:** TASK-P1C-015

**Description:**
Implement middleware to catch and handle all unhandled exceptions.

**Acceptance Criteria:**
- [ ] Catches all unhandled exceptions
- [ ] Returns consistent error response format
- [ ] Logs errors with full traceback
- [ ] Hides internal details in production
- [ ] Returns appropriate HTTP status codes
- [ ] Includes request ID for debugging

**Technical Notes:**
- Create exception handler middleware
- Error response format:
  ```json
  {
    "error": {
      "code": "INTERNAL_ERROR",
      "message": "An unexpected error occurred",
      "request_id": "abc123",
      "details": {} // Only in development
    }
  }
  ```
- Register in `app/main.py` with `@app.exception_handler(Exception)`

**Files to Create/Modify:**
- `backend/app/core/exceptions.py`
- `backend/app/core/middleware.py`
- `backend/app/main.py`

---

### TASK-P1C-019: Add Request Validation Middleware

**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 2 hours  
**Dependencies:** TASK-P1C-018

**Description:**
Add middleware to validate request size, content type, and rate limits.

**Acceptance Criteria:**
- [ ] Validates Content-Type for POST/PUT requests
- [ ] Enforces max request body size (10MB default)
- [ ] Validates JSON payloads
- [ ] Returns 400 for invalid requests
- [ ] Returns 413 for requests too large
- [ ] Logs validation failures

**Technical Notes:**
- Check `Content-Length` header
- Validate `Content-Type` is JSON for API endpoints
- Limit: 10MB for regular requests, 100MB for file uploads
- Use FastAPI's `Request` and check `body()` size

**Files to Create/Modify:**
- `backend/app/core/middleware.py`
- `backend/app/main.py` (register middleware)

---

### TASK-P1C-020: Implement Response Serialization

**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 3 hours  
**Dependencies:** TASK-P1C-015

**Description:**
Ensure all API responses use Pydantic schemas for consistent serialization.

**Acceptance Criteria:**
- [ ] All endpoints return Pydantic models
- [ ] All endpoints have `response_model` specified
- [ ] Dates serialized in ISO 8601 format
- [ ] UUIDs serialized as strings
- [ ] Enums serialized as strings (not integers)
- [ ] Null values excluded by default

**Technical Notes:**
- Update all endpoints:
  ```python
  @router.get("/workspaces", response_model=List[WorkspaceResponse])
  async def list_workspaces(...):
  ```
- Configure Pydantic:
  ```python
  class Config:
      from_attributes = True
      json_encoders = {
          datetime: lambda v: v.isoformat(),
          UUID: lambda v: str(v)
      }
  ```

**Files to Create/Modify:**
- All schema files: `backend/app/schemas/*.py`
- All endpoint files: `backend/app/api/v1/*.py`

---

### TASK-P1C-021: Add Health Check Endpoint

**Type:** Backend  
**Priority:** P0 (blocker)  
**Estimate:** 2 hours  
**Dependencies:** TASK-P1C-007

**Description:**
Create comprehensive health check endpoint for monitoring.

**Acceptance Criteria:**
- [ ] Endpoint: `GET /health`
- [ ] No authentication required
- [ ] Checks database connectivity
- [ ] Checks Qdrant connectivity
- [ ] Checks Redis connectivity (if Celery enabled)
- [ ] Returns service version
- [ ] Response time < 5 seconds
- [ ] Returns 200 if healthy, 503 if any service down

**Technical Notes:**
- Response format:
  ```json
  {
    "status": "healthy",
    "version": "1.0.0",
    "timestamp": "2026-02-12T10:00:00Z",
    "services": {
      "database": "healthy",
      "qdrant": "healthy",
      "redis": "healthy"
    }
  }
  ```

**Files to Create/Modify:**
- `backend/app/api/v1/health.py`
- `backend/app/main.py` (register router)

---

### TASK-P1C-022: Configure Structured Logging

**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 4 hours  
**Dependencies:** TASK-P1C-018

**Description:**
Set up structured JSON logging for production with request tracking.

**Acceptance Criteria:**
- [ ] All logs output as JSON in production
- [ ] Human-readable logs in development
- [ ] Request ID tracked throughout request lifecycle
- [ ] Log levels configurable via env var
- [ ] Logs include: timestamp, level, message, context
- [ ] Sensitive data (passwords, tokens) never logged

**Technical Notes:**
- Use `structlog` or Python `logging` with JSON formatter
- Log levels: DEBUG, INFO, WARNING, ERROR, CRITICAL
- Add middleware to generate request ID
- Format:
  ```json
  {
    "timestamp": "2026-02-12T10:00:00Z",
    "level": "INFO",
    "message": "Request completed",
    "request_id": "abc123",
    "method": "POST",
    "path": "/api/v1/chat",
    "status": 200,
    "duration_ms": 145
  }
  ```

**Files to Create/Modify:**
- `backend/app/core/logging.py`
- `backend/app/core/middleware.py` (request logging)
- `backend/app/main.py` (configure logging)

---

### TASK-P1C-023: Configure CORS Settings

**Type:** Backend  
**Priority:** P0 (blocker)  
**Estimate:** 2 hours  
**Dependencies:** TASK-P1C-015

**Description:**
Configure CORS middleware with proper settings for frontend access.

**Acceptance Criteria:**
- [ ] CORS middleware enabled
- [ ] Allowed origins configurable via env var
- [ ] Supports credentials (cookies)
- [ ] Allowed methods: GET, POST, PUT, PATCH, DELETE, OPTIONS
- [ ] Allowed headers: Authorization, Content-Type
- [ ] Preflight requests handled correctly
- [ ] Works with development (localhost) and production domains

**Technical Notes:**
- Use FastAPI's `CORSMiddleware`
- Env var: `CORS_ORIGINS=http://localhost:3000,https://agentforge.com`
- Settings:
  ```python
  allow_credentials=True,
  allow_methods=["*"],
  allow_headers=["*"],
  max_age=3600
  ```

**Files to Create/Modify:**
- `backend/app/main.py`
- `backend/app/core/config.py` (CORS_ORIGINS setting)

---

### TASK-P1C-024: Implement Request ID Middleware

**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 2 hours  
**Dependencies:** TASK-P1C-022

**Description:**
Add middleware to generate and track unique request IDs.

**Acceptance Criteria:**
- [ ] Generates UUID for each request
- [ ] Adds `X-Request-ID` header to response
- [ ] Accepts incoming `X-Request-ID` if provided
- [ ] Stores request ID in context for logging
- [ ] Accessible in all endpoints and error handlers

**Technical Notes:**
- Generate UUID: `str(uuid.uuid4())`
- Store in `contextvars.ContextVar` for access anywhere
- Add to all log entries
- Return in response headers

**Files to Create/Modify:**
- `backend/app/core/middleware.py`
- `backend/app/core/context.py` (ContextVar storage)
- `backend/app/main.py` (register middleware)

---

### TASK-P1C-025: Add API Rate Limiting

**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 4 hours  
**Dependencies:** TASK-P1C-017

**Description:**
Implement rate limiting based on user plan (Free: 20/day, Starter: 200/day, etc.).

**Acceptance Criteria:**
- [ ] Rate limits enforced per user per day
- [ ] Limits based on user plan
- [ ] Returns 429 when limit exceeded
- [ ] Response includes rate limit headers: `X-RateLimit-Limit`, `X-RateLimit-Remaining`
- [ ] Redis-based for distributed systems
- [ ] Excludes health check endpoint

**Technical Notes:**
- Use Redis for rate limit counters
- Key format: `ratelimit:{user_id}:{date}`
- Plan limits:
  - Free: 20 messages/day
  - Starter: 200 messages/day
  - Pro: Unlimited
- Headers:
  ```
  X-RateLimit-Limit: 20
  X-RateLimit-Remaining: 15
  X-RateLimit-Reset: 1644681600
  ```

**Files to Create/Modify:**
- `backend/app/core/rate_limit.py`
- `backend/app/api/deps.py` (rate limit dependency)
- `backend/app/api/v1/chat.py` (apply to chat endpoints)

---

## 4. Frontend Integration (10 tasks, 28-34 hours)

### TASK-P1C-026: Set Up API Client with Axios

**Type:** Frontend  
**Priority:** P0 (blocker)  
**Estimate:** 3 hours  
**Dependencies:** None

**Description:**
Create centralized API client with Axios for all backend requests.

**Acceptance Criteria:**
- [ ] Axios instance configured with base URL
- [ ] Auth token automatically added to requests
- [ ] Request/response interceptors for error handling
- [ ] Retry logic for failed requests
- [ ] Timeout configuration (30s default)
- [ ] TypeScript types for all API responses

**Technical Notes:**
- Base URL from env: `process.env.NEXT_PUBLIC_API_URL`
- Auth: Get token from Clerk and add to `Authorization: Bearer {token}`
- Interceptor: Refresh token if 401
- Retry: 3 times with exponential backoff for 5xx errors
- Create typed functions: `api.workspaces.list()`, `api.files.upload()`, etc.

**Files to Create/Modify:**
- `frontend/lib/api/client.ts`
- `frontend/lib/api/workspaces.ts`
- `frontend/lib/api/files.ts`
- `frontend/lib/api/agents.ts`
- `frontend/lib/api/chat.ts`

---

### TASK-P1C-027: Connect All API Endpoints to Frontend

**Type:** Frontend  
**Priority:** P0 (blocker)  
**Estimate:** 4 hours  
**Dependencies:** TASK-P1C-026

**Description:**
Implement API client functions for all backend endpoints with proper TypeScript typing.

**Acceptance Criteria:**
- [ ] All workspace endpoints: list, create, get, delete
- [ ] All folder endpoints: list, create, update, delete
- [ ] All file endpoints: list, upload, download, delete
- [ ] All agent endpoints: list, create, get, update, delete, templates
- [ ] All chat endpoints: sessions, messages, streaming
- [ ] All integration endpoints: list, create, test, delete
- [ ] TypeScript interfaces match backend Pydantic schemas

**Technical Notes:**
- Create types in `frontend/types/api.ts`
- Example:
  ```typescript
  export const workspaceApi = {
    list: () => client.get<Workspace[]>('/api/v1/workspaces'),
    create: (data: WorkspaceCreate) => client.post<Workspace>('/api/v1/workspaces', data),
    // ...
  }
  ```

**Files to Create/Modify:**
- `frontend/lib/api/*.ts` (one file per resource)
- `frontend/types/api.ts`

---

### TASK-P1C-028: Configure Environment Variables

**Type:** Frontend  
**Priority:** P0 (blocker)  
**Estimate:** 2 hours  
**Dependencies:** None

**Description:**
Set up environment variables for all configurations with validation.

**Acceptance Criteria:**
- [ ] `.env.local` template created
- [ ] All required env vars documented
- [ ] Validation function checks for missing vars
- [ ] TypeScript types for env vars
- [ ] Different configs for dev/staging/prod
- [ ] Client-side vars prefixed with `NEXT_PUBLIC_`

**Technical Notes:**
- Required vars:
  - `NEXT_PUBLIC_API_URL`
  - `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY`
  - `CLERK_SECRET_KEY`
  - `NEXT_PUBLIC_ENVIRONMENT`
- Validation in `lib/env.ts`:
  ```typescript
  if (!process.env.NEXT_PUBLIC_API_URL) {
    throw new Error('Missing NEXT_PUBLIC_API_URL')
  }
  ```

**Files to Create/Modify:**
- `frontend/.env.example`
- `frontend/.env.local` (local only, gitignored)
- `frontend/lib/env.ts`

---

### TASK-P1C-029: Implement Global Error Boundary

**Type:** Frontend  
**Priority:** P0 (blocker)  
**Estimate:** 3 hours  
**Dependencies:** TASK-P1C-026

**Description:**
Create React Error Boundary to catch and display errors gracefully.

**Acceptance Criteria:**
- [ ] Error boundary wraps entire app
- [ ] Catches React render errors
- [ ] Displays user-friendly error page
- [ ] Logs errors to console (dev) or Sentry (prod)
- [ ] "Try again" button resets error state
- [ ] Doesn't show stack trace in production

**Technical Notes:**
- Use Next.js error boundary pattern
- Create `app/error.tsx` for app-level errors
- Create `components/ErrorBoundary.tsx` for reusable boundary
- Sentry integration: `Sentry.captureException(error)`

**Files to Create/Modify:**
- `frontend/app/error.tsx`
- `frontend/components/ErrorBoundary.tsx`
- `frontend/lib/sentry.ts` (optional)

---

### TASK-P1C-030: Add Global Loading States

**Type:** Frontend  
**Priority:** P1 (high)  
**Estimate:** 3 hours  
**Dependencies:** TASK-P1C-027

**Description:**
Implement loading states for all async operations with skeleton screens.

**Acceptance Criteria:**
- [ ] Skeleton loaders for: workspace list, folder tree, file list, agent cards
- [ ] Loading spinner for full-page operations
- [ ] Progress bar for file uploads
- [ ] Suspense boundaries for lazy-loaded components
- [ ] Loading states don't flash (<300ms operations)
- [ ] Accessible loading indicators (aria-busy)

**Technical Notes:**
- Use React Query's `isLoading`, `isFetching` states
- Skeleton components using shadcn/ui Skeleton
- Minimum display time: 300ms to avoid flash
- File upload progress: track `onUploadProgress` from Axios

**Files to Create/Modify:**
- `frontend/components/skeletons/WorkspaceSkeleton.tsx`
- `frontend/components/skeletons/FolderTreeSkeleton.tsx`
- `frontend/components/skeletons/FileListSkeleton.tsx`
- `frontend/components/LoadingSpinner.tsx`

---

### TASK-P1C-031: Implement Auth Flow Testing

**Type:** Frontend  
**Priority:** P0 (blocker)  
**Estimate:** 3 hours  
**Dependencies:** TASK-P1C-028

**Description:**
Test and verify complete authentication flow with Clerk.

**Acceptance Criteria:**
- [ ] Sign up flow works end-to-end
- [ ] Email verification works
- [ ] Sign in flow works
- [ ] Password reset works
- [ ] Session persistence across page refresh
- [ ] Protected routes redirect to login
- [ ] Successful auth redirects to dashboard
- [ ] Sign out clears session

**Technical Notes:**
- Test with Clerk test mode
- Use Clerk's `useUser()` hook for user state
- Protected routes use: `auth().userId` (server) or `useAuth()` (client)
- Redirects:
  - Unauthenticated: → `/login`
  - Authenticated: → `/dashboard`

**Files to Create/Modify:**
- `frontend/app/middleware.ts` (auth middleware)
- `frontend/app/(auth)/login/page.tsx`
- `frontend/app/(auth)/signup/page.tsx`
- `frontend/app/(dashboard)/layout.tsx` (protected)

---

### TASK-P1C-032: Add Responsive Design Testing

**Type:** Frontend  
**Priority:** P1 (high)  
**Estimate:** 4 hours  
**Dependencies:** None

**Description:**
Ensure all pages are responsive and work on mobile, tablet, and desktop.

**Acceptance Criteria:**
- [ ] All pages tested on: mobile (375px), tablet (768px), desktop (1440px)
- [ ] Navigation adapts to screen size (hamburger menu on mobile)
- [ ] Tables convert to cards on mobile
- [ ] Chat interface works on all screen sizes
- [ ] File upload works on mobile
- [ ] Touch gestures work on mobile (swipe, tap)
- [ ] No horizontal scroll on any screen size

**Technical Notes:**
- Use Tailwind responsive classes: `sm:`, `md:`, `lg:`
- Mobile-first approach
- Test breakpoints:
  - Mobile: 375px - 639px
  - Tablet: 640px - 1023px
  - Desktop: 1024px+
- Use Chrome DevTools device emulation

**Files to Create/Modify:**
- All page components: `frontend/app/**/page.tsx`
- Layout components: `frontend/components/Layout.tsx`
- CSS utilities: `frontend/styles/globals.css`

---

### TASK-P1C-033: Implement Optimistic Updates

**Type:** Frontend  
**Priority:** P2 (medium)  
**Estimate:** 3 hours  
**Dependencies:** TASK-P1C-027

**Description:**
Add optimistic UI updates for better perceived performance.

**Acceptance Criteria:**
- [ ] File upload shows file immediately (before upload completes)
- [ ] Folder creation shows folder immediately
- [ ] Chat messages appear immediately (before API response)
- [ ] Delete operations remove items immediately
- [ ] Rollback on error with user notification
- [ ] Loading indicators for background sync

**Technical Notes:**
- Use React Query's `onMutate` for optimistic updates
- Pattern:
  ```typescript
  const mutation = useMutation({
    mutationFn: createFile,
    onMutate: async (newFile) => {
      // Cancel outgoing refetches
      await queryClient.cancelQueries({ queryKey: ['files'] })
      // Snapshot previous value
      const previous = queryClient.getQueryData(['files'])
      // Optimistically update
      queryClient.setQueryData(['files'], (old) => [...old, newFile])
      return { previous }
    },
    onError: (err, newFile, context) => {
      // Rollback on error
      queryClient.setQueryData(['files'], context.previous)
    }
  })
  ```

**Files to Create/Modify:**
- `frontend/hooks/useWorkspaces.ts`
- `frontend/hooks/useFiles.ts`
- `frontend/hooks/useChat.ts`

---

### TASK-P1C-034: Add Toast Notifications

**Type:** Frontend  
**Priority:** P1 (high)  
**Estimate:** 2 hours  
**Dependencies:** TASK-P1C-029

**Description:**
Implement toast notifications for user feedback on actions.

**Acceptance Criteria:**
- [ ] Success toasts for: file uploaded, agent created, etc.
- [ ] Error toasts for: API errors, validation errors
- [ ] Warning toasts for: rate limits, storage limits
- [ ] Info toasts for: background processes
- [ ] Toasts auto-dismiss after 5 seconds
- [ ] Toasts stack if multiple
- [ ] Accessible (screen reader announcements)

**Technical Notes:**
- Use shadcn/ui Toast component or `react-hot-toast`
- Trigger from mutation callbacks:
  ```typescript
  onSuccess: () => {
    toast.success('File uploaded successfully!')
  },
  onError: (error) => {
    toast.error(error.message)
  }
  ```
- Position: bottom-right
- Icons for each type: ✓ (success), ✗ (error), ⚠ (warning), ℹ (info)

**Files to Create/Modify:**
- `frontend/components/ui/toast.tsx`
- `frontend/lib/toast.ts` (helper functions)
- `frontend/app/layout.tsx` (Toaster component)

---

### TASK-P1C-035: Implement Form Validation

**Type:** Frontend  
**Priority:** P1 (high)  
**Estimate:** 3 hours  
**Dependencies:** TASK-P1C-027

**Description:**
Add client-side validation for all forms with helpful error messages.

**Acceptance Criteria:**
- [ ] All forms validate before submission
- [ ] Real-time validation on blur
- [ ] Clear, actionable error messages
- [ ] Required fields marked with asterisk
- [ ] Email format validation
- [ ] Password strength validation
- [ ] File size/type validation before upload
- [ ] Accessible error announcements

**Technical Notes:**
- Use `react-hook-form` with `zod` schemas
- Example:
  ```typescript
  const schema = z.object({
    name: z.string().min(1, "Name is required"),
    email: z.string().email("Invalid email"),
  })
  
  const form = useForm({
    resolver: zodResolver(schema)
  })
  ```
- Show errors inline below inputs
- Prevent submission if validation fails

**Files to Create/Modify:**
- `frontend/lib/validations/*.ts` (Zod schemas)
- `frontend/components/forms/*.tsx`
- `frontend/hooks/useForm.ts`

---

## 5. End-to-End Testing (8 tasks, 24-30 hours)

### TASK-P1C-036: Test User Signup → Workspace Creation

**Type:** Testing  
**Priority:** P0 (blocker)  
**Estimate:** 3 hours  
**Dependencies:** TASK-P1C-031

**Description:**
End-to-end test of new user onboarding flow.

**Acceptance Criteria:**
- [ ] User can sign up with email
- [ ] Email verification works (or skip in test mode)
- [ ] User redirected to onboarding
- [ ] Language selection works
- [ ] Default workspace auto-created
- [ ] User redirected to dashboard
- [ ] Workspace appears in database
- [ ] User appears in database with correct plan (free)

**Technical Notes:**
- Use Playwright or Cypress for E2E tests
- Test script:
  1. Navigate to `/signup`
  2. Fill form and submit
  3. Verify email (Clerk test mode)
  4. Complete onboarding
  5. Assert workspace exists in UI
  6. Assert workspace in DB (via API)

**Files to Create/Modify:**
- `tests/e2e/auth.spec.ts`
- `tests/e2e/onboarding.spec.ts`

---

### TASK-P1C-037: Test File Upload → Vectorization → Chat

**Type:** Testing  
**Priority:** P0 (blocker)  
**Estimate:** 4 hours  
**Dependencies:** TASK-P1C-036

**Description:**
End-to-end test of file upload and RAG chat flow.

**Acceptance Criteria:**
- [ ] User can create folder
- [ ] User can upload PDF file
- [ ] File appears in file list
- [ ] Vectorization status updates to "processing"
- [ ] Vectorization completes (status: "ready")
- [ ] User can create agent with folder access
- [ ] User can chat with agent
- [ ] Agent retrieves context from uploaded file
- [ ] Response includes citation to file

**Technical Notes:**
- Upload a test PDF with known content
- Wait for vectorization (poll status endpoint)
- Send chat message related to PDF content
- Assert response contains relevant information
- Assert sources include uploaded file

**Files to Create/Modify:**
- `tests/e2e/file-upload.spec.ts`
- `tests/e2e/chat-rag.spec.ts`
- `tests/fixtures/test.pdf`

---

### TASK-P1C-038: Test Agent Creation and Configuration

**Type:** Testing  
**Priority:** P0 (blocker)  
**Estimate:** 3 hours  
**Dependencies:** TASK-P1C-037

**Description:**
Test creating and configuring custom agents.

**Acceptance Criteria:**
- [ ] User can view agent templates
- [ ] User can create agent from template
- [ ] User can customize agent name, avatar, system prompt
- [ ] User can select folders for agent access
- [ ] User can enable/disable tools
- [ ] Agent appears in agent list
- [ ] Agent configuration persists across page refresh
- [ ] Agent can be edited after creation
- [ ] Agent can be deleted

**Technical Notes:**
- Create agent via UI
- Verify agent settings in database
- Reload page and verify settings persist
- Edit agent and verify changes saved
- Delete agent and verify removed from DB

**Files to Create/Modify:**
- `tests/e2e/agents.spec.ts`

---

### TASK-P1C-039: Test Streaming Chat Responses

**Type:** Testing  
**Priority:** P0 (blocker)  
**Estimate:** 3 hours  
**Dependencies:** TASK-P1C-037

**Description:**
Test real-time streaming of chat responses.

**Acceptance Criteria:**
- [ ] User sends message
- [ ] Response streams word-by-word
- [ ] Full response appears within 10 seconds
- [ ] Response saved to database after streaming
- [ ] User can send another message immediately
- [ ] Streaming works on slow connections (simulated)
- [ ] Errors during streaming handled gracefully

**Technical Notes:**
- Use Server-Sent Events (SSE)
- Test with mock backend first
- Then test with real Bedrock
- Simulate network throttling in browser
- Assert each chunk appears incrementally

**Files to Create/Modify:**
- `tests/e2e/chat-streaming.spec.ts`
- `tests/unit/chat-service.test.ts`

---

### TASK-P1C-040: Test Tool Execution in Chat

**Type:** Testing  
**Priority:** P1 (high)  
**Estimate:** 3 hours  
**Dependencies:** TASK-P1C-038

**Description:**
Test agent using tools during chat conversation.

**Acceptance Criteria:**
- [ ] Agent calls tool when appropriate
- [ ] Tool execution visible in UI
- [ ] Tool results incorporated into response
- [ ] Multiple tool calls handled correctly
- [ ] Tool errors handled gracefully
- [ ] Response includes tool call details in message history

**Technical Notes:**
- Create agent with `pdf_extract` tool enabled
- Upload PDF
- Ask question that requires PDF extraction
- Assert tool is called (check message.tool_calls)
- Assert response uses extracted data

**Files to Create/Modify:**
- `tests/e2e/tool-execution.spec.ts`
- `tests/fixtures/invoice.pdf` (test file)

---

### TASK-P1C-041: Test Integration OAuth Flow (Google Calendar)

**Type:** Testing  
**Priority:** P1 (high)  
**Estimate:** 3 hours  
**Dependencies:** TASK-P1C-038

**Description:**
Test connecting Google Calendar integration (Phase 2 prep).

**Acceptance Criteria:**
- [ ] User clicks "Connect Google Calendar"
- [ ] OAuth window opens
- [ ] User grants permissions
- [ ] Integration appears in integration list
- [ ] Integration status: "active"
- [ ] Integration can be tested (list events)
- [ ] Integration can be disconnected

**Technical Notes:**
- Use Google OAuth test credentials
- Mock OAuth flow in tests (don't require real Google account)
- Test with Playwright to handle popup window
- Verify integration tokens stored encrypted in DB

**Files to Create/Modify:**
- `tests/e2e/integrations.spec.ts`
- `tests/mocks/google-oauth.ts`

---

### TASK-P1C-042: Test Workspace and File Deletion Cascade

**Type:** Testing  
**Priority:** P1 (high)  
**Estimate:** 3 hours  
**Dependencies:** TASK-P1C-037

**Description:**
Test that deleting workspace properly cleans up all related data.

**Acceptance Criteria:**
- [ ] Create workspace with folders, files, agents
- [ ] Upload files and vectorize
- [ ] Delete workspace
- [ ] All folders deleted from database
- [ ] All files deleted from S3
- [ ] All vectors deleted from Qdrant
- [ ] All agents deleted from database
- [ ] No orphaned data remains

**Technical Notes:**
- Create full workspace structure
- Track IDs of all created entities
- Delete workspace
- Query database to verify all deleted
- Check S3 bucket (no files remain)
- Check Qdrant collection (no vectors remain)

**Files to Create/Modify:**
- `tests/e2e/workspace-deletion.spec.ts`
- `tests/integration/cascade-delete.test.ts`

---

### TASK-P1C-043: Test Rate Limiting and Plan Limits

**Type:** Testing  
**Priority:** P1 (high)  
**Estimate:** 2 hours  
**Dependencies:** TASK-P1C-025

**Description:**
Test that plan limits are enforced correctly.

**Acceptance Criteria:**
- [ ] Free user limited to 20 messages/day
- [ ] 21st message returns 429 error
- [ ] Error message explains limit and upgrade option
- [ ] Limit resets next day
- [ ] Paid user has higher/unlimited limits
- [ ] File upload limits enforced (100MB free, 500MB paid)

**Technical Notes:**
- Create test user with Free plan
- Send 20 messages → all succeed
- Send 21st message → 429 error
- Check response headers: `X-RateLimit-*`
- Mock date change and verify reset

**Files to Create/Modify:**
- `tests/integration/rate-limits.test.ts`
- `tests/e2e/plan-limits.spec.ts`

---

## 6. Pre-Launch Checklist (9 tasks, 28-36 hours)

### TASK-P1C-044: Security Audit - API Endpoints

**Type:** Security  
**Priority:** P0 (blocker)  
**Estimate:** 4 hours  
**Dependencies:** All backend tasks

**Description:**
Audit all API endpoints for security vulnerabilities.

**Acceptance Criteria:**
- [ ] All endpoints require authentication (except public ones)
- [ ] All endpoints validate user ownership of resources
- [ ] No SQL injection vulnerabilities
- [ ] No path traversal vulnerabilities
- [ ] No sensitive data in logs
- [ ] No credentials in code or env vars (use Secrets Manager)
- [ ] Rate limiting on all endpoints
- [ ] CSRF protection for state-changing operations

**Technical Notes:**
- Use OWASP Top 10 as checklist
- Test with tools: `sqlmap`, `OWASP ZAP`
- Verify all queries use parameterized queries (SQLAlchemy)
- Check all file paths validated
- Audit logging calls for sensitive data
- Use security linters: `bandit` (Python), `eslint-plugin-security` (JS)

**Files to Create/Modify:**
- `docs/SECURITY_AUDIT.md` (findings report)
- Security fixes in affected files

---

### TASK-P1C-045: Security Audit - Data Encryption

**Type:** Security  
**Priority:** P0 (blocker)  
**Estimate:** 3 hours  
**Dependencies:** TASK-P1C-044

**Description:**
Ensure all sensitive data encrypted at rest and in transit.

**Acceptance Criteria:**
- [ ] All API requests over HTTPS (TLS 1.2+)
- [ ] Database connections encrypted (SSL)
- [ ] Integration credentials encrypted at rest (Fernet)
- [ ] S3 server-side encryption enabled
- [ ] No credentials stored in plain text
- [ ] Encryption keys stored in AWS Secrets Manager
- [ ] Qdrant API key not hardcoded

**Technical Notes:**
- Check SSL for:
  - API endpoints (enforce HTTPS)
  - Database (require SSL in connection string)
  - Redis (enable TLS)
- Verify encryption:
  - Integration config: `app/utils/encryption.py`
  - Use `cryptography.fernet.Fernet`
- Rotate encryption keys periodically (document process)

**Files to Create/Modify:**
- `backend/app/utils/encryption.py` (verify implementation)
- `docs/SECURITY_AUDIT.md` (add encryption section)

---

### TASK-P1C-046: Performance Testing - API Load Test

**Type:** Performance  
**Priority:** P1 (high)  
**Estimate:** 4 hours  
**Dependencies:** All backend tasks

**Description:**
Load test API endpoints to ensure they handle expected traffic.

**Acceptance Criteria:**
- [ ] Test with 100 concurrent users
- [ ] Test with 1000 requests per minute
- [ ] All endpoints respond within SLA:
  - GET requests: < 500ms (P95)
  - POST requests: < 1000ms (P95)
  - Chat streaming: first token < 2s
- [ ] No memory leaks during sustained load
- [ ] Database connections don't exhaust
- [ ] Error rate < 0.1%

**Technical Notes:**
- Use tools: `locust`, `k6`, or `Artillery`
- Test scenarios:
  1. List workspaces (read-heavy)
  2. Upload files (write-heavy)
  3. Chat messages (mixed, streaming)
- Monitor during test:
  - CPU usage
  - Memory usage
  - Database connections
  - Response times
- Generate report with results

**Files to Create/Modify:**
- `tests/load/locustfile.py` (load test script)
- `tests/load/scenarios/*.py`
- `docs/PERFORMANCE_TEST_REPORT.md`

---

### TASK-P1C-047: Performance Testing - Database Optimization

**Type:** Performance  
**Priority:** P1 (high)  
**Estimate:** 3 hours  
**Dependencies:** TASK-P1C-046

**Description:**
Optimize database queries and add missing indexes.

**Acceptance Criteria:**
- [ ] All slow queries identified (> 100ms)
- [ ] Missing indexes added
- [ ] N+1 query problems resolved
- [ ] Query plans analyzed with EXPLAIN
- [ ] Connection pooling optimized
- [ ] All queries < 100ms (P95)

**Technical Notes:**
- Enable slow query log in PostgreSQL
- Use `EXPLAIN ANALYZE` on all queries
- Common issues:
  - Missing indexes on foreign keys
  - N+1 when loading relationships (use `joinedload`)
  - Full table scans on large tables
- Add indexes for:
  - All foreign keys
  - Frequently filtered columns
  - Composite indexes for common WHERE clauses

**Files to Create/Modify:**
- `backend/alembic/versions/003_add_missing_indexes.py`
- `docs/DATABASE_OPTIMIZATION.md`

---

### TASK-P1C-048: Set Up Error Monitoring (Sentry)

**Type:** Monitoring  
**Priority:** P1 (high)  
**Estimate:** 3 hours  
**Dependencies:** TASK-P1C-018, TASK-P1C-029

**Description:**
Integrate Sentry for error tracking and monitoring.

**Acceptance Criteria:**
- [ ] Sentry configured for backend
- [ ] Sentry configured for frontend
- [ ] All unhandled exceptions captured
- [ ] User context attached to errors
- [ ] Breadcrumbs tracked (navigation, API calls)
- [ ] Source maps uploaded for frontend
- [ ] Alerts configured for critical errors
- [ ] Release tracking enabled

**Technical Notes:**
- Backend:
  ```python
  import sentry_sdk
  sentry_sdk.init(dsn=SENTRY_DSN, environment=ENVIRONMENT)
  ```
- Frontend:
  ```typescript
  Sentry.init({
    dsn: process.env.NEXT_PUBLIC_SENTRY_DSN,
    environment: process.env.NEXT_PUBLIC_ENVIRONMENT
  })
  ```
- Attach user context:
  ```python
  sentry_sdk.set_user({"id": user.id, "email": user.email})
  ```

**Files to Create/Modify:**
- `backend/app/core/sentry.py`
- `backend/app/main.py` (initialize Sentry)
- `frontend/lib/sentry.ts`
- `frontend/app/layout.tsx` (initialize Sentry)

---

### TASK-P1C-049: Set Up Analytics (PostHog or Google Analytics)

**Type:** Monitoring  
**Priority:** P2 (medium)  
**Estimate:** 3 hours  
**Dependencies:** None

**Description:**
Integrate analytics to track user behavior and product usage.

**Acceptance Criteria:**
- [ ] Analytics SDK integrated in frontend
- [ ] Page views tracked automatically
- [ ] Custom events tracked:
  - User signup
  - Workspace created
  - File uploaded
  - Agent created
  - Message sent
- [ ] User properties tracked (plan, signup date)
- [ ] Funnel analysis possible (signup → upload → chat)
- [ ] Privacy-compliant (GDPR)

**Technical Notes:**
- Use PostHog (recommended) or Google Analytics
- PostHog init:
  ```typescript
  posthog.init(process.env.NEXT_PUBLIC_POSTHOG_KEY, {
    api_host: 'https://app.posthog.com'
  })
  ```
- Track events:
  ```typescript
  posthog.capture('file_uploaded', {
    file_type: 'pdf',
    file_size: 1024
  })
  ```
- Anonymize PII

**Files to Create/Modify:**
- `frontend/lib/analytics.ts`
- `frontend/app/layout.tsx` (initialize analytics)
- `frontend/hooks/useAnalytics.ts`

---

### TASK-P1C-050: Create Production Deployment Checklist

**Type:** Documentation  
**Priority:** P1 (high)  
**Estimate:** 2 hours  
**Dependencies:** All tasks

**Description:**
Document complete production deployment process and checklist.

**Acceptance Criteria:**
- [ ] Pre-deployment checklist created
- [ ] Deployment steps documented
- [ ] Rollback procedure documented
- [ ] Environment variables documented
- [ ] Secrets management documented
- [ ] Monitoring setup documented
- [ ] Post-deployment verification checklist

**Technical Notes:**
- Checklist should include:
  - [ ] All tests passing
  - [ ] Security audit complete
  - [ ] Performance tests passing
  - [ ] Database backup created
  - [ ] Environment variables configured
  - [ ] SSL certificates valid
  - [ ] DNS configured
  - [ ] Monitoring configured
  - [ ] Error tracking configured
  - [ ] Analytics configured
- Document in `docs/DEPLOYMENT_CHECKLIST.md`

**Files to Create/Modify:**
- `docs/DEPLOYMENT_CHECKLIST.md`
- `docs/ROLLBACK_PROCEDURE.md`

---

### TASK-P1C-051: Write API Documentation

**Type:** Documentation  
**Priority:** P1 (high)  
**Estimate:** 4 hours  
**Dependencies:** All backend tasks

**Description:**
Create comprehensive API documentation for all endpoints.

**Acceptance Criteria:**
- [ ] All endpoints documented with examples
- [ ] Request/response schemas documented
- [ ] Authentication flow documented
- [ ] Error codes documented
- [ ] Rate limits documented
- [ ] OpenAPI/Swagger spec generated
- [ ] Interactive API docs available at `/docs`

**Technical Notes:**
- FastAPI auto-generates OpenAPI spec
- Enhance with:
  - Detailed descriptions
  - Example requests/responses
  - Common error scenarios
- Add custom OpenAPI metadata:
  ```python
  @router.post("/workspaces", 
    summary="Create workspace",
    description="Creates a new workspace for the current user.",
    responses={
      201: {"description": "Workspace created"},
      400: {"description": "Invalid input"},
      401: {"description": "Not authenticated"}
    }
  )
  ```

**Files to Create/Modify:**
- `backend/app/main.py` (OpenAPI metadata)
- All endpoint files (add descriptions)
- `docs/API.md` (supplementary docs)

---

### TASK-P1C-052: Create User Documentation

**Type:** Documentation  
**Priority:** P2 (medium)  
**Estimate:** 4 hours  
**Dependencies:** All frontend tasks

**Description:**
Write user-facing documentation and help guides.

**Acceptance Criteria:**
- [ ] Getting started guide
- [ ] How to upload files
- [ ] How to create agents
- [ ] How to use integrations
- [ ] FAQ section
- [ ] Troubleshooting guide
- [ ] Video tutorials (optional)

**Technical Notes:**
- Create help center or docs site
- Topics to cover:
  1. Account setup
  2. Workspace management
  3. File uploads and organization
  4. Creating custom agents
  5. Using pre-built agents
  6. Connecting integrations
  7. Billing and plans
  8. Privacy and security
- Use tools: GitBook, Notion, or custom Next.js site

**Files to Create/Modify:**
- `docs/user-guide/getting-started.md`
- `docs/user-guide/agents.md`
- `docs/user-guide/integrations.md`
- `docs/user-guide/faq.md`

---

## Summary and Timeline

### By Priority

**P0 (Blockers) - Must be done for MVP:**
- 38 tasks, ~110 hours (~2 weeks with 1 developer)

**P1 (High) - Should be done for launch:**
- 11 tasks, ~32 hours (~4 days)

**P2 (Medium) - Nice to have:**
- 3 tasks, ~8 hours (~1 day)

### Recommended Approach

**Week 1: Integration**
- Days 1-2: Database setup (Tasks 001-007)
- Days 3-4: Docker & dev environment (Tasks 008-014)
- Day 5: Backend integration start (Tasks 015-018)

**Week 2: Testing**
- Days 1-2: Backend integration complete (Tasks 019-025)
- Days 3-4: Frontend integration (Tasks 026-035)
- Day 5: E2E testing start (Tasks 036-038)

**Week 3: Launch Prep**
- Days 1-2: E2E testing complete (Tasks 039-043)
- Days 3-4: Security & performance (Tasks 044-047)
- Day 5: Monitoring & docs (Tasks 048-052)

### Success Criteria

✅ **All P0 tasks complete**  
✅ **All E2E tests passing**  
✅ **Security audit passed**  
✅ **Performance tests passed**  
✅ **Monitoring configured**  
✅ **Documentation complete**  
✅ **Deployed to staging**  
✅ **Smoke tests passed on staging**

---

## Next Steps

1. **Review this document** with the team
2. **Assign tasks** to developers
3. **Set up project board** (GitHub Projects or Jira)
4. **Start with Database Setup** (Tasks 001-007)
5. **Daily standups** to track progress
6. **Weekly reviews** to adjust timeline

Good luck! 🚀
