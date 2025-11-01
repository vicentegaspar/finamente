"""add_debts_table

Revision ID: 002_add_debts
Revises: 001_add_credit_cards
Create Date: 2024-01-02 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '002_add_debts'
down_revision = '001_add_credit_cards'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Criar enum para tipo de dívida
    debt_type_enum = postgresql.ENUM(
        'loan', 'credit_card', 'personal', 'mortgage',
        'student_loan', 'car_loan', 'other',
        name='debttype'
    )
    debt_type_enum.create(op.get_bind(), checkfirst=True)

    # Criar enum para status da dívida
    debt_status_enum = postgresql.ENUM(
        'active', 'paid', 'defaulted', 'settled', 'in_collection',
        name='debtstatus'
    )
    debt_status_enum.create(op.get_bind(), checkfirst=True)

    # Criar enum para frequência de pagamento
    payment_frequency_enum = postgresql.ENUM(
        'weekly', 'biweekly', 'monthly', 'quarterly', 'yearly', 'one_time',
        name='paymentfrequency'
    )
    payment_frequency_enum.create(op.get_bind(), checkfirst=True)

    # Criar tabela debts
    op.create_table(
        'debts',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('wallet_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('creditor_name', sa.String(255), nullable=False),
        sa.Column('debt_type', debt_type_enum, nullable=False),
        sa.Column('total_amount', sa.Numeric(15, 2), nullable=False),
        sa.Column('current_balance', sa.Numeric(15, 2), nullable=False),
        sa.Column('interest_rate', sa.Numeric(5, 2), nullable=True),
        sa.Column('due_date', sa.Date(), nullable=True),
        sa.Column('minimum_payment', sa.Numeric(15, 2), nullable=True),
        sa.Column('payment_frequency', payment_frequency_enum, nullable=True),
        sa.Column('status', debt_status_enum, nullable=False, server_default='active'),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now()),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['wallet_id'], ['wallets.id'], ondelete='SET NULL'),
    )

    # Criar índices
    op.create_index(op.f('ix_debts_id'), 'debts', ['id'], unique=False)
    op.create_index(op.f('ix_debts_user_id'), 'debts', ['user_id'], unique=False)
    op.create_index(op.f('ix_debts_wallet_id'), 'debts', ['wallet_id'], unique=False)
    op.create_index(op.f('ix_debts_debt_type'), 'debts', ['debt_type'], unique=False)
    op.create_index(op.f('ix_debts_status'), 'debts', ['status'], unique=False)
    op.create_index(op.f('ix_debts_due_date'), 'debts', ['due_date'], unique=False)


def downgrade() -> None:
    # Remover índices
    op.drop_index(op.f('ix_debts_due_date'), table_name='debts')
    op.drop_index(op.f('ix_debts_status'), table_name='debts')
    op.drop_index(op.f('ix_debts_debt_type'), table_name='debts')
    op.drop_index(op.f('ix_debts_wallet_id'), table_name='debts')
    op.drop_index(op.f('ix_debts_user_id'), table_name='debts')
    op.drop_index(op.f('ix_debts_id'), table_name='debts')

    # Remover tabela
    op.drop_table('debts')

    # Remover enums
    payment_frequency_enum = postgresql.ENUM(
        'weekly', 'biweekly', 'monthly', 'quarterly', 'yearly', 'one_time',
        name='paymentfrequency'
    )
    payment_frequency_enum.drop(op.get_bind(), checkfirst=True)

    debt_status_enum = postgresql.ENUM(
        'active', 'paid', 'defaulted', 'settled', 'in_collection',
        name='debtstatus'
    )
    debt_status_enum.drop(op.get_bind(), checkfirst=True)

    debt_type_enum = postgresql.ENUM(
        'loan', 'credit_card', 'personal', 'mortgage',
        'student_loan', 'car_loan', 'other',
        name='debttype'
    )
    debt_type_enum.drop(op.get_bind(), checkfirst=True)

