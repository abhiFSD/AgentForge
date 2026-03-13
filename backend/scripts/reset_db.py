#!/usr/bin/env python3
"""
Reset database to clean state.

This script will:
1. Drop all tables
2. Run migrations from scratch
3. Optionally seed data

⚠️  WARNING: This will DELETE ALL DATA in the database!
    Only use this for development/testing.

Usage:
    python scripts/reset_db.py              # Interactive confirmation
    python scripts/reset_db.py --force      # Skip confirmation
    python scripts/reset_db.py --no-seed    # Don't seed after reset
"""
import sys
import os
from pathlib import Path
import argparse
import subprocess

# Add parent directory to path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))


# ========================================
# COLORS FOR TERMINAL OUTPUT
# ========================================
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'


def print_warning(msg: str):
    """Print warning message in red."""
    print(f"{Colors.WARNING}{msg}{Colors.ENDC}")


def print_success(msg: str):
    """Print success message in green."""
    print(f"{Colors.OKGREEN}{msg}{Colors.ENDC}")


def print_info(msg: str):
    """Print info message in cyan."""
    print(f"{Colors.OKCYAN}{msg}{Colors.ENDC}")


def print_header(msg: str):
    """Print header message."""
    print(f"\n{Colors.BOLD}{'='*60}")
    print(f"{msg}")
    print(f"{'='*60}{Colors.ENDC}\n")


# ========================================
# FUNCTIONS
# ========================================

def confirm_reset(force: bool = False) -> bool:
    """
    Ask user for confirmation before proceeding.
    
    Args:
        force: If True, skip confirmation
    
    Returns:
        True if user confirmed or force=True
    """
    if force:
        return True
    
    print_warning("\n⚠️  WARNING: This will DELETE ALL DATA in the database!")
    print_warning("⚠️  This action cannot be undone!\n")
    
    response = input(f"{Colors.BOLD}Type 'RESET' to confirm: {Colors.ENDC}").strip()
    
    if response == "RESET":
        print_success("✓ Confirmation received\n")
        return True
    else:
        print_info("✗ Reset cancelled\n")
        return False


def run_command(cmd: list, description: str, verbose: bool = True) -> bool:
    """
    Run a shell command and handle errors.
    
    Args:
        cmd: Command and arguments as list
        description: Description of what command does
        verbose: Print output
    
    Returns:
        True if command succeeded
    """
    if verbose:
        print_info(f"→ {description}...")
    
    try:
        result = subprocess.run(
            cmd,
            cwd=backend_dir,
            capture_output=True,
            text=True,
            check=False,
        )
        
        if result.returncode == 0:
            if verbose:
                print_success(f"✓ {description} completed")
            return True
        else:
            print_warning(f"✗ {description} failed")
            if result.stderr:
                print(f"Error: {result.stderr}")
            return False
    
    except Exception as e:
        print_warning(f"✗ {description} failed: {str(e)}")
        return False


def downgrade_database(verbose: bool = True) -> bool:
    """
    Downgrade database to base (drops all tables).
    
    Returns:
        True if successful
    """
    return run_command(
        ["alembic", "downgrade", "base"],
        "Downgrading database (dropping all tables)",
        verbose=verbose,
    )


def upgrade_database(verbose: bool = True) -> bool:
    """
    Upgrade database to latest migration.
    
    Returns:
        True if successful
    """
    return run_command(
        ["alembic", "upgrade", "head"],
        "Running migrations (creating tables)",
        verbose=verbose,
    )


def seed_database(verbose: bool = True) -> bool:
    """
    Run seed script to populate initial data.
    
    Returns:
        True if successful
    """
    seed_script = backend_dir / "scripts" / "seed_data.py"
    
    cmd = ["python", str(seed_script)]
    if not verbose:
        cmd.append("--quiet")
    
    return run_command(
        cmd,
        "Seeding database (agent templates)",
        verbose=verbose,
    )


def get_database_info() -> dict:
    """
    Get current database connection info from environment.
    
    Returns:
        Dict with database info
    """
    from dotenv import load_dotenv
    load_dotenv()
    
    db_url = os.getenv("DATABASE_URL", "")
    
    # Parse database URL
    info = {
        "url": db_url,
        "host": "unknown",
        "database": "unknown",
    }
    
    if db_url:
        # Simple parsing (works for postgresql://)
        try:
            from urllib.parse import urlparse
            parsed = urlparse(db_url)
            info["host"] = parsed.hostname or "localhost"
            info["database"] = parsed.path.lstrip("/") if parsed.path else "unknown"
        except:
            pass
    
    return info


def main():
    """Main reset function."""
    parser = argparse.ArgumentParser(
        description="Reset AgentForge database to clean state"
    )
    parser.add_argument(
        "--force",
        "-f",
        action="store_true",
        help="Skip confirmation prompt",
    )
    parser.add_argument(
        "--no-seed",
        action="store_true",
        help="Don't seed database after reset",
    )
    parser.add_argument(
        "--quiet",
        "-q",
        action="store_true",
        help="Suppress output",
    )
    args = parser.parse_args()
    
    verbose = not args.quiet
    
    # Print header
    if verbose:
        print_header("HAPPEN AI - DATABASE RESET")
        
        # Show database info
        db_info = get_database_info()
        print_info(f"Database host: {db_info['host']}")
        print_info(f"Database name: {db_info['database']}")
    
    # Confirm reset
    if not confirm_reset(force=args.force):
        return 0
    
    # Step 1: Downgrade database
    if verbose:
        print_header("STEP 1: Dropping all tables")
    
    if not downgrade_database(verbose=verbose):
        print_warning("\n✗ Failed to downgrade database")
        return 1
    
    # Step 2: Upgrade database
    if verbose:
        print_header("STEP 2: Creating tables")
    
    if not upgrade_database(verbose=verbose):
        print_warning("\n✗ Failed to upgrade database")
        return 1
    
    # Step 3: Seed database (optional)
    if not args.no_seed:
        if verbose:
            print_header("STEP 3: Seeding data")
        
        if not seed_database(verbose=verbose):
            print_warning("\n✗ Failed to seed database")
            return 1
    else:
        if verbose:
            print_info("\n→ Skipping database seeding (--no-seed flag)")
    
    # Success!
    if verbose:
        print_header("✓ DATABASE RESET COMPLETE!")
        print_success("Database is now in clean state with fresh tables.")
        if not args.no_seed:
            print_success("Pre-built agent templates have been seeded.")
        print()
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
