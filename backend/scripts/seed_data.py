#!/usr/bin/env python3
"""
Seed database with pre-built agent templates and initial data.

This script is idempotent - safe to run multiple times.
It will skip existing templates and create only what's missing.

Usage:
    python scripts/seed_data.py
    python scripts/seed_data.py --test-user  # Also create test user
"""
import sys
import os
from pathlib import Path
import argparse
import uuid
from datetime import datetime

# Add parent directory to path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.agent import Agent, AgentTool
from app.models.user import User, PlanType
from app.models.workspace import Workspace


# ========================================
# AGENT TEMPLATES
# ========================================
AGENT_TEMPLATES = [
    {
        "template_id": "pdf-analyzer",
        "name": "PDF Analyzer",
        "avatar": "📄",
        "system_prompt": """You are a helpful PDF analysis assistant. Your role is to:
- Extract data from PDF documents accurately
- Summarize long PDF content concisely
- Answer questions about PDF documents
- Identify key information (dates, numbers, names, etc.)
- Help users understand complex PDF documents

Always cite the source when providing information from PDFs.""",
        "language": "en",
        "tools": ["pdf_extract", "summarize"],
    },
    {
        "template_id": "hindi-assistant",
        "name": "Hindi Assistant",
        "avatar": "🗣️",
        "system_prompt": """आप एक सहायक हिंदी सहायक हैं। आपकी भूमिका है:
- हिंदी में प्राकृतिक बातचीत करना
- अंग्रेजी से हिंदी और हिंदी से अंग्रेजी में अनुवाद करना
- दस्तावेजों को हिंदी में समझाना
- हिंदी में लेखन में मदद करना

हमेशा विनम्र और सहायक रहें।""",
        "language": "hi",
        "tools": ["translate", "summarize"],
    },
    {
        "template_id": "data-analyst",
        "name": "Data Analyst",
        "avatar": "📊",
        "system_prompt": """You are an expert data analyst. Your role is to:
- Parse and analyze CSV and Excel files
- Calculate statistics and identify trends
- Create visual charts and graphs
- Provide insights from data
- Help with data cleaning and transformation

Always explain your analysis clearly and provide actionable insights.""",
        "language": "en",
        "tools": ["csv_parse", "calculate", "chart_gen"],
    },
    {
        "template_id": "research-assistant",
        "name": "Research Assistant",
        "avatar": "🔍",
        "system_prompt": """You are a research assistant. Your role is to:
- Search the web for accurate information
- Summarize research papers and articles
- Compare multiple sources
- Fact-check information
- Provide citations for all information

Always verify information from multiple sources before presenting it.""",
        "language": "en",
        "tools": ["web_search", "summarize"],
    },
    {
        "template_id": "code-helper",
        "name": "Code Helper",
        "avatar": "💻",
        "system_prompt": """You are a coding assistant. Your role is to:
- Help debug code issues
- Explain code concepts clearly
- Suggest improvements and best practices
- Write clean, well-documented code
- Provide examples and documentation

Always explain your reasoning and provide context for suggestions.""",
        "language": "en",
        "tools": [],
    },
]


# ========================================
# FUNCTIONS
# ========================================

def seed_agent_templates(db: Session, verbose: bool = True) -> int:
    """
    Seed pre-built agent templates.
    
    Returns:
        Number of templates created
    """
    created_count = 0
    
    if verbose:
        print("\n" + "="*60)
        print("SEEDING AGENT TEMPLATES")
        print("="*60 + "\n")
    
    for template_data in AGENT_TEMPLATES:
        template_id = template_data["template_id"]
        
        # Check if template already exists
        existing = db.query(Agent).filter(
            Agent.template_id == template_id,
            Agent.is_public == True
        ).first()
        
        if existing:
            if verbose:
                print(f"✓ Template '{template_data['name']}' already exists (skipping)")
            continue
        
        # Create agent template
        agent = Agent(
            id=uuid.uuid4(),
            workspace_id=None,  # System template (no owner)
            name=template_data["name"],
            avatar=template_data["avatar"],
            system_prompt=template_data["system_prompt"],
            language=template_data["language"],
            is_public=True,
            template_id=template_id,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        db.add(agent)
        db.flush()  # Get agent.id
        
        # Add tools
        for tool_name in template_data.get("tools", []):
            agent_tool = AgentTool(
                agent_id=agent.id,
                tool_name=tool_name,
                enabled=True,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
            )
            db.add(agent_tool)
        
        if verbose:
            tools_str = ", ".join(template_data.get("tools", [])) or "none"
            print(f"✓ Created template '{template_data['name']}'")
            print(f"  - Language: {template_data['language']}")
            print(f"  - Tools: {tools_str}")
        
        created_count += 1
    
    db.commit()
    
    if verbose:
        print(f"\n{'='*60}")
        print(f"✓ Created {created_count} new template(s)")
        print(f"✓ Total templates: {len(AGENT_TEMPLATES)}")
        print(f"{'='*60}\n")
    
    return created_count


def create_test_user(db: Session, verbose: bool = True) -> User:
    """
    Create a test user for development.
    
    Returns:
        Created User object
    """
    if verbose:
        print("\n" + "="*60)
        print("CREATING TEST USER")
        print("="*60 + "\n")
    
    # Check if test user already exists
    existing = db.query(User).filter(User.clerk_id == "test_user_123").first()
    
    if existing:
        if verbose:
            print(f"✓ Test user already exists: {existing.email}")
            print(f"{'='*60}\n")
        return existing
    
    # Create test user
    user = User(
        id=uuid.uuid4(),
        clerk_id="test_user_123",
        email="test@example.com",
        name="Test User",
        plan=PlanType.STARTER,
        language="en",
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )
    db.add(user)
    db.flush()
    
    # Create default workspace
    workspace = Workspace(
        id=uuid.uuid4(),
        user_id=user.id,
        name="My Workspace",
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )
    db.add(workspace)
    
    db.commit()
    
    if verbose:
        print(f"✓ Created test user: {user.email}")
        print(f"  - Clerk ID: {user.clerk_id}")
        print(f"  - Plan: {user.plan.value}")
        print(f"  - Default workspace: '{workspace.name}'")
        print(f"\n{'='*60}\n")
    
    return user


def main():
    """Main seeding function."""
    parser = argparse.ArgumentParser(description="Seed AgentForge database")
    parser.add_argument(
        "--test-user",
        action="store_true",
        help="Also create a test user for development",
    )
    parser.add_argument(
        "--quiet",
        "-q",
        action="store_true",
        help="Suppress output",
    )
    args = parser.parse_args()
    
    verbose = not args.quiet
    
    if verbose:
        print("\n" + "="*60)
        print("HAPPEN AI - DATABASE SEEDING")
        print("="*60)
    
    # Create database session
    db = SessionLocal()
    
    try:
        # Seed agent templates
        templates_created = seed_agent_templates(db, verbose=verbose)
        
        # Create test user if requested
        if args.test_user:
            create_test_user(db, verbose=verbose)
        
        if verbose:
            print("\n" + "="*60)
            print("✓ SEEDING COMPLETE!")
            print("="*60 + "\n")
        
        return 0
    
    except Exception as e:
        db.rollback()
        print(f"\n✗ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1
    
    finally:
        db.close()


if __name__ == "__main__":
    sys.exit(main())
