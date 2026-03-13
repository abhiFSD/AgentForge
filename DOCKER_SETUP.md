# Docker Setup - Complete Guide

This document describes the Docker setup for AgentForge local development.

## 📁 Files Created

### Root Level
- **`docker-compose.yml`** - Main compose file with all services
- **`docker-compose.override.yml`** - Development-specific overrides
- **`Makefile`** - Common development commands

### Backend
- **`backend/Dockerfile`** - Multi-stage production build
- **`backend/Dockerfile.dev`** - Development with hot reload
- **`backend/.dockerignore`** - Files to exclude from Docker context

### Frontend
- **`frontend/Dockerfile`** - Multi-stage production build (Next.js standalone)
- **`frontend/Dockerfile.dev`** - Development with hot reload
- **`frontend/.dockerignore`** - Files to exclude from Docker context

### Scripts
- **`scripts/start-dev.sh`** - Start full development stack
- **`scripts/stop-dev.sh`** - Stop all containers
- **`scripts/logs.sh`** - View container logs (with filtering)

---

## 🚀 Quick Start

### 1. Prerequisites

- Docker Desktop installed and running
- At least 8GB RAM allocated to Docker
- Ports available: 3000, 5432, 6333, 6334, 6379, 8000

### 2. Environment Setup

Create `.env` files (will be prompted by start script):

```bash
# Backend
cp backend/.env.example backend/.env
# Edit with your AWS, Clerk, etc. credentials

# Frontend
cp frontend/.env.example frontend/.env.local
# Edit with your API keys
```

### 3. Start Development Environment

```bash
# Using script (recommended)
./scripts/start-dev.sh

# Or using Make
make dev
```

This will:
- ✅ Check Docker is running
- ✅ Verify .env files exist
- ✅ Build/pull all Docker images
- ✅ Start all services
- ✅ Wait for health checks
- ✅ Run database migrations
- ✅ Show access URLs

### 4. Access Services

Once running:

| Service | URL | Description |
|---------|-----|-------------|
| **Frontend** | http://localhost:3000 | Next.js app |
| **Backend API** | http://localhost:8000 | FastAPI |
| **API Docs** | http://localhost:8000/docs | Swagger UI |
| **Qdrant Dashboard** | http://localhost:6333/dashboard | Vector DB |

---

## 📦 Services

### Core Services

1. **postgres** - PostgreSQL 15
   - Database for users, workspaces, files, agents, etc.
   - Health check: `pg_isready`
   - Volume: `postgres_data`

2. **qdrant** - Qdrant vector database
   - Stores document embeddings for RAG
   - Ports: 6333 (HTTP), 6334 (gRPC)
   - Volume: `qdrant_data`

3. **redis** - Redis cache
   - Celery broker for background tasks
   - Volume: `redis_data`

4. **backend** - FastAPI application
   - Hot reload enabled (mounts `./backend`)
   - Auto-restarts on code changes
   - Runs migrations on startup

5. **celery** - Background worker
   - Processes file vectorization
   - Auto-reload with watchdog
   - Runs alongside backend

6. **frontend** - Next.js application
   - Hot reload enabled (mounts `./frontend`)
   - Fast Refresh for React components
   - Excludes `node_modules` and `.next` from mount

### Optional Services (Dev Tools)

Start with `docker-compose --profile dev-tools up`:

- **pgadmin** - Database GUI (port 5050)
- **redis-commander** - Redis GUI (port 8081)

---

## 🛠️ Common Commands

### Using Makefile (Recommended)

```bash
# Show all commands
make help

# Development
make dev                # Start everything
make stop               # Stop everything
make restart            # Restart all
make restart-backend    # Restart backend only

# Logs
make logs               # Follow all logs
make logs-backend       # Follow backend logs
make logs-frontend      # Follow frontend logs

# Database
make migrate            # Run migrations
make migrate-create MSG="description"  # Create migration
make seed               # Seed database
make reset-db           # Reset database (WARNING: destroys data)
make psql               # Open PostgreSQL shell

# Testing
make test               # Run tests
make test-coverage      # Run with coverage
make lint               # Run linters
make format             # Format code

# Utilities
make status             # Show container status
make health             # Check service health
make urls               # Show all URLs
make shell-backend      # Open backend shell
make shell-frontend     # Open frontend shell
```

