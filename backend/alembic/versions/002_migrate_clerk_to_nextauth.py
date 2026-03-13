"""migrate clerk to nextauth

Revision ID: 002_nextauth
Revises: 001_initial
Create Date: 2026-02-13 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '002_nextauth'
down_revision = '001_initial'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """
    Migrate from Clerk to NextAuth authentication.
    
    Changes:
    - Drop clerk_id column
    - Add password_hash column (nullable for OAuth users)
    - Add google_id column (for Google OAuth)
    - Make email unique (it wasn't before since clerk_id was the unique identifier)
    """
    # Add new columns
    op.add_column('users', sa.Column('password_hash', sa.String(), nullable=True))
    op.add_column('users', sa.Column('google_id', sa.String(), nullable=True))
    
    # Create index on google_id
    op.create_index('ix_users_google_id', 'users', ['google_id'], unique=True)
    
    # Drop clerk_id column and its index
    op.drop_index('ix_users_clerk_id', table_name='users')
    op.drop_column('users', 'clerk_id')
    
    # Make email unique (if it's not already)
    # Note: This assumes no duplicate emails exist. If there are duplicates,
    # you need to clean them up first
    op.create_unique_constraint('uq_users_email', 'users', ['email'])


def downgrade() -> None:
    """
    Rollback to Clerk authentication.
    
    Note: This will lose password_hash and google_id data.
    Use with caution in production.
    """
    # Drop unique constraint on email
    op.drop_constraint('uq_users_email', 'users', type_='unique')
    
    # Add back clerk_id column
    op.add_column('users', sa.Column('clerk_id', sa.String(), nullable=True))
    op.create_index('ix_users_clerk_id', 'users', ['clerk_id'], unique=True)
    
    # Note: clerk_id will be NULL for all users after downgrade
    # You would need to manually sync with Clerk to populate it
    
    # Drop new columns
    op.drop_index('ix_users_google_id', table_name='users')
    op.drop_column('users', 'google_id')
    op.drop_column('users', 'password_hash')
