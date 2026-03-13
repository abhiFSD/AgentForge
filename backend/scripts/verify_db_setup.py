#!/usr/bin/env python3
"""
Verify database setup is correct.

Checks:
- Database connection
- Migration status
- Table existence
- Indexes
- Agent templates

Usage:
    python scripts/verify_db_setup.py
"""
import sys
import os
from pathlib import Path

# Add parent directory to path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from sqlalchemy import inspect, text
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.agent import Agent


# ========================================
# VERIFICATION FUNCTIONS
# ========================================

def check_connection(db: Session) -> bool:
    """Check database connection."""
    print("→ Checking database connection...")
    try:
        db.execute(text("SELECT 1"))
        print("  ✓ Database connected")
        return True
    except Exception as e:
        print(f"  ✗ Connection failed: {e}")
        return False


def check_migration_status(db: Session) -> bool:
    """Check Alembic migration status."""
    print("\n→ Checking migration status...")
    try:
        result = db.execute(text("SELECT version_num FROM alembic_version"))
        version = result.scalar()
        if version:
            print(f"  ✓ Migration applied: {version}")
            return True
        else:
            print("  ✗ No migrations applied")
            return False
    except Exception as e:
        print(f"  ✗ Migration check failed: {e}")
        print("  → Run: alembic upgrade head")
        return False


def check_tables(db: Session) -> bool:
    """Check all required tables exist."""
    print("\n→ Checking tables...")
    
    required_tables = [
        "users",
        "workspaces",
        "folders",
        "files",
        "agents",
        "agent_folders",
        "agent_tools",
        "agent_integrations",
        "integrations",
        "chat_sessions",
        "chat_messages",
        "usage",
    ]
    
    inspector = inspect(db.get_bind())
    existing_tables = inspector.get_table_names()
    
    all_exist = True
    for table in required_tables:
        if table in existing_tables:
            print(f"  ✓ {table}")
        else:
            print(f"  ✗ {table} - MISSING")
            all_exist = False
    
    if all_exist:
        print(f"\n  ✓ All {len(required_tables)} tables exist")
    else:
        print(f"\n  ✗ Some tables are missing")
        print("  → Run: alembic upgrade head")
    
    return all_exist


def check_indexes(db: Session) -> bool:
    """Check critical indexes exist."""
    print("\n→ Checking indexes...")
    
    critical_indexes = [
        ("users", "ix_users_clerk_id"),
        ("users", "ix_users_email"),
        ("files", "ix_files_vector_status"),
        ("chat_sessions", "ix_chat_sessions_user_last_message"),
        ("chat_messages", "ix_chat_messages_session_created"),
    ]
    
    inspector = inspect(db.get_bind())
    all_exist = True
    
    for table, index in critical_indexes:
        try:
            indexes = inspector.get_indexes(table)
            index_names = [idx["name"] for idx in indexes]
            
            if index in index_names:
                print(f"  ✓ {table}.{index}")
            else:
                print(f"  ✗ {table}.{index} - MISSING")
                all_exist = False
        except Exception as e:
            print(f"  ✗ {table}.{index} - ERROR: {e}")
            all_exist = False
    
    if all_exist:
        print(f"\n  ✓ All critical indexes exist")
    else:
        print(f"\n  ⚠ Some indexes are missing (may affect performance)")
    
    return all_exist


def check_agent_templates(db: Session) -> bool:
    """Check agent templates are seeded."""
    print("\n→ Checking agent templates...")
    
    try:
        templates = db.query(Agent).filter(
            Agent.is_public == True,
            Agent.workspace_id == None
        ).all()
        
        if len(templates) > 0:
            print(f"  ✓ {len(templates)} agent template(s) found:")
            for template in templates:
                print(f"    - {template.avatar} {template.name} ({template.language})")
            return True
        else:
            print("  ⚠ No agent templates found")
            print("  → Run: python scripts/seed_data.py")
            return False
    
    except Exception as e:
        print(f"  ✗ Template check failed: {e}")
        return False


def check_database_info(db: Session):
    """Display database information."""
    print("\n→ Database information:")
    
    try:
        # PostgreSQL version
        result = db.execute(text("SELECT version()"))
        version = result.scalar()
        print(f"  Version: {version.split(',')[0]}")
        
        # Database size
        result = db.execute(text("SELECT pg_size_pretty(pg_database_size(current_database()))"))
        size = result.scalar()
        print(f"  Size: {size}")
        
        # Table count
        result = db.execute(text(
            "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'public'"
        ))
        table_count = result.scalar()
        print(f"  Tables: {table_count}")
        
        # Row counts
        inspector = inspect(db.get_bind())
        tables = inspector.get_table_names()
        print("\n  Row counts:")
        for table in sorted(tables):
            try:
                result = db.execute(text(f"SELECT COUNT(*) FROM {table}"))
                count = result.scalar()
                if count > 0:
                    print(f"    {table}: {count}")
            except:
                pass
    
    except Exception as e:
        print(f"  ⚠ Could not retrieve info: {e}")


# ========================================
# MAIN
# ========================================

def main():
    """Run all verification checks."""
    print("=" * 60)
    print("HAPPEN AI - DATABASE SETUP VERIFICATION")
    print("=" * 60)
    
    # Create database session
    db = SessionLocal()
    
    try:
        # Run all checks
        checks = {
            "Connection": check_connection(db),
            "Migration Status": check_migration_status(db),
            "Tables": check_tables(db),
            "Indexes": check_indexes(db),
            "Agent Templates": check_agent_templates(db),
        }
        
        # Display database info
        check_database_info(db)
        
        # Summary
        print("\n" + "=" * 60)
        print("VERIFICATION SUMMARY")
        print("=" * 60)
        
        passed = 0
        failed = 0
        
        for check_name, result in checks.items():
            status = "✓ PASS" if result else "✗ FAIL"
            print(f"{check_name:.<40} {status}")
            if result:
                passed += 1
            else:
                failed += 1
        
        print("=" * 60)
        
        if failed == 0:
            print("✓ ALL CHECKS PASSED - Database is ready!")
            print("=" * 60 + "\n")
            return 0
        else:
            print(f"✗ {failed} CHECK(S) FAILED")
            print("=" * 60 + "\n")
            print("Next steps:")
            print("1. Run: alembic upgrade head")
            print("2. Run: python scripts/seed_data.py")
            print()
            return 1
    
    except Exception as e:
        print(f"\n✗ VERIFICATION ERROR: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    finally:
        db.close()


if __name__ == "__main__":
    sys.exit(main())
