# Database Setup Guide - AgentForge

Complete guide for setting up and managing the AgentForge database with Alembic migrations.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Initial Setup](#initial-setup)
3. [Running Migrations](#running-migrations)
4. [Seeding Data](#seeding-data)
5. [Database Reset](#database-reset)
6. [Health Checks](#health-checks)
7. [Common Tasks](#common-tasks)
8. [Troubleshooting](#troubleshooting)

---

## Prerequisites

Before starting, ensure you have:

- **Python 3.11+** installed
- **PostgreSQL** running (local or remote)
- **Environment variables** configured in `.env`

### Required Environment Variables

```bash
# PostgreSQL connection
DATABASE_URL=postgresql://user:password@localhost:5432/agentforge

# Example for local Docker:
DATABASE_URL=postgresql://agentforge:password123@localhost:5432/agentforge

# Example for AWS RDS:
DATABASE_URL=postgresql://admin:secret@db.xyz.rds.amazonaws.com:5432/agentforge_prod
```

---

## Initial Setup

### Step 1: Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

This will install:
- `sqlalchemy` - ORM
- `alembic` - Database migrations
- `psycopg2-binary` - PostgreSQL adapter

### Step 2: Configure Database

Edit `.env` file:

```bash
# Copy example
cp .env.example .env

# Edit with your database credentials
nano .env
```

### Step 3: Test Database Connection

```bash
# Python test
python -c "from app.db.session import SessionLocal; db = SessionLocal(); print('✓ Database connected!')"
```

If you see `✓ Database connected!`, you're ready to proceed.

---

## Running Migrations

Alembic manages database schema changes through migrations.

### Apply All Migrations

```bash
# Upgrade to latest version
alembic upgrade head
```

**What this does:**
- Creates all tables (users, workspaces, folders, files, agents, etc.)
- Creates indexes for performance
- Sets up foreign key constraints
- Creates ENUM types

### Check Migration Status

```bash
# Show current migration version
alembic current

# Show migration history
alembic history

# Show pending migrations
alembic show
```

**Expected output after initial setup:**
```
INFO  [alembic.runtime.migration] Running upgrade -> 001, Initial schema
Current revision: 001
```

### Upgrade/Downgrade Migrations

```bash
# Upgrade to specific version
alembic upgrade <revision_id>

# Upgrade by 1 step
alembic upgrade +1

# Downgrade by 1 step
alembic downgrade -1

# Downgrade to specific version
alembic downgrade <revision_id>

# Downgrade all (drop all tables)
alembic downgrade base
```

---

## Seeding Data

The seed script populates the database with pre-built agent templates.

### Seed Agent Templates

```bash
python scripts/seed_data.py
```

**What this creates:**
- 5 pre-built agent templates:
  - 📄 PDF Analyzer
  - 🗣️ Hindi Assistant
  - 📊 Data Analyst
  - 🔍 Research Assistant
  - 💻 Code Helper

**Output:**
```
============================================================
SEEDING AGENT TEMPLATES
============================================================

✓ Created template 'PDF Analyzer'
  - Language: en
  - Tools: pdf_extract, summarize

✓ Created template 'Hindi Assistant'
  - Language: hi
  - Tools: translate, summarize

...

✓ Created 5 new template(s)
✓ Total templates: 5
```

### Seed With Test User (Development)

```bash
python scripts/seed_data.py --test-user
```

**What this creates:**
- All agent templates (as above)
- Test user: `test@example.com`
- Default workspace: "My Workspace"

**Test credentials:**
- Email: `test@example.com`
- Clerk ID: `test_user_123`
- Plan: Starter

### Idempotent Seeding

The seed script is **idempotent** - you can run it multiple times safely.

It will:
- Skip existing templates
- Only create what's missing
- Never duplicate data

---

## Database Reset

⚠️ **WARNING**: This will **DELETE ALL DATA**!

Use only for development/testing.

### Interactive Reset

```bash
python scripts/reset_db.py
```

You'll be prompted to confirm:
```
⚠️  WARNING: This will DELETE ALL DATA in the database!
⚠️  This action cannot be undone!

Type 'RESET' to confirm: RESET
```

### Force Reset (Skip Confirmation)

```bash
python scripts/reset_db.py --force
```

### Reset Without Seeding

```bash
python scripts/reset_db.py --no-seed
```

### What Reset Does

1. **Drop all tables** (via `alembic downgrade base`)
2. **Create all tables** (via `alembic upgrade head`)
3. **Seed data** (via `seed_data.py`) - optional

**After reset:**
- Fresh database with empty tables
- All migrations applied
- Agent templates seeded (if not --no-seed)

---

## Health Checks

Check database connectivity and status.

### API Health Check

```bash
# Start the API
uvicorn app.main:app --reload

# Check health
curl http://localhost:8000/health
```

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2026-02-12T23:15:00Z",
  "version": "1.0.0",
  "environment": "development",
  "services": {
    "database": {
      "status": "healthy",
      "type": "postgresql"
    }
  }
}
```

### Detailed Database Health

```bash
curl http://localhost:8000/api/v1/health/database
```

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2026-02-12T23:15:00Z",
  "database": {
    "status": "connected",
    "version": "PostgreSQL 15.3",
    "migration": "001",
    "tables": 12,
    "pool": {
      "size": 5,
      "checked_in": 4,
      "checked_out": 1
    }
  }
}
```

### CLI Health Check

```bash
# Quick connection test
python -c "
from app.db.session import SessionLocal
from sqlalchemy import text

db = SessionLocal()
try:
    result = db.execute(text('SELECT version()'))
    print('✓ Database connected')
    print('Version:', result.scalar())
finally:
    db.close()
"
```

---

## Common Tasks

### Create a New Migration

When you modify models:

```bash
# Auto-generate migration from model changes
alembic revision --autogenerate -m "Add new column to users"

# Manual migration (empty template)
alembic revision -m "Add custom index"
```

**Edit the generated file:**
```python
# alembic/versions/002_add_new_column.py

def upgrade():
    op.add_column('users', sa.Column('avatar_url', sa.String(), nullable=True))

def downgrade():
    op.drop_column('users', 'avatar_url')
```

**Apply the migration:**
```bash
alembic upgrade head
```

### View Database Tables

```bash
# Connect to PostgreSQL
psql -h localhost -U agentforge -d agentforge

# List all tables
\dt

# Describe a table
\d users

# View table contents
SELECT * FROM users;
```

**Using Python:**
```python
from app.db.session import SessionLocal
from app.models.user import User

db = SessionLocal()
users = db.query(User).all()
for user in users:
    print(f"{user.email} - {user.plan}")
db.close()
```

### Backup Database

```bash
# Local backup
pg_dump -h localhost -U agentforge agentforge > backup_$(date +%Y%m%d).sql

# Compressed backup
pg_dump -h localhost -U agentforge agentforge | gzip > backup.sql.gz

# Restore from backup
psql -h localhost -U agentforge agentforge < backup.sql
```

### Check Table Sizes

```bash
psql -h localhost -U agentforge -d agentforge -c "
SELECT 
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;
"
```

---

## Troubleshooting

### Migration Conflicts

**Problem:** Migration history is out of sync

```bash
# Check current revision
alembic current

# If it shows wrong revision, stamp the correct one
alembic stamp head
```

### Connection Refused

**Problem:** Can't connect to database

```bash
# Check PostgreSQL is running
pg_isready -h localhost -p 5432

# Check DATABASE_URL is correct
echo $DATABASE_URL

# Test connection
psql $DATABASE_URL -c "SELECT 1"
```

### Tables Already Exist

**Problem:** `alembic upgrade head` fails because tables exist

**Solution 1:** Stamp the database
```bash
# Mark database as already at this version
alembic stamp head
```

**Solution 2:** Reset and re-migrate
```bash
python scripts/reset_db.py --force
```

### Permission Denied

**Problem:** User doesn't have permission to create tables

```sql
-- Connect as superuser
psql -U postgres

-- Grant permissions
GRANT ALL PRIVILEGES ON DATABASE agentforge TO agentforge;
GRANT ALL ON SCHEMA public TO agentforge;
```

### Encoding Issues

**Problem:** UTF-8 encoding errors

```sql
-- Ensure database uses UTF-8
CREATE DATABASE agentforge 
  WITH ENCODING='UTF8' 
  LC_COLLATE='en_US.UTF-8' 
  LC_CTYPE='en_US.UTF-8' 
  TEMPLATE=template0;
```

### Out of Memory

**Problem:** Large dataset causes memory issues

**Solution:** Use server-side cursors
```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    execution_options={"stream_results": True}
)
```

---

## Migration Best Practices

1. **Always review auto-generated migrations** before running
2. **Test migrations on dev database first**
3. **Backup production database** before migrating
4. **Write reversible migrations** (proper downgrade)
5. **Avoid data loss** in migrations (use data migrations if needed)
6. **Keep migrations small** (one logical change per migration)
7. **Never edit applied migrations** (create new ones instead)

---

## Database Schema

### Tables Created

| Table | Purpose | Key Columns |
|-------|---------|-------------|
| `users` | User accounts | clerk_id, email, plan |
| `workspaces` | User workspaces | user_id, name |
| `folders` | Document folders | workspace_id, parent_id |
| `files` | Uploaded files | folder_id, s3_key, vector_status |
| `agents` | AI agents | workspace_id, name, system_prompt |
| `agent_folders` | Agent-Folder links | agent_id, folder_id |
| `agent_tools` | Agent tools config | agent_id, tool_name |
| `agent_integrations` | Agent-Integration links | agent_id, integration_id |
| `integrations` | External integrations | user_id, type, config |
| `chat_sessions` | Chat conversations | user_id, agent_id |
| `chat_messages` | Individual messages | session_id, role, content |
| `usage` | Usage tracking | user_id, date, tokens |

### Key Indexes

Performance indexes on:
- `users.clerk_id` (unique)
- `users.email`
- `files.vector_status`
- `chat_sessions.user_id, last_message_at`
- `chat_messages.session_id, created_at`
- `usage.user_id, date` (unique composite)

---

## Next Steps

After database setup:

1. ✅ Database tables created
2. ✅ Agent templates seeded
3. ⬜ Configure Qdrant (vector database)
4. ⬜ Set up AWS S3 (file storage)
5. ⬜ Configure Clerk (authentication)
6. ⬜ Start backend server
7. ⬜ Test API endpoints

See [QUICK_START.md](QUICK_START.md) for full setup instructions.

---

## Support

For issues:
1. Check [Troubleshooting](#troubleshooting) section
2. Check Alembic logs: `alembic.log`
3. Check application logs
4. Review migration files in `alembic/versions/`

For questions, contact the development team.