### Using docker-compose

```bash
# Start/Stop
docker-compose up -d
docker-compose down

# View logs
docker-compose logs -f
docker-compose logs -f backend

# Execute commands
docker-compose exec backend bash
docker-compose exec backend alembic upgrade head
docker-compose exec frontend npm install

# Restart services
docker-compose restart backend
docker-compose restart frontend

# View status
docker-compose ps
docker-compose top
```

---

## 🔧 Configuration

### Environment Variables

#### Backend (.env)

**Required:**
```bash
# Database
DATABASE_URL=postgresql://agentforge:password123@postgres:5432/agentforge

# AWS (for Bedrock, S3)
AWS_ACCESS_KEY_ID=your_key
AWS_SECRET_ACCESS_KEY=your_secret
AWS_REGION=us-east-1
S3_BUCKET=your-bucket

# Clerk (auth)
CLERK_SECRET_KEY=sk_test_...
CLERK_PUBLISHABLE_KEY=pk_test_...

# Security
SECRET_KEY=generate-with-openssl-rand-hex-32
ENCRYPTION_KEY=generate-with-fernet-generate-key
```

**Optional (have defaults):**
```bash
QDRANT_URL=http://qdrant:6333
REDIS_URL=redis://redis:6379/0
ENVIRONMENT=development
DEBUG=true
LOG_LEVEL=INFO
```

#### Frontend (.env.local)

**Required:**
```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY=pk_test_...
CLERK_SECRET_KEY=sk_test_...
```

**Optional:**
```bash
NEXT_PUBLIC_ENVIRONMENT=development
NEXT_PUBLIC_DEBUG=true
```

### Volume Mounts

Development mode mounts source code for hot reload:

```yaml
backend:
  volumes:
    - ./backend:/app          # Source code
    - backend_cache:/app/__pycache__  # Exclude cache

frontend:
  volumes:
    - ./frontend:/app         # Source code
    - /app/node_modules       # Exclude node_modules
    - /app/.next              # Exclude build cache
```

---

## 🐛 Troubleshooting

### Port Already in Use

```bash
# Find what's using port 8000
lsof -i :8000
# Kill the process
kill -9 <PID>
```

### Service Won't Start

```bash
# Check logs
make logs-backend

# Common issues:
# 1. Missing .env file → Copy from .env.example
# 2. Database connection failed → Check postgres is healthy
# 3. Port conflict → Stop conflicting service
```

### Database Connection Failed

```bash
# Check postgres is running
docker-compose ps postgres

# Check health
docker-compose exec postgres pg_isready -U agentforge

# Restart postgres
docker-compose restart postgres
```

### Hot Reload Not Working

**Backend:**
- Check volume mount: `docker-compose config | grep -A5 backend`
- Restart: `make restart-backend`

**Frontend:**
- Check `WATCHPACK_POLLING=true` in environment
- Clear cache: `docker-compose exec frontend rm -rf .next`
- Restart: `make restart-frontend`

### Out of Disk Space

```bash
# Clean up unused resources
make prune

# Full cleanup (WARNING: removes everything)
make clean
```

### Slow Performance on macOS

Add `:cached` to volume mounts in `docker-compose.override.yml`:

```yaml
volumes:
  - ./backend:/app:cached
```

---

## 🔒 Production Builds

### Build Production Images

```bash
# Build both images
make build-prod

# Or individually
docker build -t agentforge-backend:latest -f backend/Dockerfile backend/
docker build -t agentforge-frontend:latest -f frontend/Dockerfile frontend/
```

### Key Differences: Dev vs Production

