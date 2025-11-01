"""add_reminders_table

Revision ID: 014_add_reminders
Revises: 013_add_subscriptions
Create Date: 2024-01-08 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '014_add_reminders'
down_revision = '013_add_subscriptions'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Criar enum para tipo de lembrete
    reminder_type_enum = postgresql.ENUM(
        'bill', 'payment', 'goal', 'subscription', 'debt', 'custom',
        name='remindertype'
    )
    reminder_type_enum.create(op.get_bind(), checkfirst=True)

    # Criar enum para status do lembrete
    reminder_status_enum = postgresql.ENUM(
        'pending', 'completed', 'dismissed', 'overdue',
        name='reminderstatus'
    )
    reminder_status_enum.create(op.get_bind(), checkfirst=True)

    # Criar enum para prioridade do lembrete
    reminder_priority_enum = postgresql.ENUM(
        'high', 'medium', 'low',
        name='reminderpriority'
    )
    reminder_priority_enum.create(op.get_bind(), checkfirst=True)

    # Criar enum para frequência de recorrência
    recurrence_frequency_enum = postgresql.ENUM(
        'daily', 'weekly', 'monthly', 'yearly',
        name='recurrencefrequency'
    )
    recurrence_frequency_enum.create(op.get_bind(), checkfirst=True)

    # Criar tabela reminders
    op.create_table(
        'reminders',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('title', sa.String(255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('reminder_type', reminder_type_enum, nullable=False, server_default='custom'),
        sa.Column('reminder_date', sa.Date(), nullable=False),
        sa.Column('reminder_time', sa.Time(), nullable=True),
        sa.Column('is_recurring', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('recurrence_frequency', recurrence_frequency_enum, nullable=True),
        sa.Column('recurrence_interval', sa.Integer(), nullable=False, server_default='1'),
        sa.Column('next_reminder_date', sa.Date(), nullable=True),
        sa.Column('status', reminder_status_enum, nullable=False, server_default='pending'),
        sa.Column('priority', reminder_priority_enum, nullable=False, server_default='medium'),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('bill_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('subscription_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('debt_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('savings_goal_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now()),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['bill_id'], ['bills.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['subscription_id'], ['subscriptions.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['debt_id'], ['debts.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['savings_goal_id'], ['savings_goals.id'], ondelete='SET NULL'),
    )

    # Criar índices
    op.create_index(op.f('ix_reminders_id'), 'reminders', ['id'], unique=False)
    op.create_index(op.f('ix_reminders_user_id'), 'reminders', ['user_id'], unique=False)
    op.create_index(op.f('ix_reminders_reminder_type'), 'reminders', ['reminder_type'], unique=False)
    op.create_index(op.f('ix_reminders_reminder_date'), 'reminders', ['reminder_date'], unique=False)
    op.create_index(op.f('ix_reminders_status'), 'reminders', ['status'], unique=False)
    op.create_index(op.f('ix_reminders_priority'), 'reminders', ['priority'], unique=False)
    op.create_index(op.f('ix_reminders_is_active'), 'reminders', ['is_active'], unique=False)
    op.create_index(op.f('ix_reminders_next_reminder_date'), 'reminders', ['next_reminder_date'], unique=False)
    op.create_index(op.f('ix_reminders_bill_id'), 'reminders', ['bill_id'], unique=False)
    op.create_index(op.f('ix_reminders_subscription_id'), 'reminders', ['subscription_id'], unique=False)
    op.create_index(op.f('ix_reminders_debt_id'), 'reminders', ['debt_id'], unique=False)
    op.create_index(op.f('ix_reminders_savings_goal_id'), 'reminders', ['savings_goal_id'], unique=False)


def downgrade() -> None:
    # Remover índices
    op.drop_index(op.f('ix_reminders_savings_goal_id'), table_name='reminders')
    op.drop_index(op.f('ix_reminders_debt_id'), table_name='reminders')
    op.drop_index(op.f('ix_reminders_subscription_id'), table_name='reminders')
    op.drop_index(op.f('ix_reminders_bill_id'), table_name='reminders')
    op.drop_index(op.f('ix_reminders_next_reminder_date'), table_name='reminders')
    op.drop_index(op.f('ix_reminders_is_active'), table_name='reminders')
    op.drop_index(op.f('ix_reminders_priority'), table_name='reminders')
    op.drop_index(op.f('ix_reminders_status'), table_name='reminders')
    op.drop_index(op.f('ix_reminders_reminder_date'), table_name='reminders')
    op.drop_index(op.f('ix_reminders_reminder_type'), table_name='reminders')
    op.drop_index(op.f('ix_reminders_user_id'), table_name='reminders')
    op.drop_index(op.f('ix_reminders_id'), table_name='reminders')

    # Remover tabela
    op.drop_table('reminders')

    # Remover enums
    recurrence_frequency_enum = postgresql.ENUM(
        'daily', 'weekly', 'monthly', 'yearly',
        name='recurrencefrequency'
    )
    recurrence_frequency_enum.drop(op.get_bind(), checkfirst=True)

    reminder_priority_enum = postgresql.ENUM(
        'high', 'medium', 'low',
        name='reminderpriority'
    )
    reminder_priority_enum.drop(op.get_bind(), checkfirst=True)

    reminder_status_enum = postgresql.ENUM(
        'pending', 'completed', 'dismissed', 'overdue',
        name='reminderstatus'
    )
    reminder_status_enum.drop(op.get_bind(), checkfirst=True)

    reminder_type_enum = postgresql.ENUM(
        'bill', 'payment', 'goal', 'subscription', 'debt', 'custom',
        name='remindertype'
    )
    reminder_type_enum.drop(op.get_bind(), checkfirst=True)

