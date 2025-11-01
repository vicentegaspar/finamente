"""Add calendar_events table

Revision ID: 004_add_calendar_events
Revises: 003_add_wishlist_table
Create Date: 2024-01-01 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '004_add_calendar_events'
down_revision = '003_add_wishlist'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Criar enum para tipo de evento
    calendar_event_type_enum = postgresql.ENUM(
        'transaction',
        'debt',
        'credit_card',
        'wishlist',
        'custom',
        name='calendareventtype'
    )
    calendar_event_type_enum.create(op.get_bind(), checkfirst=True)
    
    # Criar enum para status de evento
    calendar_event_status_enum = postgresql.ENUM(
        'upcoming',
        'completed',
        'cancelled',
        name='calendareventstatus'
    )
    calendar_event_status_enum.create(op.get_bind(), checkfirst=True)
    
    # Criar tabela calendar_events
    op.create_table(
        'calendar_events',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('title', sa.String(255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('event_date', sa.Date(), nullable=False),
        sa.Column('event_type', calendar_event_type_enum, nullable=False),
        sa.Column('related_entity_type', sa.String(50), nullable=True),
        sa.Column('related_entity_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('is_reminder', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('reminder_days_before', sa.Integer(), nullable=True),
        sa.Column('reminder_sent', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('status', calendar_event_status_enum, nullable=False, server_default='upcoming'),
        sa.Column('color', sa.String(7), nullable=True, server_default='#3B82F6'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now()),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
    )
    
    # Criar índices
    op.create_index(op.f('ix_calendar_events_id'), 'calendar_events', ['id'], unique=False)
    op.create_index(op.f('ix_calendar_events_user_id'), 'calendar_events', ['user_id'], unique=False)
    op.create_index(op.f('ix_calendar_events_event_date'), 'calendar_events', ['event_date'], unique=False)
    op.create_index(op.f('ix_calendar_events_event_type'), 'calendar_events', ['event_type'], unique=False)
    op.create_index(op.f('ix_calendar_events_status'), 'calendar_events', ['status'], unique=False)


def downgrade() -> None:
    # Remover índices
    op.drop_index(op.f('ix_calendar_events_status'), table_name='calendar_events')
    op.drop_index(op.f('ix_calendar_events_event_type'), table_name='calendar_events')
    op.drop_index(op.f('ix_calendar_events_event_date'), table_name='calendar_events')
    op.drop_index(op.f('ix_calendar_events_user_id'), table_name='calendar_events')
    op.drop_index(op.f('ix_calendar_events_id'), table_name='calendar_events')
    
    # Remover tabela
    op.drop_table('calendar_events')
    
    # Remover enums
    calendar_event_status_enum = postgresql.ENUM(
        'upcoming',
        'completed',
        'cancelled',
        name='calendareventstatus'
    )
    calendar_event_status_enum.drop(op.get_bind(), checkfirst=True)
    
    calendar_event_type_enum = postgresql.ENUM(
        'transaction',
        'debt',
        'credit_card',
        'wishlist',
        'custom',
        name='calendareventtype'
    )
    calendar_event_type_enum.drop(op.get_bind(), checkfirst=True)

