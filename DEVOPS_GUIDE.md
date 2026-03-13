# AgentForge - DevOps Guide

**Version:** 1.0  
**Last Updated:** February 12, 2026  
**Goal:** Get a new developer from zero to running in < 1 hour

---

## Table of Contents

1. [Local Development Setup](#1-local-development-setup)
2. [Environment Variables](#2-environment-variables)
3. [Database Management](#3-database-management)
4. [Deployment](#4-deployment)
5. [Monitoring](#5-monitoring)
6. [Troubleshooting](#6-troubleshooting)

---

## 1. Local Development Setup

### 1.1 Prerequisites

Install the following on your machine:

| Tool | Version | Installation |
|------|---------|--------------|
| **Node.js** | 20.x or 22.x | `nvm install 22` or [nodejs.org](https://nodejs.org) |
| **Python** | 3.11+ | [python.org](https://python.org) or `brew install python@3.11` |
| **Docker** | 24.x+ | [docker.com](https://docker.com) |
| **Docker Compose** | 2.x+ | Included with Docker Desktop |
| **Git** | Latest | `brew install git` or [git-scm.com](https://git-scm.com) |
| **pnpm** (optional) | 8.x+ | `npm install -g pnpm` |

### Required Accounts

Create accounts for the following services:

1. **AWS Account** - For Bedrock, S3, ECS
   - Sign up: [aws.amazon.com](https://aws.amazon.com)
   - Enable AWS Bedrock in `us-east-1` region
   - Request access to Claude Sonnet 4.5 model
   
2. **Clerk** - For authentication
   - Sign up: [clerk.com](https://clerk.com)
   - Create a new application
   - Note: API keys will be needed in `.env`

3. **Stripe** - For payments (can skip for development)
   - Sign up: [stripe.com](https://stripe.com)
   - Get test API keys

4. **Qdrant Cloud** - For vector database (or run local Docker)
   - Sign up: [qdrant.tech](https://qdrant.tech)
   - Create a free cluster
   - Or run locally via Docker (see docker-compose.yml)

---

### 1.2 Backend Setup

#### Step 1: Clone Repository

```bash
git clone https://github.com/your-org/agentforge.git
cd agentforge/backend
```

#### Step 2: Create Python Virtual Environment

```bash
# Create venv
python3.11 -m venv venv

# Activate venv
# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate

# Verify Python version
python --version  # Should show 3.11+
```

#### Step 3: Install Dependencies

```bash
# Install Python packages
pip install --upgrade pip
pip install -r requirements.txt

# For development tools (linting, testing):
pip install -r requirements-dev.txt
```

**Common packages installed:**
- `fastapi` - Web framework
- `uvicorn` - ASGI server
- `sqlalchemy` - ORM
- `alembic` - Database migrations
- `boto3` - AWS SDK
- `qdrant-client` - Vector DB client
- `pydantic` - Data validation
- `python-jose` - JWT handling
- `cryptography` - Encryption
- `celery` - Background tasks
- `redis` - Celery broker

#### Step 4: Database Setup (Docker)

We'll use Docker to run PostgreSQL and Qdrant locally:

```bash
# Start PostgreSQL and Qdrant
cd backend
docker-compose up -d postgres qdrant redis

# Verify containers are running
docker ps
# Should see: postgres, qdrant, redis

# Check PostgreSQL logs
docker logs agentforge-postgres

# Check Qdrant
curl http://localhost:6333/
# Should return Qdrant version info
```

**What's running:**
- PostgreSQL: `localhost:5432`
- Qdrant: `localhost:6333` (API), `localhost:6334` (gRPC)
- Redis: `localhost:6379`

#### Step 5: Environment Variables

Create `.env` file in `backend/` directory:

```bash
# Copy example file
cp .env.example .env

# Edit with your values
nano .env
```

See [Section 2](#2-environment-variables) for complete list of variables.

**Minimal required for local dev:**

```bash
# Database
DATABASE_URL=postgresql://agentforge:password123@localhost:5432/agentforge

# Qdrant
QDRANT_URL=http://localhost:6333
QDRANT_API_KEY=  # Leave empty for local

# AWS (use your credentials)
AWS_ACCESS_KEY_ID=your_aws_key
AWS_SECRET_ACCESS_KEY=your_aws_secret
AWS_REGION=us-east-1
S3_BUCKET=agentforge-dev-files

# Clerk
CLERK_SECRET_KEY=sk_test_...
CLERK_PUBLISHABLE_KEY=pk_test_...

# Secret key (generate with: openssl rand -hex 32)
SECRET_KEY=your-secret-key-here

# Environment
ENVIRONMENT=development
DEBUG=true
```

#### Step 6: Initialize Database

```bash
# Activate venv if not already
source venv/bin/activate

# Run migrations
alembic upgrade head

# Seed pre-built agent templates (optional)
python scripts/seed_templates.py

# Verify database
python scripts/check_db.py
```

**What this does:**
- Creates all tables (users, workspaces, folders, files, agents, etc.)
- Sets up indexes
- Seeds initial data (agent templates)

#### Step 7: Start Backend Server

```bash
# Development mode (auto-reload)
uvicorn app.main:app --reload --port 8000 --host 0.0.0.0

# Or use the script
python scripts/dev.py

# Server should start at: http://localhost:8000
# API docs available at: http://localhost:8000/docs
```

**Test the API:**

```bash
# Health check
curl http://localhost:8000/health

# Should return:
# {"status": "healthy", "version": "1.0.0"}
```

#### Step 8: Start Celery Worker (Optional)

Celery is used for background tasks (file vectorization, etc.):

```bash
# In a new terminal, activate venv
source venv/bin/activate

# Start Celery worker
celery -A app.workers.celery_app worker --loglevel=info

# For development (auto-reload on code changes):
watchmedo auto-restart -d app/ -p '*.py' -- celery -A app.workers.celery_app worker --loglevel=info
```

**What Celery does:**
- File vectorization (extract text, embed, store in Qdrant)
- Usage aggregation (daily stats rollup)
- Cleanup tasks (old sessions, temp files)

---

### 1.3 Frontend Setup

#### Step 1: Navigate to Frontend Directory

```bash
cd frontend
```

#### Step 2: Install Dependencies

```bash
# Using npm
npm install

# Or using pnpm (faster)
pnpm install

# Or using yarn
yarn install
```

**Packages installed:**
- `next` (v15) - React framework
- `react`, `react-dom` - React
- `typescript` - TypeScript
- `tailwindcss` - Styling
- `shadcn/ui` - Component library
- `@clerk/nextjs` - Auth
- `@tanstack/react-query` - Data fetching
- `axios` - HTTP client
- `zustand` - State management

#### Step 3: Environment Variables

Create `.env.local` in `frontend/` directory:

```bash
# Copy example
cp .env.example .env.local

# Edit with your values
nano .env.local
```

**Required variables:**

```bash
# Backend API URL
NEXT_PUBLIC_API_URL=http://localhost:8000

# Clerk (must match backend)
NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY=pk_test_...
CLERK_SECRET_KEY=sk_test_...

# Clerk redirect URLs
NEXT_PUBLIC_CLERK_SIGN_IN_URL=/login
NEXT_PUBLIC_CLERK_SIGN_UP_URL=/signup
NEXT_PUBLIC_CLERK_AFTER_SIGN_IN_URL=/onboarding/welcome
NEXT_PUBLIC_CLERK_AFTER_SIGN_UP_URL=/onboarding/welcome

# Environment
NEXT_PUBLIC_ENVIRONMENT=development

# Optional: Analytics, error tracking
NEXT_PUBLIC_POSTHOG_KEY=  # Leave empty for dev
NEXT_PUBLIC_SENTRY_DSN=   # Leave empty for dev
```

#### Step 4: Start Development Server

```bash
# Start Next.js dev server
npm run dev

# Or with pnpm
pnpm dev

# Server starts at: http://localhost:3000
```

**Test the app:**
- Open browser: `http://localhost:3000`
- Should see landing page
- Click "Sign Up" → Clerk auth modal
- Create test account
- Should redirect to onboarding

#### Step 5: Verify Frontend ↔ Backend Connection

```bash
# In browser console (F12):
fetch('http://localhost:8000/health')
  .then(r => r.json())
  .then(console.log)

# Should see: {status: "healthy", ...}
```

**If CORS error:**
- Check `backend/app/core/config.py`
- Ensure `CORS_ORIGINS` includes `http://localhost:3000`

---

### 1.4 Docker Compose (Full Stack)

Run everything with one command:

#### Complete `docker-compose.yml`

Create this file in the **root directory** (not backend/):

```yaml
version: '3.8'

services:
  # PostgreSQL Database
  postgres:
    image: postgres:15-alpine
    container_name: agentforge-postgres
    environment:
      POSTGRES_DB: agentforge
      POSTGRES_USER: agentforge
      POSTGRES_PASSWORD: password123
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U agentforge"]
      interval: 5s
      timeout: 5s
      retries: 5

  # Qdrant Vector Database
  qdrant:
    image: qdrant/qdrant:latest
    container_name: agentforge-qdrant
    ports:
      - "6333:6333"  # HTTP API
      - "6334:6334"  # gRPC
    volumes:
      - qdrant_data:/qdrant/storage
    environment:
      QDRANT__SERVICE__GRPC_PORT: 6334

  # Redis (for Celery)
  redis:
    image: redis:7-alpine
    container_name: agentforge-redis
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    command: redis-server --appendonly yes

  # Backend (FastAPI)
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    container_name: agentforge-backend
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql://agentforge:password123@postgres:5432/agentforge
      QDRANT_URL: http://qdrant:6333
      REDIS_URL: redis://redis:6379/0
      ENVIRONMENT: development
      DEBUG: "true"
    env_file:
      - ./backend/.env
    volumes:
      - ./backend:/app
    depends_on:
      postgres:
        condition: service_healthy
      qdrant:
        condition: service_started
      redis:
        condition: service_started
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

  # Celery Worker
  celery:
    build:
      context: ./backend
      dockerfile: Dockerfile
    container_name: agentforge-celery
    environment:
      DATABASE_URL: postgresql://agentforge:password123@postgres:5432/agentforge
      QDRANT_URL: http://qdrant:6333
      REDIS_URL: redis://redis:6379/0
      ENVIRONMENT: development
    env_file:
      - ./backend/.env
    volumes:
      - ./backend:/app
    depends_on:
      - postgres
      - redis
      - qdrant
    command: celery -A app.workers.celery_app worker --loglevel=info

  # Frontend (Next.js)
  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile.dev
    container_name: agentforge-frontend
    ports:
      - "3000:3000"
    environment:
      NEXT_PUBLIC_API_URL: http://localhost:8000
    env_file:
      - ./frontend/.env.local
    volumes:
      - ./frontend:/app
      - /app/node_modules
      - /app/.next
    depends_on:
      - backend
    command: npm run dev

volumes:
  postgres_data:
  qdrant_data:
  redis_data:
```

#### Backend Dockerfile

Create `backend/Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt requirements-dev.txt ./

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Expose port
EXPOSE 8000

# Default command (can be overridden)
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

#### Frontend Dockerfile (Development)

Create `frontend/Dockerfile.dev`:

```dockerfile
FROM node:20-alpine

WORKDIR /app

# Copy package files
COPY package*.json ./

# Install dependencies
RUN npm install

# Copy application code
COPY . .

# Expose port
EXPOSE 3000

# Start dev server
CMD ["npm", "run", "dev"]
```

#### Run Full Stack

```bash
# From root directory
docker-compose up -d

# View logs
docker-compose logs -f

# Stop all services
docker-compose down

# Stop and remove volumes (clean slate)
docker-compose down -v
```

**Access points:**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- Backend Docs: http://localhost:8000/docs
- Qdrant Dashboard: http://localhost:6333/dashboard

#### First-time Setup with Docker

```bash
# Start services
docker-compose up -d

# Wait for postgres to be ready
docker-compose logs -f postgres
# Look for: "database system is ready to accept connections"

# Run migrations
docker-compose exec backend alembic upgrade head

# Seed data
docker-compose exec backend python scripts/seed_templates.py

# Create a test user (optional)
docker-compose exec backend python scripts/create_test_user.py
```

---

## 2. Environment Variables

### 2.1 Backend Environment Variables

Complete list for `backend/.env`:

```bash
# ============================================
# DATABASE
# ============================================
# PostgreSQL connection string
# Format: postgresql://user:password@host:port/database
DATABASE_URL=postgresql://agentforge:password123@localhost:5432/agentforge
# Required: YES
# Example: postgresql://user:pass@db.example.com:5432/prod_db

# Database pool settings (optional)
DB_POOL_SIZE=20
DB_MAX_OVERFLOW=10
DB_POOL_TIMEOUT=30
# Required: NO
# Defaults work for most cases

# ============================================
# QDRANT (Vector Database)
# ============================================
# Qdrant API endpoint
QDRANT_URL=http://localhost:6333
# Required: YES
# Example: https://xyz.qdrant.tech

# Qdrant API key (for cloud)
QDRANT_API_KEY=
# Required: NO (local), YES (cloud)
# Leave empty for local Docker

# Qdrant collection name
QDRANT_COLLECTION=agentforge_vectors
# Required: NO
# Default: agentforge_vectors

# ============================================
# AWS
# ============================================
# AWS credentials for Bedrock, S3, etc.
AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE
AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
AWS_REGION=us-east-1
# Required: YES
# Get from AWS IAM

# S3 bucket for file storage
S3_BUCKET=agentforge-dev-files
# Required: YES
# Must be created beforehand

# S3 bucket region (if different from AWS_REGION)
S3_REGION=us-east-1
# Required: NO

# Bedrock model ID
BEDROCK_MODEL_ID=anthropic.claude-sonnet-4-5-v1
# Required: NO
# Default: anthropic.claude-sonnet-4-5-v1

# ============================================
# CLERK (Authentication)
# ============================================
# Clerk secret key (backend)
CLERK_SECRET_KEY=sk_test_abcd1234...
# Required: YES
# Get from Clerk dashboard

# Clerk publishable key
CLERK_PUBLISHABLE_KEY=pk_test_abcd1234...
# Required: YES
# Get from Clerk dashboard

# Clerk webhook secret (for user sync)
CLERK_WEBHOOK_SECRET=whsec_abcd1234...
# Required: YES (production), NO (dev)
# Generate in Clerk dashboard → Webhooks

# ============================================
# REDIS (Celery Broker)
# ============================================
# Redis connection URL
REDIS_URL=redis://localhost:6379/0
# Required: YES (if using Celery)
# Format: redis://host:port/db

# ============================================
# SECURITY
# ============================================
# Secret key for JWT tokens, encryption
# Generate with: openssl rand -hex 32
SECRET_KEY=09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7
# Required: YES
# MUST be different in production

# Encryption key for integration credentials
# Generate with: python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
ENCRYPTION_KEY=abcd1234efgh5678...
# Required: YES
# Used to encrypt OAuth tokens, DB passwords, etc.

# JWT algorithm
JWT_ALGORITHM=HS256
# Required: NO
# Default: HS256

# JWT expiration (seconds)
JWT_EXPIRATION=3600
# Required: NO
# Default: 3600 (1 hour)

# ============================================
# APPLICATION
# ============================================
# Environment name
ENVIRONMENT=development
# Required: YES
# Values: development, staging, production

# Debug mode
DEBUG=true
# Required: NO
# Default: false
# NEVER set to true in production

# API base URL (for webhooks, redirects)
API_BASE_URL=http://localhost:8000
# Required: YES
# Production: https://api.agentforge.com

# Frontend URL (for CORS)
FRONTEND_URL=http://localhost:3000
# Required: YES
# Production: https://agentforge.com

# CORS allowed origins (comma-separated)
CORS_ORIGINS=http://localhost:3000,http://localhost:3001
# Required: YES
# Must include frontend URL

# ============================================
# STRIPE (Payments)
# ============================================
# Stripe secret key
STRIPE_SECRET_KEY=sk_test_...
# Required: NO (dev), YES (prod)
# Get from Stripe dashboard

# Stripe publishable key
STRIPE_PUBLISHABLE_KEY=pk_test_...
# Required: NO (dev), YES (prod)

# Stripe webhook secret
STRIPE_WEBHOOK_SECRET=whsec_...
# Required: NO (dev), YES (prod)

# ============================================
# MONITORING (Optional)
# ============================================
# Sentry DSN for error tracking
SENTRY_DSN=https://...@sentry.io/...
# Required: NO
# Leave empty to disable

# Log level
LOG_LEVEL=INFO
# Required: NO
# Values: DEBUG, INFO, WARNING, ERROR, CRITICAL

# CloudWatch log group
CLOUDWATCH_LOG_GROUP=/agentforge/backend
# Required: NO (only if using CloudWatch)

# ============================================
# FEATURES FLAGS (Optional)
# ============================================
# Enable/disable features
ENABLE_FILE_UPLOAD=true
ENABLE_INTEGRATIONS=true
ENABLE_SSH_TOOLS=false  # Phase 3 feature
# Required: NO
# Defaults: true

# Rate limiting
RATE_LIMIT_PER_MINUTE=60
# Required: NO
# Default: 60

# ============================================
# CELERY (Background Tasks)
# ============================================
# Celery broker URL (Redis)
CELERY_BROKER_URL=redis://localhost:6379/0
# Required: YES (if using Celery)
# Usually same as REDIS_URL

# Celery result backend
CELERY_RESULT_BACKEND=redis://localhost:6379/0
# Required: NO
# Leave empty if not storing results

# Celery task time limit (seconds)
CELERY_TASK_TIME_LIMIT=300
# Required: NO
# Default: 300 (5 minutes)
```

### 2.2 Frontend Environment Variables

Complete list for `frontend/.env.local`:

```bash
# ============================================
# API
# ============================================
# Backend API base URL
NEXT_PUBLIC_API_URL=http://localhost:8000
# Required: YES
# Production: https://api.agentforge.com

# API timeout (milliseconds)
NEXT_PUBLIC_API_TIMEOUT=30000
# Required: NO
# Default: 30000 (30 seconds)

# ============================================
# CLERK (Authentication)
# ============================================
# Clerk publishable key (must match backend)
NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY=pk_test_...
# Required: YES

# Clerk secret key (for server-side)
CLERK_SECRET_KEY=sk_test_...
# Required: YES

# Clerk redirect URLs
NEXT_PUBLIC_CLERK_SIGN_IN_URL=/login
NEXT_PUBLIC_CLERK_SIGN_UP_URL=/signup
NEXT_PUBLIC_CLERK_AFTER_SIGN_IN_URL=/onboarding/welcome
NEXT_PUBLIC_CLERK_AFTER_SIGN_UP_URL=/onboarding/welcome
# Required: YES

# ============================================
# STRIPE (Payments)
# ============================================
# Stripe publishable key
NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY=pk_test_...
# Required: NO (dev), YES (prod)

# ============================================
# ANALYTICS (Optional)
# ============================================
# PostHog API key
NEXT_PUBLIC_POSTHOG_KEY=
# Required: NO
# Leave empty to disable

# PostHog host
NEXT_PUBLIC_POSTHOG_HOST=https://app.posthog.com
# Required: NO (only if using PostHog)

# Google Analytics ID
NEXT_PUBLIC_GA_ID=G-XXXXXXXXXX
# Required: NO

# ============================================
# ERROR TRACKING (Optional)
# ============================================
# Sentry DSN
NEXT_PUBLIC_SENTRY_DSN=
# Required: NO
# Leave empty to disable

# Sentry environment
NEXT_PUBLIC_SENTRY_ENVIRONMENT=development
# Required: NO (only if using Sentry)

# ============================================
# FEATURES
# ============================================
# Environment name
NEXT_PUBLIC_ENVIRONMENT=development
# Required: YES
# Values: development, staging, production

# Enable debug tools (React Query Devtools, etc.)
NEXT_PUBLIC_DEBUG=true
# Required: NO
# Default: false

# Default language
NEXT_PUBLIC_DEFAULT_LANGUAGE=en
# Required: NO
# Default: en

# Supported languages (comma-separated)
NEXT_PUBLIC_SUPPORTED_LANGUAGES=en,hi
# Required: NO
# Default: en,hi

# Max file upload size (bytes)
NEXT_PUBLIC_MAX_FILE_SIZE=10485760
# Required: NO
# Default: 10485760 (10MB)

# Max files per upload
NEXT_PUBLIC_MAX_FILES_PER_UPLOAD=5
# Required: NO
# Default: 5
```

### 2.3 Environment-Specific Configs

#### Development

```bash
# backend/.env
ENVIRONMENT=development
DEBUG=true
DATABASE_URL=postgresql://agentforge:password123@localhost:5432/agentforge
QDRANT_URL=http://localhost:6333
REDIS_URL=redis://localhost:6379/0
API_BASE_URL=http://localhost:8000
FRONTEND_URL=http://localhost:3000

# frontend/.env.local
NEXT_PUBLIC_ENVIRONMENT=development
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_DEBUG=true
```

#### Staging

```bash
# backend/.env
ENVIRONMENT=staging
DEBUG=false
DATABASE_URL=postgresql://user:pass@staging-db.xyz.rds.amazonaws.com:5432/agentforge_staging
QDRANT_URL=https://xyz-staging.qdrant.tech
REDIS_URL=redis://staging-redis.xyz.cache.amazonaws.com:6379/0
API_BASE_URL=https://api-staging.agentforge.com
FRONTEND_URL=https://staging.agentforge.com

# frontend/.env.local
NEXT_PUBLIC_ENVIRONMENT=staging
NEXT_PUBLIC_API_URL=https://api-staging.agentforge.com
NEXT_PUBLIC_DEBUG=false
```

#### Production

```bash
# backend/.env
ENVIRONMENT=production
DEBUG=false
DATABASE_URL=postgresql://user:pass@prod-db.xyz.rds.amazonaws.com:5432/agentforge_prod
QDRANT_URL=https://xyz-prod.qdrant.tech
REDIS_URL=redis://prod-redis.xyz.cache.amazonaws.com:6379/0
API_BASE_URL=https://api.agentforge.com
FRONTEND_URL=https://agentforge.com

# frontend/.env.local
NEXT_PUBLIC_ENVIRONMENT=production
NEXT_PUBLIC_API_URL=https://api.agentforge.com
NEXT_PUBLIC_DEBUG=false
```

---

## 3. Database Management

### 3.1 Running Migrations

Alembic is used for database schema migrations.

#### Check Current Migration Status

```bash
cd backend
source venv/bin/activate

# Show current revision
alembic current

# Show migration history
alembic history

# Show pending migrations
alembic show
```

#### Apply Migrations

```bash
# Upgrade to latest
alembic upgrade head

# Upgrade by 1 revision
alembic upgrade +1

# Upgrade to specific revision
alembic upgrade abc123
```

#### Rollback Migrations

```bash
# Downgrade by 1 revision
alembic downgrade -1

# Downgrade to specific revision
alembic downgrade abc123

# Downgrade all the way to base
alembic downgrade base
```

### 3.2 Creating New Migrations

#### Auto-generate Migration

```bash
# Alembic detects model changes and generates migration
alembic revision --autogenerate -m "Add agent_templates table"

# This creates: alembic/versions/xyz_add_agent_templates_table.py
```

**What gets auto-detected:**
- New tables
- New columns
- Column type changes
- Index changes
- Foreign key changes

**What does NOT get auto-detected:**
- Table renames (shows as drop + create)
- Column renames (shows as drop + add)
- Data migrations

#### Manual Migration

```bash
# Create empty migration file
alembic revision -m "Seed agent templates data"

# Edit: alembic/versions/xyz_seed_agent_templates_data.py
```

**Example manual migration:**

```python
"""Seed agent templates data

Revision ID: abc123def456
Revises: previous_rev
Create Date: 2026-02-12 10:00:00
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.sql import table, column

revision = 'abc123def456'
down_revision = 'previous_rev'

def upgrade():
    # Insert data
    agent_templates = table('agent_templates',
        column('id', sa.String),
        column('name', sa.String),
        column('description', sa.Text),
        column('avatar', sa.String),
        column('system_prompt', sa.Text),
        column('default_tools', sa.ARRAY(sa.String))
    )
    
    op.bulk_insert(agent_templates, [
        {
            'id': 'pdf-analyzer',
            'name': 'PDF Analyzer',
            'description': 'Extract and analyze PDF documents',
            'avatar': '📄',
            'system_prompt': 'You are a PDF analysis assistant...',
            'default_tools': ['pdf_extract', 'summarize']
        },
        # Add more templates...
    ])

def downgrade():
    # Remove data
    op.execute("DELETE FROM agent_templates WHERE id IN ('pdf-analyzer', ...)")
```

#### Migration Best Practices

1. **Always review auto-generated migrations** before applying
2. **Test migrations on dev database first**
3. **Write corresponding downgrade()** for every upgrade()
4. **Use transactions** for data migrations
5. **Backup database** before applying migrations in production

### 3.3 Seeding Data

#### Seed Script

Create `backend/scripts/seed_templates.py`:

```python
"""Seed pre-built agent templates"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from app.db.session import SessionLocal
from app.models.agent import Agent
from app.models.workspace import Workspace
from app.models.user import User
import uuid

TEMPLATES = [
    {
        "id": "pdf-analyzer",
        "name": "PDF Analyzer",
        "avatar": "📄",
        "description": "Extract, summarize, and Q&A from PDFs",
        "system_prompt": "You are a helpful PDF analysis assistant. Extract data, summarize content, and answer questions about PDF documents.",
        "default_tools": ["pdf_extract", "summarize"],
        "category": "productivity"
    },
    {
        "id": "hindi-assistant",
        "name": "Hindi Assistant",
        "avatar": "🗣️",
        "description": "Chat in Hindi, translate documents",
        "system_prompt": "आप एक सहायक हिंदी सहायक हैं। हिंदी में बात करें और अनुवाद में मदद करें।",
        "default_tools": ["translate", "tts"],
        "category": "language",
        "language": "hi"
    },
    # Add more templates...
]

def seed_templates():
    db = SessionLocal()
    try:
        print("Seeding agent templates...")
        for template in TEMPLATES:
            # Check if exists
            existing = db.query(Agent).filter(
                Agent.template_id == template["id"],
                Agent.is_public == True
            ).first()
            
            if existing:
                print(f"  ✓ {template['name']} already exists")
                continue
            
            # Create template agent (no workspace owner)
            agent = Agent(
                id=uuid.uuid4(),
                workspace_id=None,  # System template
                name=template["name"],
                avatar=template["avatar"],
                system_prompt=template["system_prompt"],
                language=template.get("language", "en"),
                is_public=True,
                template_id=template["id"]
            )
            db.add(agent)
            print(f"  ✓ Created {template['name']}")
        
        db.commit()
        print("✓ Seeding complete!")
    except Exception as e:
        db.rollback()
        print(f"✗ Error seeding: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    seed_templates()
```

#### Run Seed Script

```bash
cd backend
source venv/bin/activate
python scripts/seed_templates.py
```

### 3.4 Database Backup & Restore

#### Backup Database (PostgreSQL)

```bash
# Local backup
pg_dump -h localhost -U agentforge -d agentforge > backup_$(date +%Y%m%d_%H%M%S).sql

# With Docker
docker exec agentforge-postgres pg_dump -U agentforge agentforge > backup.sql

# Compressed backup
docker exec agentforge-postgres pg_dump -U agentforge agentforge | gzip > backup.sql.gz

# Remote database (RDS)
pg_dump -h prod-db.xyz.rds.amazonaws.com -U agentforge -d agentforge_prod > backup_prod.sql
```

#### Restore Database

```bash
# Local restore
psql -h localhost -U agentforge -d agentforge < backup.sql

# With Docker
docker exec -i agentforge-postgres psql -U agentforge agentforge < backup.sql

# From compressed backup
gunzip -c backup.sql.gz | docker exec -i agentforge-postgres psql -U agentforge agentforge

# Remote restore
psql -h staging-db.xyz.rds.amazonaws.com -U agentforge -d agentforge_staging < backup.sql
```

#### Automated Backups (Production)

Create `scripts/backup_db.sh`:

```bash
#!/bin/bash

# Configuration
DB_HOST="prod-db.xyz.rds.amazonaws.com"
DB_USER="agentforge"
DB_NAME="agentforge_prod"
BACKUP_DIR="/backups"
S3_BUCKET="s3://agentforge-backups"
RETENTION_DAYS=30

# Create backup
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/agentforge_$TIMESTAMP.sql.gz"

echo "Creating backup: $BACKUP_FILE"
pg_dump -h $DB_HOST -U $DB_USER -d $DB_NAME | gzip > $BACKUP_FILE

# Upload to S3
echo "Uploading to S3..."
aws s3 cp $BACKUP_FILE $S3_BUCKET/daily/

# Remove old local backups
find $BACKUP_DIR -name "agentforge_*.sql.gz" -mtime +$RETENTION_DAYS -delete

echo "Backup complete!"
```

**Schedule with cron:**

```bash
# Add to crontab
crontab -e

# Run daily at 2 AM
0 2 * * * /path/to/scripts/backup_db.sh >> /var/log/agentforge_backup.log 2>&1
```

### 3.5 Database Maintenance

#### Vacuum & Analyze (PostgreSQL)

```bash
# Analyze all tables (updates statistics)
docker exec agentforge-postgres psql -U agentforge -d agentforge -c "ANALYZE;"

# Vacuum (reclaim storage)
docker exec agentforge-postgres psql -U agentforge -d agentforge -c "VACUUM;"

# Full vacuum (locks tables)
docker exec agentforge-postgres psql -U agentforge -d agentforge -c "VACUUM FULL;"
```

#### Check Database Size

```bash
# Database size
docker exec agentforge-postgres psql -U agentforge -d agentforge -c "
  SELECT pg_size_pretty(pg_database_size('agentforge'));"

# Table sizes
docker exec agentforge-postgres psql -U agentforge -d agentforge -c "
  SELECT 
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size
  FROM pg_tables
  WHERE schemaname = 'public'
  ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC
  LIMIT 10;"
```

---

## 4. Deployment

### 4.1 Staging Deployment

Staging environment: `https://staging.agentforge.com`

#### Prerequisites

1. AWS account with ECS cluster created
2. RDS PostgreSQL instance (staging)
3. Qdrant Cloud cluster (staging)
4. ElastiCache Redis instance (staging)
5. Vercel account for frontend

#### Backend Deployment (AWS ECS)

**Step 1: Build and Push Docker Image**

```bash
cd backend

# Login to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin 123456789.dkr.ecr.us-east-1.amazonaws.com

# Build image
docker build -t agentforge-backend:staging .

# Tag image
docker tag agentforge-backend:staging 123456789.dkr.ecr.us-east-1.amazonaws.com/agentforge-backend:staging

# Push to ECR
docker push 123456789.dkr.ecr.us-east-1.amazonaws.com/agentforge-backend:staging
```

**Step 2: Update ECS Task Definition**

Create `backend/deploy/ecs-task-definition-staging.json`:

```json
{
  "family": "agentforge-backend-staging",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "512",
  "memory": "1024",
  "executionRoleArn": "arn:aws:iam::123456789:role/ecsTaskExecutionRole",
  "taskRoleArn": "arn:aws:iam::123456789:role/agentforge-backend-task-role",
  "containerDefinitions": [
    {
      "name": "backend",
      "image": "123456789.dkr.ecr.us-east-1.amazonaws.com/agentforge-backend:staging",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "ENVIRONMENT",
          "value": "staging"
        },
        {
          "name": "DEBUG",
          "value": "false"
        }
      ],
      "secrets": [
        {
          "name": "DATABASE_URL",
          "valueFrom": "arn:aws:secretsmanager:us-east-1:123456789:secret:agentforge/staging/database_url"
        },
        {
          "name": "SECRET_KEY",
          "valueFrom": "arn:aws:secretsmanager:us-east-1:123456789:secret:agentforge/staging/secret_key"
        },
        {
          "name": "CLERK_SECRET_KEY",
          "valueFrom": "arn:aws:secretsmanager:us-east-1:123456789:secret:agentforge/staging/clerk_secret"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/agentforge-backend-staging",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      },
      "healthCheck": {
        "command": ["CMD-SHELL", "curl -f http://localhost:8000/health || exit 1"],
        "interval": 30,
        "timeout": 5,
        "retries": 3,
        "startPeriod": 60
      }
    }
  ]
}
```

**Step 3: Deploy to ECS**

```bash
# Register new task definition
aws ecs register-task-definition --cli-input-json file://deploy/ecs-task-definition-staging.json

# Update service
aws ecs update-service \
  --cluster agentforge-staging \
  --service agentforge-backend \
  --task-definition agentforge-backend-staging \
  --force-new-deployment
```

**Step 4: Run Database Migrations**

```bash
# SSH into ECS task or run as one-off task
aws ecs run-task \
  --cluster agentforge-staging \
  --task-definition agentforge-backend-staging \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-xxx],securityGroups=[sg-xxx],assignPublicIp=ENABLED}" \
  --overrides '{"containerOverrides":[{"name":"backend","command":["alembic","upgrade","head"]}]}'
```

#### Frontend Deployment (Vercel)

**Step 1: Connect GitHub Repository**

1. Go to [vercel.com](https://vercel.com)
2. Click "Import Project"
3. Connect GitHub repo
4. Select `frontend/` as root directory

**Step 2: Configure Environment Variables**

In Vercel dashboard → Settings → Environment Variables:

```bash
# Add these for staging:
NEXT_PUBLIC_API_URL=https://api-staging.agentforge.com
NEXT_PUBLIC_ENVIRONMENT=staging
NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY=pk_test_...
CLERK_SECRET_KEY=sk_test_...
```

**Step 3: Deploy**

```bash
# Deploy from CLI (optional)
cd frontend
vercel --prod

# Or push to GitHub (auto-deploys)
git push origin staging
```

**Step 4: Custom Domain**

1. Vercel dashboard → Domains
2. Add `staging.agentforge.com`
3. Update DNS:
   ```
   CNAME staging ALIAS_FROM_VERCEL
   ```

#### Deployment Checklist

- [ ] Backend image built and pushed to ECR
- [ ] ECS task definition updated
- [ ] ECS service updated
- [ ] Database migrations run
- [ ] Frontend deployed to Vercel
- [ ] Environment variables configured
- [ ] DNS updated (if needed)
- [ ] Health checks passing
- [ ] Smoke test: Create account, upload file, create agent, send message

---

### 4.2 Production Deployment

Production environment: `https://agentforge.com`

#### Pre-Deployment Checklist

- [ ] All staging tests passed
- [ ] Database backup created
- [ ] Rollback plan documented
- [ ] Team notified
- [ ] Monitoring alerts configured
- [ ] Rate limits reviewed
- [ ] Security scan passed

#### Backend Deployment

Same as staging but:
1. Use `production` environment variables
2. Use production ECS cluster
3. Use production RDS instance
4. Deploy during low-traffic window

**Deploy script** (`scripts/deploy_prod.sh`):

```bash
#!/bin/bash
set -e

# Configuration
ENVIRONMENT="production"
AWS_REGION="us-east-1"
ECR_REPO="123456789.dkr.ecr.us-east-1.amazonaws.com/agentforge-backend"
ECS_CLUSTER="agentforge-prod"
ECS_SERVICE="agentforge-backend"
IMAGE_TAG=$(git rev-parse --short HEAD)

echo "====================================="
echo "Deploying to PRODUCTION"
echo "Environment: $ENVIRONMENT"
echo "Image tag: $IMAGE_TAG"
echo "====================================="
read -p "Continue? (yes/no) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Deployment cancelled"
    exit 1
fi

# Build and push image
echo "Building Docker image..."
cd backend
docker build -t agentforge-backend:$IMAGE_TAG .

echo "Pushing to ECR..."
aws ecr get-login-password --region $AWS_REGION | docker login --username AWS --password-stdin $ECR_REPO
docker tag agentforge-backend:$IMAGE_TAG $ECR_REPO:$IMAGE_TAG
docker tag agentforge-backend:$IMAGE_TAG $ECR_REPO:latest
docker push $ECR_REPO:$IMAGE_TAG
docker push $ECR_REPO:latest

# Update task definition
echo "Registering new task definition..."
TASK_DEF_ARN=$(aws ecs register-task-definition \
  --cli-input-json file://deploy/ecs-task-definition-prod.json \
  --query 'taskDefinition.taskDefinitionArn' \
  --output text)

echo "Task definition: $TASK_DEF_ARN"

# Run migrations (one-off task)
echo "Running database migrations..."
MIGRATION_TASK=$(aws ecs run-task \
  --cluster $ECS_CLUSTER \
  --task-definition agentforge-backend-prod \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-xxx],securityGroups=[sg-xxx]}" \
  --overrides '{"containerOverrides":[{"name":"backend","command":["alembic","upgrade","head"]}]}' \
  --query 'tasks[0].taskArn' \
  --output text)

echo "Waiting for migrations to complete..."
aws ecs wait tasks-stopped --cluster $ECS_CLUSTER --tasks $MIGRATION_TASK

# Check migration exit code
EXIT_CODE=$(aws ecs describe-tasks \
  --cluster $ECS_CLUSTER \
  --tasks $MIGRATION_TASK \
  --query 'tasks[0].containers[0].exitCode' \
  --output text)

if [ "$EXIT_CODE" != "0" ]; then
    echo "✗ Migrations failed! Exit code: $EXIT_CODE"
    exit 1
fi

echo "✓ Migrations complete"

# Update ECS service
echo "Updating ECS service..."
aws ecs update-service \
  --cluster $ECS_CLUSTER \
  --service $ECS_SERVICE \
  --task-definition $TASK_DEF_ARN \
  --force-new-deployment

echo "Waiting for deployment to complete..."
aws ecs wait services-stable --cluster $ECS_CLUSTER --services $ECS_SERVICE

echo "====================================="
echo "✓ Deployment complete!"
echo "====================================="
echo "Image: $ECR_REPO:$IMAGE_TAG"
echo "Task definition: $TASK_DEF_ARN"
echo ""
echo "Next steps:"
echo "1. Monitor logs: aws logs tail /ecs/agentforge-backend-prod --follow"
echo "2. Check health: curl https://api.agentforge.com/health"
echo "3. Monitor Sentry for errors"
```

#### Frontend Deployment

```bash
cd frontend

# Deploy to production
vercel --prod

# Or via GitHub
git push origin main  # Auto-deploys to production
```

#### Rollback Procedure

If deployment fails:

**Backend Rollback:**

```bash
# Get previous task definition
PREVIOUS_TASK_DEF=$(aws ecs describe-services \
  --cluster agentforge-prod \
  --services agentforge-backend \
  --query 'services[0].taskDefinition' \
  --output text)

# Rollback to previous task definition
aws ecs update-service \
  --cluster agentforge-prod \
  --service agentforge-backend \
  --task-definition $PREVIOUS_TASK_DEF

# Wait for rollback
aws ecs wait services-stable --cluster agentforge-prod --services agentforge-backend

# Rollback database (if needed)
alembic downgrade -1  # Or to specific revision
```

**Frontend Rollback:**

```bash
# Vercel dashboard → Deployments → Previous deployment → Promote to Production

# Or via CLI
vercel rollback
```

---

### 4.3 CI/CD Pipelines

#### GitHub Actions Workflow (Backend)

Create `.github/workflows/backend-deploy.yml`:

```yaml
name: Backend Deploy

on:
  push:
    branches:
      - main
      - staging
    paths:
      - 'backend/**'
  workflow_dispatch:

env:
  AWS_REGION: us-east-1
  ECR_REPOSITORY: agentforge-backend

jobs:
  test:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:15
        env:
          POSTGRES_PASSWORD: postgres
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
        ports:
          - 5432:5432
    
    steps:
      - uses: actions/checkout@v4
      
      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: |
          cd backend
          pip install -r requirements.txt -r requirements-dev.txt
      
      - name: Run tests
        env:
          DATABASE_URL: postgresql://postgres:postgres@localhost:5432/test_db
        run: |
          cd backend
          pytest tests/ --cov=app --cov-report=xml
      
      - name: Lint
        run: |
          cd backend
          flake8 app/
          black --check app/
  
  deploy:
    needs: test
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main' || github.ref == 'refs/heads/staging'
    
    steps:
      - uses: actions/checkout@v4
      
      - name: Configure AWS credentials
        uses: aws-actions/configure-aws-credentials@v4
        with:
          aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
          aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
          aws-region: ${{ env.AWS_REGION }}
      
      - name: Login to Amazon ECR
        id: login-ecr
        uses: aws-actions/amazon-ecr-login@v2
      
      - name: Determine environment
        id: env
        run: |
          if [[ "${{ github.ref }}" == "refs/heads/main" ]]; then
            echo "ENVIRONMENT=production" >> $GITHUB_OUTPUT
            echo "ECS_CLUSTER=agentforge-prod" >> $GITHUB_OUTPUT
            echo "ECS_SERVICE=agentforge-backend" >> $GITHUB_OUTPUT
          else
            echo "ENVIRONMENT=staging" >> $GITHUB_OUTPUT
            echo "ECS_CLUSTER=agentforge-staging" >> $GITHUB_OUTPUT
            echo "ECS_SERVICE=agentforge-backend" >> $GITHUB_OUTPUT
          fi
      
      - name: Build and push Docker image
        id: build-image
        env:
          ECR_REGISTRY: ${{ steps.login-ecr.outputs.registry }}
          IMAGE_TAG: ${{ github.sha }}
        run: |
          cd backend
          docker build -t $ECR_REGISTRY/$ECR_REPOSITORY:$IMAGE_TAG .
          docker tag $ECR_REGISTRY/$ECR_REPOSITORY:$IMAGE_TAG $ECR_REGISTRY/$ECR_REPOSITORY:latest
          docker push $ECR_REGISTRY/$ECR_REPOSITORY:$IMAGE_TAG
          docker push $ECR_REGISTRY/$ECR_REPOSITORY:latest
          echo "image=$ECR_REGISTRY/$ECR_REPOSITORY:$IMAGE_TAG" >> $GITHUB_OUTPUT
      
      - name: Update ECS task definition
        id: task-def
        uses: aws-actions/amazon-ecs-render-task-definition@v1
        with:
          task-definition: backend/deploy/ecs-task-definition-${{ steps.env.outputs.ENVIRONMENT }}.json
          container-name: backend
          image: ${{ steps.build-image.outputs.image }}
      
      - name: Deploy to ECS
        uses: aws-actions/amazon-ecs-deploy-task-definition@v1
        with:
          task-definition: ${{ steps.task-def.outputs.task-definition }}
          service: ${{ steps.env.outputs.ECS_SERVICE }}
          cluster: ${{ steps.env.outputs.ECS_CLUSTER }}
          wait-for-service-stability: true
      
      - name: Run database migrations
        run: |
          # Run as one-off ECS task
          aws ecs run-task \
            --cluster ${{ steps.env.outputs.ECS_CLUSTER }} \
            --task-definition agentforge-backend-${{ steps.env.outputs.ENVIRONMENT }} \
            --launch-type FARGATE \
            --overrides '{"containerOverrides":[{"name":"backend","command":["alembic","upgrade","head"]}]}'
      
      - name: Notify Slack
        if: always()
        uses: slackapi/slack-github-action@v1
        with:
          payload: |
            {
              "text": "Backend deployment ${{ job.status }}",
              "blocks": [
                {
                  "type": "section",
                  "text": {
                    "type": "mrkdwn",
                    "text": "*Backend Deployment*\n*Status:* ${{ job.status }}\n*Environment:* ${{ steps.env.outputs.ENVIRONMENT }}\n*Commit:* ${{ github.sha }}"
                  }
                }
              ]
            }
        env:
          SLACK_WEBHOOK_URL: ${{ secrets.SLACK_WEBHOOK_URL }}
```

#### GitHub Actions Workflow (Frontend)

Vercel auto-deploys on push, but you can add custom checks:

Create `.github/workflows/frontend-test.yml`:

```yaml
name: Frontend Tests

on:
  push:
    branches:
      - main
      - staging
    paths:
      - 'frontend/**'
  pull_request:
    paths:
      - 'frontend/**'

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
      - uses: actions/checkout@v4
      
      - name: Setup Node.js
        uses: actions/setup-node@v4
        with:
          node-version: '20'
          cache: 'npm'
          cache-dependency-path: frontend/package-lock.json
      
      - name: Install dependencies
        run: |
          cd frontend
          npm ci
      
      - name: Run linter
        run: |
          cd frontend
          npm run lint
      
      - name: Run type check
        run: |
          cd frontend
          npm run type-check
      
      - name: Run tests
        run: |
          cd frontend
          npm run test
      
      - name: Build
        run: |
          cd frontend
          npm run build
        env:
          NEXT_PUBLIC_API_URL: https://api-staging.agentforge.com
          NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY: ${{ secrets.CLERK_PUBLISHABLE_KEY }}
```

---

## 5. Monitoring

### 5.1 CloudWatch Setup

#### Log Groups

Create log groups in CloudWatch:

```bash
# Backend logs
aws logs create-log-group --log-group-name /ecs/agentforge-backend-prod
aws logs create-log-group --log-group-name /ecs/agentforge-backend-staging

# Celery logs
aws logs create-log-group --log-group-name /ecs/agentforge-celery-prod

# Application logs
aws logs create-log-group --log-group-name /agentforge/application
```

#### View Logs

```bash
# Tail logs in real-time
aws logs tail /ecs/agentforge-backend-prod --follow

# Filter logs
aws logs tail /ecs/agentforge-backend-prod --filter-pattern "ERROR" --follow

# Get logs from last hour
aws logs tail /ecs/agentforge-backend-prod --since 1h

# Export logs
aws logs get-log-events \
  --log-group-name /ecs/agentforge-backend-prod \
  --log-stream-name ecs/backend/abc123 \
  --output json > logs.json
```

#### CloudWatch Metrics

**Key metrics to track:**

1. **API Latency**
   - `APILatency` - Response time per endpoint
   - `P50`, `P95`, `P99` latencies

2. **Error Rates**
   - `5xxErrors` - Server errors
   - `4xxErrors` - Client errors
   - `ErrorRate` - Percentage of failed requests

3. **Throughput**
   - `RequestCount` - Total requests
   - `RequestsPerSecond` - RPS

4. **LLM Usage**
   - `BedrockTokensInput` - Input tokens
   - `BedrockTokensOutput` - Output tokens
   - `BedrockLatency` - LLM response time

5. **Database**
   - `DBConnections` - Active connections
   - `DBLatency` - Query time
   - `DBCPUUtilization`
   - `DBFreeableMemory`

6. **Vector Search**
   - `QdrantSearchLatency`
   - `QdrantSearchCount`

**Create custom metrics in backend:**

```python
# app/core/metrics.py
import boto3
from datetime import datetime

cloudwatch = boto3.client('cloudwatch', region_name='us-east-1')

def put_metric(metric_name: str, value: float, unit: str = 'None'):
    """Send custom metric to CloudWatch"""
    cloudwatch.put_metric_data(
        Namespace='HappenAI',
        MetricData=[
            {
                'MetricName': metric_name,
                'Value': value,
                'Unit': unit,
                'Timestamp': datetime.utcnow()
            }
        ]
    )

# Usage in code:
put_metric('BedrockTokensInput', input_tokens, 'Count')
put_metric('RAGSearchLatency', search_time, 'Milliseconds')
```

### 5.2 Alerts Configuration

#### CloudWatch Alarms

Create alarms for critical metrics:

**High Error Rate:**

```bash
aws cloudwatch put-metric-alarm \
  --alarm-name agentforge-high-error-rate \
  --alarm-description "Alert when error rate exceeds 5%" \
  --metric-name ErrorRate \
  --namespace HappenAI \
  --statistic Average \
  --period 300 \
  --evaluation-periods 2 \
  --threshold 5.0 \
  --comparison-operator GreaterThanThreshold \
  --alarm-actions arn:aws:sns:us-east-1:123456789:agentforge-alerts
```

**High Latency:**

```bash
aws cloudwatch put-metric-alarm \
  --alarm-name agentforge-high-latency \
  --alarm-description "Alert when P95 latency exceeds 2s" \
  --metric-name APILatency \
  --namespace HappenAI \
  --statistic p95 \
  --period 300 \
  --evaluation-periods 2 \
  --threshold 2000 \
  --comparison-operator GreaterThanThreshold \
  --alarm-actions arn:aws:sns:us-east-1:123456789:agentforge-alerts
```

**Database Connection Issues:**

```bash
aws cloudwatch put-metric-alarm \
  --alarm-name agentforge-db-connections \
  --alarm-description "Alert when DB connections exceed 80%" \
  --metric-name DatabaseConnections \
  --namespace AWS/RDS \
  --dimensions Name=DBInstanceIdentifier,Value=agentforge-prod \
  --statistic Average \
  --period 60 \
  --evaluation-periods 5 \
  --threshold 80 \
  --comparison-operator GreaterThanThreshold \
  --alarm-actions arn:aws:sns:us-east-1:123456789:agentforge-alerts
```

#### SNS Topic for Alerts

```bash
# Create SNS topic
aws sns create-topic --name agentforge-alerts

# Subscribe email
aws sns subscribe \
  --topic-arn arn:aws:sns:us-east-1:123456789:agentforge-alerts \
  --protocol email \
  --notification-endpoint devops@agentforge.com

# Subscribe Slack (via webhook)
aws sns subscribe \
  --topic-arn arn:aws:sns:us-east-1:123456789:agentforge-alerts \
  --protocol https \
  --notification-endpoint https://hooks.slack.com/services/YOUR/WEBHOOK/URL
```

### 5.3 Health Check Endpoints

#### Backend Health Check

`backend/app/api/v1/health.py`:

```python
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.services.qdrant_service import QdrantService
from app.services.bedrock_service import BedrockService
import redis
import time

router = APIRouter()

@router.get("/health")
async def health_check():
    """Basic health check"""
    return {
        "status": "healthy",
        "version": "1.0.0",
        "timestamp": time.time()
    }

@router.get("/health/detailed")
async def detailed_health_check(db: Session = Depends(get_db)):
    """Detailed health check with dependency status"""
    health = {
        "status": "healthy",
        "version": "1.0.0",
        "timestamp": time.time(),
        "checks": {}
    }
    
    # Database check
    try:
        db.execute("SELECT 1")
        health["checks"]["database"] = {"status": "healthy"}
    except Exception as e:
        health["checks"]["database"] = {"status": "unhealthy", "error": str(e)}
        health["status"] = "unhealthy"
    
    # Qdrant check
    try:
        qdrant = QdrantService()
        qdrant.client.get_collections()
        health["checks"]["qdrant"] = {"status": "healthy"}
    except Exception as e:
        health["checks"]["qdrant"] = {"status": "unhealthy", "error": str(e)}
        health["status"] = "unhealthy"
    
    # Redis check
    try:
        r = redis.from_url(os.getenv("REDIS_URL"))
        r.ping()
        health["checks"]["redis"] = {"status": "healthy"}
    except Exception as e:
        health["checks"]["redis"] = {"status": "unhealthy", "error": str(e)}
        health["status"] = "unhealthy"
    
    # Bedrock check (lightweight)
    try:
        bedrock = BedrockService()
        # Don't actually call Bedrock, just check credentials
        bedrock.client.list_foundation_models(byProvider="anthropic")
        health["checks"]["bedrock"] = {"status": "healthy"}
    except Exception as e:
        health["checks"]["bedrock"] = {"status": "degraded", "error": str(e)}
    
    return health
```

#### Load Balancer Health Check

Configure ALB target group health check:
- Path: `/health`
- Interval: 30 seconds
- Timeout: 5 seconds
- Healthy threshold: 2
- Unhealthy threshold: 3

---

## 6. Troubleshooting

### 6.1 Common Issues

#### Issue: Backend won't start - "Connection to database failed"

**Symptoms:**
```
sqlalchemy.exc.OperationalError: could not connect to server
```

**Solutions:**

1. **Check database is running:**
   ```bash
   docker ps | grep postgres
   # Or for remote:
   pg_isready -h prod-db.xyz.rds.amazonaws.com -U agentforge
   ```

2. **Verify DATABASE_URL:**
   ```bash
   # Check .env file
   cat backend/.env | grep DATABASE_URL
   
   # Test connection manually
   psql "postgresql://user:pass@host:5432/db"
   ```

3. **Check firewall/security groups:**
   - For RDS: Ensure security group allows inbound on port 5432
   - Check VPC network ACLs

4. **Check connection pool:**
   ```python
   # In backend, temporarily increase pool size
   # app/db/session.py
   engine = create_engine(
       DATABASE_URL,
       pool_size=5,  # Reduce if too many connections
       max_overflow=0,
       pool_pre_ping=True  # Check connections before use
   )
   ```

---

#### Issue: File upload fails - "S3 access denied"

**Symptoms:**
```
botocore.exceptions.ClientError: An error occurred (AccessDenied)
```

**Solutions:**

1. **Check AWS credentials:**
   ```bash
   aws sts get-caller-identity
   # Should show your IAM user/role
   ```

2. **Verify S3 bucket exists:**
   ```bash
   aws s3 ls s3://agentforge-dev-files/
   ```

3. **Check IAM permissions:**
   ```json
   {
     "Version": "2012-10-17",
     "Statement": [
       {
         "Effect": "Allow",
         "Action": [
           "s3:PutObject",
           "s3:GetObject",
           "s3:DeleteObject",
           "s3:ListBucket"
         ],
         "Resource": [
           "arn:aws:s3:::agentforge-dev-files",
           "arn:aws:s3:::agentforge-dev-files/*"
         ]
       }
     ]
   }
   ```

4. **Check S3 bucket policy:**
   - Ensure bucket policy allows your IAM role
   - Ensure CORS is configured (if uploading from browser)

---

#### Issue: Qdrant search returns no results

**Symptoms:**
- RAG search returns empty results
- Agent doesn't use uploaded documents

**Solutions:**

1. **Check file vector status:**
   ```sql
   SELECT id, name, vector_status FROM files WHERE folder_id = 'xxx';
   ```
   - If `pending` or `processing` → Celery worker not running
   - If `error` → Check `vector_error` column

2. **Check Qdrant collection:**
   ```bash
   curl http://localhost:6333/collections/agentforge_vectors
   # Should show vectors_count > 0
   ```

3. **Check Celery worker logs:**
   ```bash
   docker logs agentforge-celery
   # Look for vectorization errors
   ```

4. **Manually trigger vectorization:**
   ```python
   # In Django shell or script
   from app.workers.file_vectorization import vectorize_file_task
   vectorize_file_task.delay(file_id)
   ```

5. **Check Qdrant filters:**
   ```python
   # In RAG service, temporarily remove filters
   results = qdrant.search(
       collection_name=collection,
       query_vector=embedding,
       limit=10
       # query_filter=...  # Comment out temporarily
   )
   ```

---

#### Issue: Bedrock rate limit errors

**Symptoms:**
```
ThrottlingException: Rate exceeded
```

**Solutions:**

1. **Request quota increase:**
   - AWS Console → Service Quotas → Amazon Bedrock
   - Request increase for "Claude Sonnet 4.5 tokens per minute"

2. **Implement rate limiting:**
   ```python
   # app/services/bedrock_service.py
   from tenacity import retry, wait_exponential, stop_after_attempt
   
   @retry(
       wait=wait_exponential(multiplier=1, min=4, max=10),
       stop=stop_after_attempt(3)
   )
   def call_bedrock(self, prompt):
       return self.client.invoke_model(...)
   ```

3. **Add request queue:**
   - Use Celery to queue LLM requests
   - Process with limited concurrency

---

#### Issue: Frontend can't connect to backend - CORS error

**Symptoms:**
```
Access to fetch at 'http://localhost:8000' from origin 'http://localhost:3000' has been blocked by CORS policy
```

**Solutions:**

1. **Check CORS_ORIGINS in backend:**
   ```python
   # backend/app/core/config.py
   CORS_ORIGINS = [
       "http://localhost:3000",
       "http://localhost:3001",
       "https://agentforge.com",
       "https://staging.agentforge.com"
   ]
   ```

2. **Check FastAPI CORS middleware:**
   ```python
   # backend/app/main.py
   from fastapi.middleware.cors import CORSMiddleware
   
   app.add_middleware(
       CORSMiddleware,
       allow_origins=settings.CORS_ORIGINS,
       allow_credentials=True,
       allow_methods=["*"],
       allow_headers=["*"],
   )
   ```

3. **Check frontend API URL:**
   ```bash
   # frontend/.env.local
   NEXT_PUBLIC_API_URL=http://localhost:8000
   ```

---

#### Issue: Clerk authentication not working

**Symptoms:**
- Sign up/login redirects to error page
- "Invalid publishable key"

**Solutions:**

1. **Check Clerk keys match:**
   ```bash
   # Backend
   cat backend/.env | grep CLERK_
   
   # Frontend
   cat frontend/.env.local | grep CLERK_
   ```
   - `CLERK_SECRET_KEY` must match in both
   - `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY` must match `CLERK_PUBLISHABLE_KEY`

2. **Check Clerk webhook:**
   - Clerk dashboard → Webhooks
   - Ensure webhook URL is correct: `https://api.agentforge.com/api/auth/webhook`
   - Check webhook secret matches `CLERK_WEBHOOK_SECRET`

3. **Check redirect URLs:**
   - Clerk dashboard → Paths
   - Sign-in URL: `/login`
   - Sign-up URL: `/signup`
   - After sign-in: `/onboarding/welcome`

---

### 6.2 Debug Mode

Enable detailed logging for troubleshooting:

#### Backend Debug Mode

```bash
# In .env
DEBUG=true
LOG_LEVEL=DEBUG

# Restart backend
uvicorn app.main:app --reload --log-level debug
```

**What this enables:**
- Detailed SQL query logs
- Request/response bodies in logs
- Stack traces for errors
- Pydantic validation errors

#### Frontend Debug Mode

```bash
# In .env.local
NEXT_PUBLIC_DEBUG=true

# Restart frontend
npm run dev
```

**What this enables:**
- React Query Devtools
- Verbose console logs
- API request/response logging

#### Database Query Logging

```python
# backend/app/db/session.py
engine = create_engine(
    DATABASE_URL,
    echo=True  # Log all SQL queries
)
```

---

### 6.3 Log Locations

#### Local Development

```bash
# Backend logs (stdout)
# Just check terminal where uvicorn is running

# Celery logs
# Check terminal where celery worker is running

# Frontend logs
# Check browser console (F12)
# Or terminal where `npm run dev` is running

# Docker logs
docker logs agentforge-backend
docker logs agentforge-celery
docker logs agentforge-postgres
docker logs agentforge-qdrant
```

#### Production (AWS)

```bash
# Backend logs
aws logs tail /ecs/agentforge-backend-prod --follow

# Celery logs
aws logs tail /ecs/agentforge-celery-prod --follow

# Specific container logs
aws ecs execute-command \
  --cluster agentforge-prod \
  --task abc123 \
  --container backend \
  --interactive \
  --command "/bin/bash"
# Then: tail -f /var/log/app.log
```

#### Frontend (Vercel)

- Vercel dashboard → Project → Logs
- Real-time logs during build and runtime
- Filter by deployment or function

---

### 6.4 Performance Debugging

#### Slow API Endpoint

1. **Add timing middleware:**
   ```python
   # backend/app/main.py
   import time
   from fastapi import Request
   
   @app.middleware("http")
   async def add_process_time_header(request: Request, call_next):
       start_time = time.time()
       response = await call_next(request)
       process_time = time.time() - start_time
       response.headers["X-Process-Time"] = str(process_time)
       print(f"{request.method} {request.url.path} - {process_time:.2f}s")
       return response
   ```

2. **Profile database queries:**
   ```python
   # Use SQLAlchemy query profiling
   from sqlalchemy import event
   from sqlalchemy.engine import Engine
   
   @event.listens_for(Engine, "before_cursor_execute")
   def receive_before_cursor_execute(conn, cursor, statement, params, context, executemany):
       context._query_start_time = time.time()
   
   @event.listens_for(Engine, "after_cursor_execute")
   def receive_after_cursor_execute(conn, cursor, statement, params, context, executemany):
       total = time.time() - context._query_start_time
       if total > 0.1:  # Log slow queries (>100ms)
           logger.warning(f"Slow query ({total:.2f}s): {statement}")
   ```

3. **Profile LLM calls:**
   ```python
   # In bedrock_service.py
   import time
   
   def call_llm(self, prompt):
       start = time.time()
       response = self.client.invoke_model(...)
       latency = time.time() - start
       
       put_metric('BedrockLatency', latency * 1000, 'Milliseconds')
       
       if latency > 5.0:
           logger.warning(f"Slow LLM call: {latency:.2f}s")
       
       return response
   ```

#### High Memory Usage

```bash
# Check container memory
docker stats agentforge-backend

# Check Python memory usage
# Install memory_profiler
pip install memory-profiler

# Profile function
from memory_profiler import profile

@profile
def vectorize_file(file_id):
    # Your code
    pass
```

#### High Database Connections

```sql
-- Check active connections
SELECT 
  count(*),
  state,
  wait_event_type
FROM pg_stat_activity
WHERE datname = 'agentforge'
GROUP BY state, wait_event_type;

-- Kill idle connections
SELECT pg_terminate_backend(pid)
FROM pg_stat_activity
WHERE datname = 'agentforge'
  AND state = 'idle'
  AND state_change < NOW() - INTERVAL '5 minutes';
```

---

### 6.5 Emergency Runbook

#### Service Down

1. **Check health endpoint:**
   ```bash
   curl https://api.agentforge.com/health
   ```

2. **Check ECS service:**
   ```bash
   aws ecs describe-services --cluster agentforge-prod --services agentforge-backend
   # Look for: runningCount, desiredCount
   ```

3. **Check logs:**
   ```bash
   aws logs tail /ecs/agentforge-backend-prod --since 10m
   ```

4. **Restart service:**
   ```bash
   aws ecs update-service --cluster agentforge-prod --service agentforge-backend --force-new-deployment
   ```

5. **Rollback if needed:**
   ```bash
   # See section 4.2 Rollback Procedure
   ```

#### Database Issues

1. **Check RDS status:**
   ```bash
   aws rds describe-db-instances --db-instance-identifier agentforge-prod
   ```

2. **Check connections:**
   ```bash
   psql -h prod-db.xyz.rds.amazonaws.com -U agentforge -d agentforge_prod -c "SELECT count(*) FROM pg_stat_activity;"
   ```

3. **Restore from backup:**
   ```bash
   # See section 3.4 Database Backup & Restore
   ```

#### Out of Bedrock Quota

1. **Switch to fallback model:**
   ```python
   # Temporarily change model
   BEDROCK_MODEL_ID=anthropic.claude-haiku-4-5-v1
   ```

2. **Request quota increase:**
   - AWS Console → Service Quotas → Submit request

3. **Implement queue:**
   ```python
   # Rate limit LLM requests
   # Use Celery with rate_limit='10/m'
   ```

---

## Quick Reference Commands

### Development

```bash
# Start local stack
docker-compose up -d

# Run migrations
alembic upgrade head

# Start backend
uvicorn app.main:app --reload

# Start Celery
celery -A app.workers.celery_app worker --loglevel=info

# Start frontend
npm run dev

# Run tests
pytest tests/
npm run test
```

### Deployment

```bash
# Deploy backend to staging
./scripts/deploy_staging.sh

# Deploy backend to production
./scripts/deploy_prod.sh

# Deploy frontend
vercel --prod

# Rollback
aws ecs update-service --cluster agentforge-prod --service agentforge-backend --task-definition PREVIOUS_TASK_DEF
vercel rollback
```

### Monitoring

```bash
# View logs
aws logs tail /ecs/agentforge-backend-prod --follow

# Check health
curl https://api.agentforge.com/health/detailed

# Check metrics
aws cloudwatch get-metric-statistics --namespace HappenAI --metric-name ErrorRate --start-time $(date -u -d '1 hour ago' +%Y-%m-%dT%H:%M:%S) --end-time $(date -u +%Y-%m-%dT%H:%M:%S) --period 300 --statistics Average
```

---

**End of DevOps Guide**

For questions or issues, contact: devops@agentforge.com
