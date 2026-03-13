# Quick Database Reference Card

**Quick commands for AgentForge database management**

## Setup (First Time)

```bash
# 1. Configure
export DATABASE_URL="postgresql://user:pass@localhost:5432/agentforge"

# 2. Migrate
alembic upgrade head

# 3. Seed
python scripts/seed_data.py

# 4. Verify
python scripts/verify_db_setup.py
```

---

## Daily Development

```bash
# Reset database
python scripts/reset_db.py --force

# Check status
python scripts/verify_db_setup.py

# View health
curl http://localhost:8000/health
```

---

## Migrations

```bash
# Create migration
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head

# Rollback 1 step
alembic downgrade -1

# Check status
alembic current

# View history
alembic history
```

---

## Scripts

| Command | Purpose |
|---------|---------|
| `python scripts/seed_data.py` | Add agent templates |
| `python scripts/seed_data.py --test-user` | Add templates + test user |
| `python scripts/reset_db.py --force` | Reset database |
| `python scripts/verify_db_setup.py` | Check setup |

---

## Health Checks

| Endpoint | Purpose |
|----------|---------|
| `/health` | Basic health |
| `/api/v1/health/database` | Database details |
| `/api/v1/health/ready` | Readiness probe |
| `/api/v1/health/live` | Liveness probe |

---

## Database Access

```bash
# Connect to database
psql $DATABASE_URL

# Useful commands:
\dt              # List tables
\d users         # Describe table
\di              # List indexes
SELECT COUNT(*) FROM users;
```

---

## Common Issues

| Problem | Solution |
|---------|----------|
| Connection refused | `pg_isready -h localhost -p 5432` |
| Tables exist | `python scripts/reset_db.py --force` |
| No templates | `python scripts/seed_data.py` |
| Migration conflict | `alembic stamp head` |

---

## Environment

```bash
# Required
DATABASE_URL=postgresql://user:pass@host:port/database

# Local Docker
DATABASE_URL=postgresql://agentforge:password123@localhost:5432/agentforge
```

---

## File Locations

```
alembic/versions/001_initial_schema.py  ← Initial migration
scripts/seed_data.py                     ← Seed templates
scripts/reset_db.py                      ← Reset DB
scripts/verify_db_setup.py               ← Verify setup
DATABASE_SETUP.md                        ← Full guide
```

---

## Quick Verification

```python
# Test connection
from app.db.session import SessionLocal
from sqlalchemy import text

db = SessionLocal()
db.execute(text("SELECT 1"))
print("✓ Connected")
```

---

## Production

```bash
# NEVER use reset_db.py in production!

# Backup first
pg_dump $DATABASE_URL > backup.sql

# Apply migrations
alembic upgrade head

# Verify
curl https://api.agentforge.com/health/database
```

---

**Full documentation:** `DATABASE_SETUP.md`  
**Scripts reference:** `scripts/README.md`  
**Completion report:** `ALEMBIC_SETUP_COMPLETE.md`
