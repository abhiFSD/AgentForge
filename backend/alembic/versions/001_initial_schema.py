"""Initial schema

Revision ID: 001
Revises: 
Create Date: 2026-02-12 23:15:00

Creates all tables for AgentForge:
- users, workspaces, folders, files
- agents, agent_folders, agent_tools, agent_integrations
- integrations, chat_sessions, chat_messages
- usage

Includes indexes, foreign keys, and constraints for performance and data integrity.
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create all tables and indexes."""
    
    # Create ENUM types
    plan_type = postgresql.ENUM('free', 'starter', 'pro', 'team', name='plantype')
    plan_type.create(op.get_bind())
    
    vector_status = postgresql.ENUM('pending', 'processing', 'ready', 'error', name='vectorstatus')
    vector_status.create(op.get_bind())
    
    integration_type = postgresql.ENUM(
        'google_calendar', 'google_drive', 'postgresql', 'mysql', 
        'custom_api', 'ssh', 'notion', 'google_sheets',
        name='integrationtype'
    )
    integration_type.create(op.get_bind())
    
    integration_status = postgresql.ENUM('active', 'error', 'revoked', name='integrationstatus')
    integration_status.create(op.get_bind())
    
    message_role = postgresql.ENUM('user', 'assistant', 'tool', name='messagerole')
    message_role.create(op.get_bind())
    
    # ========================================
    # USERS TABLE
    # ========================================
    op.create_table(
        'users',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('clerk_id', sa.String(), nullable=False),
        sa.Column('email', sa.String(), nullable=False),
        sa.Column('name', sa.String(), nullable=True),
        sa.Column('plan', plan_type, nullable=False, server_default='free'),
        sa.Column('language', sa.String(), nullable=False, server_default='en'),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
    )
    
    # Users indexes
    op.create_index('ix_users_id', 'users', ['id'])
    op.create_index('ix_users_clerk_id', 'users', ['clerk_id'], unique=True)
    op.create_index('ix_users_email', 'users', ['email'])
    op.create_index('ix_users_plan', 'users', ['plan'])
    
    # ========================================
    # WORKSPACES TABLE
    # ========================================
    op.create_table(
        'workspaces',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
    )
    
    # Workspaces indexes
    op.create_index('ix_workspaces_id', 'workspaces', ['id'])
    op.create_index('ix_workspaces_user_id', 'workspaces', ['user_id'])
    
    # ========================================
    # FOLDERS TABLE
    # ========================================
    op.create_table(
        'folders',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('workspace_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('parent_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.ForeignKeyConstraint(['workspace_id'], ['workspaces.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['parent_id'], ['folders.id'], ondelete='CASCADE'),
    )
    
    # Folders indexes
    op.create_index('ix_folders_id', 'folders', ['id'])
    op.create_index('ix_folders_workspace_id', 'folders', ['workspace_id'])
    op.create_index('ix_folders_parent_id', 'folders', ['parent_id'])
    
    # ========================================
    # FILES TABLE
    # ========================================
    op.create_table(
        'files',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('folder_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('s3_key', sa.String(), nullable=False),
        sa.Column('file_type', sa.String(), nullable=True),
        sa.Column('size_bytes', sa.BigInteger(), nullable=True),
        sa.Column('vector_status', vector_status, nullable=False, server_default='pending'),
        sa.Column('vector_error', sa.String(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.ForeignKeyConstraint(['folder_id'], ['folders.id'], ondelete='CASCADE'),
    )
    
    # Files indexes
    op.create_index('ix_files_id', 'files', ['id'])
    op.create_index('ix_files_folder_id', 'files', ['folder_id'])
    op.create_index('ix_files_vector_status', 'files', ['vector_status'])
    
    # ========================================
    # INTEGRATIONS TABLE
    # ========================================
    op.create_table(
        'integrations',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('type', integration_type, nullable=False),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('config', sa.String(), nullable=True),  # Encrypted JSON
        sa.Column('status', integration_status, nullable=False, server_default='active'),
        sa.Column('last_tested_at', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
    )
    
    # Integrations indexes
    op.create_index('ix_integrations_id', 'integrations', ['id'])
    op.create_index('ix_integrations_user_id', 'integrations', ['user_id'])
    op.create_index('ix_integrations_type', 'integrations', ['type'])
    
    # ========================================
    # AGENTS TABLE
    # ========================================
    op.create_table(
        'agents',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('workspace_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('avatar', sa.String(), nullable=True, server_default='🤖'),
        sa.Column('system_prompt', sa.Text(), nullable=True),
        sa.Column('language', sa.String(), nullable=False, server_default='en'),
        sa.Column('is_public', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('template_id', sa.String(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.ForeignKeyConstraint(['workspace_id'], ['workspaces.id'], ondelete='CASCADE'),
    )
    
    # Agents indexes
    op.create_index('ix_agents_id', 'agents', ['id'])
    op.create_index('ix_agents_workspace_id', 'agents', ['workspace_id'])
    op.create_index('ix_agents_is_public', 'agents', ['is_public'])
    op.create_index('ix_agents_template_id', 'agents', ['template_id'])
    
    # ========================================
    # AGENT_FOLDERS TABLE (Junction)
    # ========================================
    op.create_table(
        'agent_folders',
        sa.Column('agent_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('folder_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.PrimaryKeyConstraint('agent_id', 'folder_id'),
        sa.ForeignKeyConstraint(['agent_id'], ['agents.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['folder_id'], ['folders.id'], ondelete='CASCADE'),
    )
    
    # ========================================
    # AGENT_TOOLS TABLE
    # ========================================
    op.create_table(
        'agent_tools',
        sa.Column('agent_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('tool_name', sa.String(), nullable=False),
        sa.Column('enabled', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('config', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.PrimaryKeyConstraint('agent_id', 'tool_name'),
        sa.ForeignKeyConstraint(['agent_id'], ['agents.id'], ondelete='CASCADE'),
    )
    
    # ========================================
    # AGENT_INTEGRATIONS TABLE (Junction)
    # ========================================
    op.create_table(
        'agent_integrations',
        sa.Column('agent_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('integration_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('permissions', sa.Text(), nullable=True),  # JSON
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.PrimaryKeyConstraint('agent_id', 'integration_id'),
        sa.ForeignKeyConstraint(['agent_id'], ['agents.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['integration_id'], ['integrations.id'], ondelete='CASCADE'),
    )
    
    # ========================================
    # CHAT_SESSIONS TABLE
    # ========================================
    op.create_table(
        'chat_sessions',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('agent_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('title', sa.String(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('last_message_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['agent_id'], ['agents.id'], ondelete='SET NULL'),
    )
    
    # Chat sessions indexes
    op.create_index('ix_chat_sessions_id', 'chat_sessions', ['id'])
    op.create_index('ix_chat_sessions_user_id', 'chat_sessions', ['user_id'])
    op.create_index('ix_chat_sessions_agent_id', 'chat_sessions', ['agent_id'])
    op.create_index('ix_chat_sessions_last_message_at', 'chat_sessions', ['last_message_at'])
    op.create_index('ix_chat_sessions_user_last_message', 'chat_sessions', ['user_id', 'last_message_at'])
    
    # ========================================
    # CHAT_MESSAGES TABLE
    # ========================================
    op.create_table(
        'chat_messages',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('session_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('role', message_role, nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('tool_calls', sa.Text(), nullable=True),
        sa.Column('tool_results', sa.Text(), nullable=True),
        sa.Column('sources', sa.Text(), nullable=True),
        sa.Column('tokens_input', sa.BigInteger(), nullable=True),
        sa.Column('tokens_output', sa.BigInteger(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.ForeignKeyConstraint(['session_id'], ['chat_sessions.id'], ondelete='CASCADE'),
    )
    
    # Chat messages indexes
    op.create_index('ix_chat_messages_id', 'chat_messages', ['id'])
    op.create_index('ix_chat_messages_session_id', 'chat_messages', ['session_id'])
    op.create_index('ix_chat_messages_role', 'chat_messages', ['role'])
    op.create_index('ix_chat_messages_created_at', 'chat_messages', ['created_at'])
    op.create_index('ix_chat_messages_session_created', 'chat_messages', ['session_id', 'created_at'])
    
    # ========================================
    # USAGE TABLE
    # ========================================
    op.create_table(
        'usage',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('date', sa.Date(), nullable=False),
        sa.Column('input_tokens', sa.BigInteger(), nullable=False, server_default='0'),
        sa.Column('output_tokens', sa.BigInteger(), nullable=False, server_default='0'),
        sa.Column('files_uploaded', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('messages_sent', sa.Integer(), nullable=False, server_default='0'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.UniqueConstraint('user_id', 'date', name='unique_user_date'),
    )
    
    # Usage indexes
    op.create_index('ix_usage_user_id', 'usage', ['user_id'])
    op.create_index('ix_usage_date', 'usage', ['date'])
    op.create_index('ix_usage_user_date', 'usage', ['user_id', 'date'])


def downgrade() -> None:
    """Drop all tables and ENUM types."""
    
    # Drop tables in reverse order (respecting foreign keys)
    op.drop_table('usage')
    op.drop_table('chat_messages')
    op.drop_table('chat_sessions')
    op.drop_table('agent_integrations')
    op.drop_table('agent_tools')
    op.drop_table('agent_folders')
    op.drop_table('agents')
    op.drop_table('integrations')
    op.drop_table('files')
    op.drop_table('folders')
    op.drop_table('workspaces')
    op.drop_table('users')
    
    # Drop ENUM types
    op.execute('DROP TYPE IF EXISTS messagerole')
    op.execute('DROP TYPE IF EXISTS integrationstatus')
    op.execute('DROP TYPE IF EXISTS integrationtype')
    op.execute('DROP TYPE IF EXISTS vectorstatus')
    op.execute('DROP TYPE IF EXISTS plantype')
