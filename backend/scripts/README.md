# Database Management Scripts

Utility scripts for managing the AgentForge database.

## Available Scripts

### 1. `seed_data.py` - Seed Database

Populates database with pre-built agent templates and optional test data.

**Usage:**
```bash
# Seed agent templates
python scripts/seed_data.py

# Seed templates + test user
python scripts/seed_data.py --test-user

# Quiet mode (no output)
python scripts/seed_data.py --quiet
```

**What it seeds:**
- 📄 PDF Analyzer
- 🗣️ Hindi Assistant
- 📊 Data Analyst
- 🔍 Research Assistant
- 💻 Code Helper

**Idempotent:** Safe to run multiple times (won't create duplicates)

---

### 2. `reset_db.py` - Reset Database

⚠️ **WARNING**: Deletes all data and recreates database from scratch.

**Usage:**
```bash
# Interactive (asks for confirmation)
python scripts/reset_db.py

# Force (skip confirmation)
python scripts/reset_db.py --force

# Don't seed after reset
python scripts/reset_db.py --no-seed

# Quiet mode
python scripts/reset_db.py --quiet
```

**What it does:**
1. Drops all tables (`alembic downgrade base`)
2. Creates all tables (`alembic upgrade head`)
3. Seeds agent templates (unless `--no-seed`)

**Use for:**
- Development
- Testing
- Fresh start

**Never use in production!**

---

### 3. `verify_db_setup.py` - Verify Setup

Checks that database is correctly configured and ready to use.

**Usage:**
```bash
python scripts/verify_db_setup.py
```

**What it checks:**
- ✓ Database connection
- ✓ Migration status
- ✓ All tables exist
- ✓ Critical indexes exist
- ✓ Agent templates seeded

**Example output:**
```
============================================================
HAPPEN AI - DATABASE SETUP VERIFICATION
============================================================

→ Checking database connection...
  ✓ Database connected

→ Checking migration status...
  ✓ Migration applied: 001

→ Checking tables...
  ✓ users
  ✓ workspaces
  ✓ folders
  ✓ files
  ✓ agents
  ...
  ✓ All 12 tables exist

→ Checking indexes...
  ✓ users.ix_users_clerk_id
  ✓ users.ix_users_email
  ...

→ Checking agent templates...
  ✓ 5 agent template(s) found:
    - 📄 PDF Analyzer (en)
    - 🗣️ Hindi Assistant (hi)
    - 📊 Data Analyst (en)
    - 🔍 Research Assistant (en)
    - 💻 Code Helper (en)

============================================================
VERIFICATION SUMMARY
============================================================
Connection................................. ✓ PASS
Migration Status........................... ✓ PASS
Tables..................................... ✓ PASS
Indexes.................................... ✓ PASS
Agent Templates............................ ✓ PASS
============================================================
✓ ALL CHECKS PASSED - Database is ready!
```

---

## Quick Start Workflow

### First Time Setup

```bash
# 1. Set up environment
cp .env.example .env
# Edit .env with your DATABASE_URL

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run migrations
alembic upgrade head

# 4. Seed data
python scripts/seed_data.py

# 5. Verify everything works
python scripts/verify_db_setup.py
```

### Development Workflow

```bash
# Reset database to clean state
python scripts/reset_db.py --force

# Make model changes in app/models/*.py

# Generate migration
alembic revision --autogenerate -m "Description of change"

# Review and edit the migration file

# Apply migration
alembic upgrade head

# Verify
python scripts/verify_db_setup.py
```

### Production Workflow

```bash
# NEVER use reset_db.py in production!

# 1. Backup database first
pg_dump $DATABASE_URL > backup_$(date +%Y%m%d).sql

# 2. Test migration on staging
alembic upgrade head  # on staging

# 3. Apply to production
alembic upgrade head  # on production

# 4. Verify
curl https://api.agentforge.com/health/database
```

---

## Common Tasks

### Add New Agent Template

Edit `seed_data.py` and add to `AGENT_TEMPLATES`:

```python
{
    "template_id": "my-agent",
    "name": "My Agent",
    "avatar": "🤖",
    "system_prompt": "You are a helpful assistant...",
    "language": "en",
    "tools": ["tool1", "tool2"],
}
```

Then run:
```bash
python scripts/seed_data.py
```

### Create Test User

```bash
python scripts/seed_data.py --test-user
```

**Created user:**
- Email: `test@example.com`
- Clerk ID: `test_user_123`
- Plan: Starter
- Workspace: "My Workspace"

### Check Migration Status

```bash
# Current version
alembic current

# History
alembic history

# Pending migrations
alembic show
```

### Rollback Migration

```bash
# Rollback 1 step
alembic downgrade -1

# Rollback to specific version
alembic downgrade <revision_id>

# Rollback all
alembic downgrade base
```

---

## Environment Variables

Required in `.env`:

```bash
# Database connection
DATABASE_URL=postgresql://user:password@host:port/database

# Examples:
# Local Docker:
DATABASE_URL=postgresql://agentforge:password123@localhost:5432/agentforge

# AWS RDS:
DATABASE_URL=postgresql://admin:secret@db.xyz.rds.amazonaws.com:5432/agentforge_prod

# Heroku-style (postgres:// gets converted to postgresql://):
DATABASE_URL=postgres://user:pass@host:5432/db
```

---

## Troubleshooting

### "No module named 'app'"

**Cause:** Python can't find app modules

**Fix:**
```bash
# Run from backend/ directory
cd backend
python scripts/seed_data.py
```

### "Connection refused"

**Cause:** PostgreSQL not running or wrong connection string

**Fix:**
```bash
# Check PostgreSQL is running
pg_isready -h localhost -p 5432

# Check DATABASE_URL
echo $DATABASE_URL

# Test connection
psql $DATABASE_URL -c "SELECT 1"
```

### "Tables already exist"

**Cause:** Running migrations when tables already exist

**Fix:**
```bash
# Option 1: Stamp as current version
alembic stamp head

# Option 2: Reset and re-migrate
python scripts/reset_db.py --force
```

### "Module alembic not found"

**Cause:** Dependencies not installed

**Fix:**
```bash
pip install -r requirements.txt
```

---

## Script Reference

| Script | Purpose | Safe to Re-run? | Production? |
|--------|---------|-----------------|-------------|
| `seed_data.py` | Add templates | ✓ Yes (idempotent) | ✓ Safe |
| `reset_db.py` | Reset DB | ✓ Yes | ✗ **NEVER** |
| `verify_db_setup.py` | Check setup | ✓ Yes (read-only) | ✓ Safe |

---

## Related Documentation

- [DATABASE_SETUP.md](../DATABASE_SETUP.md) - Complete database setup guide
- [DEVOPS_GUIDE.md](../../DEVOPS_GUIDE.md) - Deployment and operations
- [BACKEND_SPEC.md](../../BACKEND_SPEC.md) - Backend architecture

---

## Support

For issues:
1. Run `verify_db_setup.py` to diagnose
2. Check logs in `alembic.log`
3. Review migration files in `alembic/versions/`
4. Check environment variables
5. Test database connection with `psql`

For questions, contact the development team.