| Feature | Development | Production |
|---------|------------|------------|
| **Image** | Single-stage, includes dev tools | Multi-stage, minimal |
| **Size** | ~800MB | ~300MB (backend), ~150MB (frontend) |
| **Hot Reload** | ✅ Enabled | ❌ Disabled |
| **Source Mount** | ✅ Mounted | ❌ Copied into image |
| **Security** | Root user OK | ✅ Non-root user |
| **Health Check** | Basic | ✅ Comprehensive |
| **Logging** | DEBUG level | INFO level |

### Production docker-compose

See `DEVOPS_GUIDE.md` Section 4.1 for full production deployment guide.

---

## 📊 Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Docker Network                        │
│  (agentforge-network)                                     │
│                                                         │
│  ┌──────────┐    ┌──────────┐    ┌──────────┐         │
│  │ Frontend │───▶│ Backend  │───▶│ Postgres │         │
│  │ Next.js  │    │ FastAPI  │    │   DB     │         │
│  │  :3000   │    │  :8000   │    │  :5432   │         │
│  └──────────┘    └──────────┘    └──────────┘         │
│                       │   │                             │
│                       │   │       ┌──────────┐         │
│                       │   └──────▶│  Qdrant  │         │
│                       │           │ Vector DB│         │
│                       │           │  :6333   │         │
│                       │           └──────────┘         │
│                       │                                 │
│                       │           ┌──────────┐         │
│                       └──────────▶│  Redis   │         │
│                                   │  Cache   │         │
│  ┌──────────┐                    │  :6379   │         │
│  │  Celery  │────────────────────┘          │         │
│  │  Worker  │                    └──────────┘         │
│  └──────────┘                                          │
└─────────────────────────────────────────────────────────┘
```

---

## ✅ Testing the Setup

### 1. Health Checks

```bash
make health
```

Should show:
```
Backend:  ✓ Healthy
Frontend: ✓ Healthy
Qdrant:   ✓ Healthy
Redis:    ✓ Healthy
Postgres: ✓ Healthy
```

### 2. Test Backend API

```bash
# Health endpoint
curl http://localhost:8000/health

# API docs
open http://localhost:8000/docs
```

### 3. Test Frontend

```bash
# Home page
open http://localhost:3000

# Should see: Landing page or login
```

### 4. Test Hot Reload

**Backend:**
```bash
# Edit app/main.py, add a comment
# Watch logs: make logs-backend
# Should see: "Detected file change, reloading..."
```

**Frontend:**
```bash
# Edit app/page.tsx, add text
# Watch browser: Should auto-refresh within 2 seconds
```

### 5. Test Database

```bash
# Open psql
make psql

# Run query
SELECT * FROM users;

# Exit
\q
```

---

## 📚 Next Steps

1. **Read specifications:**
   - `PHASE1_COMPLETION.md` - Task list
   - `DEVOPS_GUIDE.md` - Deployment guide
   - `BACKEND_SPEC.md` - API documentation

2. **Set up integrations:**
   - AWS Bedrock access
   - Clerk authentication
   - S3 bucket for file storage

3. **Run migrations:**
   ```bash
   make migrate
   make seed
   ```

4. **Start coding:**
   - Backend: `backend/app/`
   - Frontend: `frontend/app/`

---

## 🤝 Contributing

### Before Committing

```bash
# Format code
make format

# Run linters
make lint

# Run tests
make test

# Check types
make type-check
```

### Commit Messages

Follow conventional commits:
- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation
- `chore:` Maintenance
- `refactor:` Code refactoring
- `test:` Test changes

---

## 📞 Support

**Issues?**
- Check logs: `make logs`
- Check status: `make status`
- Check health: `make health`

**Still stuck?**
- Review DEVOPS_GUIDE.md Section 6: Troubleshooting
- Check Docker logs: `docker-compose logs -f`
- Restart everything: `make stop && make dev`

---

**Created:** February 12, 2026  
**Version:** 1.0  
**Status:** ✅ Complete and tested
