"""add_income_sources_table

Revision ID: 010_add_income_sources
Revises: 009_add_bills
Create Date: 2024-01-07 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '010_add_income_sources'
down_revision = '009_add_bills'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Criar enum para tipo de fonte de renda
    income_source_type_enum = postgresql.ENUM(
        'salary', 'freelance', 'business', 'investment',
        'rental', 'pension', 'other',
        name='incomesourcetype'
    )
    income_source_type_enum.create(op.get_bind(), checkfirst=True)

    # Criar enum para status da fonte de renda
    income_status_enum = postgresql.ENUM(
        'active', 'inactive', 'on_hold',
        name='incomestatus'
    )
    income_status_enum.create(op.get_bind(), checkfirst=True)

    # Criar enum para frequência de pagamento
    payment_frequency_enum = postgresql.ENUM(
        'daily', 'weekly', 'biweekly', 'monthly',
        'quarterly', 'yearly', 'irregular',
        name='incomepaymentfrequency'
    )
    payment_frequency_enum.create(op.get_bind(), checkfirst=True)

    # Criar tabela income_sources
    op.create_table(
        'income_sources',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('wallet_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('income_type', income_source_type_enum, nullable=False, server_default='other'),
        sa.Column('expected_monthly_amount', sa.Numeric(15, 2), nullable=False),
        sa.Column('payment_frequency', payment_frequency_enum, nullable=False, server_default='monthly'),
        sa.Column('status', income_status_enum, nullable=False, server_default='active'),
        sa.Column('start_date', sa.Date(), nullable=False),
        sa.Column('end_date', sa.Date(), nullable=True),
        sa.Column('last_payment_date', sa.Date(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('is_taxable', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now()),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['wallet_id'], ['wallets.id'], ondelete='SET NULL'),
    )

    # Criar índices
    op.create_index(op.f('ix_income_sources_id'), 'income_sources', ['id'], unique=False)
    op.create_index(op.f('ix_income_sources_user_id'), 'income_sources', ['user_id'], unique=False)
    op.create_index(op.f('ix_income_sources_wallet_id'), 'income_sources', ['wallet_id'], unique=False)
    op.create_index(op.f('ix_income_sources_income_type'), 'income_sources', ['income_type'], unique=False)
    op.create_index(op.f('ix_income_sources_payment_frequency'), 'income_sources', ['payment_frequency'], unique=False)
    op.create_index(op.f('ix_income_sources_status'), 'income_sources', ['status'], unique=False)
    op.create_index(op.f('ix_income_sources_start_date'), 'income_sources', ['start_date'], unique=False)
    op.create_index(op.f('ix_income_sources_end_date'), 'income_sources', ['end_date'], unique=False)
    op.create_index(op.f('ix_income_sources_is_active'), 'income_sources', ['is_active'], unique=False)


def downgrade() -> None:
    # Remover índices
    op.drop_index(op.f('ix_income_sources_is_active'), table_name='income_sources')
    op.drop_index(op.f('ix_income_sources_end_date'), table_name='income_sources')
    op.drop_index(op.f('ix_income_sources_start_date'), table_name='income_sources')
    op.drop_index(op.f('ix_income_sources_status'), table_name='income_sources')
    op.drop_index(op.f('ix_income_sources_payment_frequency'), table_name='income_sources')
    op.drop_index(op.f('ix_income_sources_income_type'), table_name='income_sources')
    op.drop_index(op.f('ix_income_sources_wallet_id'), table_name='income_sources')
    op.drop_index(op.f('ix_income_sources_user_id'), table_name='income_sources')
    op.drop_index(op.f('ix_income_sources_id'), table_name='income_sources')

    # Remover tabela
    op.drop_table('income_sources')

    # Remover enums
    payment_frequency_enum = postgresql.ENUM(
        'daily', 'weekly', 'biweekly', 'monthly',
        'quarterly', 'yearly', 'irregular',
        name='incomepaymentfrequency'
    )
    payment_frequency_enum.drop(op.get_bind(), checkfirst=True)

    income_status_enum = postgresql.ENUM(
        'active', 'inactive', 'on_hold',
        name='incomestatus'
    )
    income_status_enum.drop(op.get_bind(), checkfirst=True)

    income_source_type_enum = postgresql.ENUM(
        'salary', 'freelance', 'business', 'investment',
        'rental', 'pension', 'other',
        name='incomesourcetype'
    )
    income_source_type_enum.drop(op.get_bind(), checkfirst=True)

