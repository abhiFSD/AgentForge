#!/usr/bin/env python3
"""
Seed Agent Templates
Populate agent templates into the database on startup.
"""

import sys
import os
from pathlib import Path

# Add parent directory to path to import app modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.data.agent_templates import get_all_templates


def seed_agent_templates(db: Session) -> None:
    """
    Seed agent templates
    
    This function is idempotent - it can be run multiple times safely.
    Templates are stored in code (app/data/agent_templates.py) and loaded
    dynamically, so no database storage is needed.
    
    Args:
        db: Database session
    """
    templates = get_all_templates()
    
    print("=" * 60)
    print("AGENT TEMPLATES SEED")
    print("=" * 60)
    print(f"\n✓ {len(templates)} agent templates available\n")
    
    for template in templates:
        print(f"  • {template['avatar']} {template['name']}")
        print(f"    Category: {template['category']}")
        print(f"    Tools: {', '.join(template['default_tools'])}")
        print(f"    Description: {template['description'][:80]}...")
        print()
    
    print("=" * 60)
    print("Templates are loaded from code - no database seeding needed.")
    print("They are available via GET /api/agents/templates")
    print("=" * 60)


def main():
    """Main entry point"""
    print("\n🌱 Starting agent template seed...\n")
    
    db = SessionLocal()
    try:
        seed_agent_templates(db)
        print("\n✅ Seed completed successfully!\n")
    except Exception as e:
        print(f"\n❌ Error during seed: {str(e)}\n")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
