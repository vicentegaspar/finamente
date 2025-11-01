"""add_investments_table

Revision ID: 006_add_investments
Revises: 005_add_savings
Create Date: 2024-01-04 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '006_add_investments'
down_revision = '005_add_savings'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Criar enum para tipo de investimento
    investment_type_enum = postgresql.ENUM(
        'stocks', 'fixed_income', 'real_estate', 'cryptocurrency',
        name='investmenttype'
    )
    investment_type_enum.create(op.get_bind(), checkfirst=True)

    # Criar enum para status
    investment_status_enum = postgresql.ENUM(
        'active', 'sold', 'matured', 'cancelled',
        name='investmentstatus'
    )
    investment_status_enum.create(op.get_bind(), checkfirst=True)

    # Criar tabela investments
    op.create_table(
        'investments',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('wallet_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('symbol', sa.String(50), nullable=True),
        sa.Column('investment_type', investment_type_enum, nullable=False),
        sa.Column('purchase_date', sa.Date(), nullable=False),
        sa.Column('purchase_price', sa.Numeric(15, 6), nullable=False),
        sa.Column('quantity', sa.Numeric(15, 6), nullable=False),
        sa.Column('current_price', sa.Numeric(15, 6), nullable=True),
        sa.Column('currency', sa.String(10), nullable=False, server_default='BRL'),
        sa.Column('broker_platform', sa.String(255), nullable=True),
        sa.Column('status', investment_status_enum, nullable=False, server_default='active'),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('dividend_yield', sa.Numeric(5, 2), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now()),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['wallet_id'], ['wallets.id'], ondelete='SET NULL'),
    )

    # Criar índices
    op.create_index(op.f('ix_investments_id'), 'investments', ['id'], unique=False)
    op.create_index(op.f('ix_investments_user_id'), 'investments', ['user_id'], unique=False)
    op.create_index(op.f('ix_investments_wallet_id'), 'investments', ['wallet_id'], unique=False)
    op.create_index(op.f('ix_investments_investment_type'), 'investments', ['investment_type'], unique=False)
    op.create_index(op.f('ix_investments_status'), 'investments', ['status'], unique=False)
    op.create_index(op.f('ix_investments_purchase_date'), 'investments', ['purchase_date'], unique=False)


def downgrade() -> None:
    # Remover índices
    op.drop_index(op.f('ix_investments_purchase_date'), table_name='investments')
    op.drop_index(op.f('ix_investments_status'), table_name='investments')
    op.drop_index(op.f('ix_investments_investment_type'), table_name='investments')
    op.drop_index(op.f('ix_investments_wallet_id'), table_name='investments')
    op.drop_index(op.f('ix_investments_user_id'), table_name='investments')
    op.drop_index(op.f('ix_investments_id'), table_name='investments')

    # Remover tabela
    op.drop_table('investments')

    # Remover enums
    investment_status_enum = postgresql.ENUM(
        'active', 'sold', 'matured', 'cancelled',
        name='investmentstatus'
    )
    investment_status_enum.drop(op.get_bind(), checkfirst=True)

    investment_type_enum = postgresql.ENUM(
        'stocks', 'fixed_income', 'real_estate', 'cryptocurrency',
        name='investmenttype'
    )
    investment_type_enum.drop(op.get_bind(), checkfirst=True)

