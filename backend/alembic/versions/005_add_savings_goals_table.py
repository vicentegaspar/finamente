"""add_savings_goals_table

Revision ID: 005_add_savings
Revises: 004_add_calendar_events
Create Date: 2024-01-04 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '005_add_savings'
down_revision = '004_add_calendar_events'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Criar enum para prioridade
    savings_priority_enum = postgresql.ENUM(
        'high', 'medium', 'low',
        name='savingspriority'
    )
    savings_priority_enum.create(op.get_bind(), checkfirst=True)

    # Criar enum para status
    savings_status_enum = postgresql.ENUM(
        'active', 'completed', 'cancelled', 'paused',
        name='savingsstatus'
    )
    savings_status_enum.create(op.get_bind(), checkfirst=True)

    # Criar tabela savings_goals
    op.create_table(
        'savings_goals',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('wallet_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('target_amount', sa.Numeric(15, 2), nullable=False),
        sa.Column('current_amount', sa.Numeric(15, 2), nullable=False, server_default='0.00'),
        sa.Column('target_date', sa.Date(), nullable=True),
        sa.Column('status', savings_status_enum, nullable=False, server_default='active'),
        sa.Column('priority', savings_priority_enum, nullable=False, server_default='medium'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now()),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['wallet_id'], ['wallets.id'], ondelete='SET NULL'),
    )

    # Criar índices
    op.create_index(op.f('ix_savings_goals_id'), 'savings_goals', ['id'], unique=False)
    op.create_index(op.f('ix_savings_goals_user_id'), 'savings_goals', ['user_id'], unique=False)
    op.create_index(op.f('ix_savings_goals_wallet_id'), 'savings_goals', ['wallet_id'], unique=False)
    op.create_index(op.f('ix_savings_goals_status'), 'savings_goals', ['status'], unique=False)
    op.create_index(op.f('ix_savings_goals_priority'), 'savings_goals', ['priority'], unique=False)
    op.create_index(op.f('ix_savings_goals_target_date'), 'savings_goals', ['target_date'], unique=False)


def downgrade() -> None:
    # Remover índices
    op.drop_index(op.f('ix_savings_goals_target_date'), table_name='savings_goals')
    op.drop_index(op.f('ix_savings_goals_priority'), table_name='savings_goals')
    op.drop_index(op.f('ix_savings_goals_status'), table_name='savings_goals')
    op.drop_index(op.f('ix_savings_goals_wallet_id'), table_name='savings_goals')
    op.drop_index(op.f('ix_savings_goals_user_id'), table_name='savings_goals')
    op.drop_index(op.f('ix_savings_goals_id'), table_name='savings_goals')

    # Remover tabela
    op.drop_table('savings_goals')

    # Remover enums
    savings_status_enum = postgresql.ENUM(
        'active', 'completed', 'cancelled', 'paused',
        name='savingsstatus'
    )
    savings_status_enum.drop(op.get_bind(), checkfirst=True)

    savings_priority_enum = postgresql.ENUM(
        'high', 'medium', 'low',
        name='savingspriority'
    )
    savings_priority_enum.drop(op.get_bind(), checkfirst=True)

