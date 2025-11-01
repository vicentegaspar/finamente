"""add_budgets_table

Revision ID: 011_add_budgets
Revises: 010_add_income_sources
Create Date: 2024-01-07 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '011_add_budgets'
down_revision = '010_add_income_sources'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Criar enum para período do orçamento
    budget_period_enum = postgresql.ENUM(
        'monthly', 'quarterly', 'yearly', 'custom',
        name='budgetperiod'
    )
    budget_period_enum.create(op.get_bind(), checkfirst=True)

    # Criar enum para status do orçamento
    budget_status_enum = postgresql.ENUM(
        'active', 'exceeded', 'completed', 'cancelled',
        name='budgetstatus'
    )
    budget_status_enum.create(op.get_bind(), checkfirst=True)

    # Criar tabela budgets
    op.create_table(
        'budgets',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('wallet_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('category_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('amount', sa.Numeric(15, 2), nullable=False),
        sa.Column('period', budget_period_enum, nullable=False, server_default='monthly'),
        sa.Column('start_date', sa.Date(), nullable=False),
        sa.Column('end_date', sa.Date(), nullable=False),
        sa.Column('status', budget_status_enum, nullable=False, server_default='active'),
        sa.Column('alert_threshold', sa.Numeric(5, 2), nullable=True, server_default='80.00'),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now()),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['wallet_id'], ['wallets.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['category_id'], ['categories.id'], ondelete='SET NULL'),
    )

    # Criar índices
    op.create_index(op.f('ix_budgets_id'), 'budgets', ['id'], unique=False)
    op.create_index(op.f('ix_budgets_user_id'), 'budgets', ['user_id'], unique=False)
    op.create_index(op.f('ix_budgets_wallet_id'), 'budgets', ['wallet_id'], unique=False)
    op.create_index(op.f('ix_budgets_category_id'), 'budgets', ['category_id'], unique=False)
    op.create_index(op.f('ix_budgets_period'), 'budgets', ['period'], unique=False)
    op.create_index(op.f('ix_budgets_status'), 'budgets', ['status'], unique=False)
    op.create_index(op.f('ix_budgets_start_date'), 'budgets', ['start_date'], unique=False)
    op.create_index(op.f('ix_budgets_end_date'), 'budgets', ['end_date'], unique=False)


def downgrade() -> None:
    # Remover índices
    op.drop_index(op.f('ix_budgets_end_date'), table_name='budgets')
    op.drop_index(op.f('ix_budgets_start_date'), table_name='budgets')
    op.drop_index(op.f('ix_budgets_status'), table_name='budgets')
    op.drop_index(op.f('ix_budgets_period'), table_name='budgets')
    op.drop_index(op.f('ix_budgets_category_id'), table_name='budgets')
    op.drop_index(op.f('ix_budgets_wallet_id'), table_name='budgets')
    op.drop_index(op.f('ix_budgets_user_id'), table_name='budgets')
    op.drop_index(op.f('ix_budgets_id'), table_name='budgets')

    # Remover tabela
    op.drop_table('budgets')

    # Remover enums
    budget_status_enum = postgresql.ENUM(
        'active', 'exceeded', 'completed', 'cancelled',
        name='budgetstatus'
    )
    budget_status_enum.drop(op.get_bind(), checkfirst=True)

    budget_period_enum = postgresql.ENUM(
        'monthly', 'quarterly', 'yearly', 'custom',
        name='budgetperiod'
    )
    budget_period_enum.drop(op.get_bind(), checkfirst=True)

