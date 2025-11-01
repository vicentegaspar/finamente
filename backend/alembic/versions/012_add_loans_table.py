"""add_loans_table

Revision ID: 012_add_loans
Revises: 011_add_budgets
Create Date: 2024-01-08 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '012_add_loans'
down_revision = '011_add_budgets'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Criar enum para direção do empréstimo
    loan_direction_enum = postgresql.ENUM(
        'given', 'received',
        name='loandirection'
    )
    loan_direction_enum.create(op.get_bind(), checkfirst=True)

    # Criar enum para tipo de empréstimo
    loan_type_enum = postgresql.ENUM(
        'personal', 'business', 'family', 'friend', 'bank', 'other',
        name='loantype'
    )
    loan_type_enum.create(op.get_bind(), checkfirst=True)

    # Criar enum para status do empréstimo
    loan_status_enum = postgresql.ENUM(
        'active', 'paid', 'defaulted', 'settled', 'cancelled',
        name='loanstatus'
    )
    loan_status_enum.create(op.get_bind(), checkfirst=True)

    # Criar tabela loans
    op.create_table(
        'loans',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('wallet_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('direction', loan_direction_enum, nullable=False),
        sa.Column('loan_type', loan_type_enum, nullable=False),
        sa.Column('borrower_name', sa.String(255), nullable=True),
        sa.Column('lender_name', sa.String(255), nullable=True),
        sa.Column('total_amount', sa.Numeric(15, 2), nullable=False),
        sa.Column('current_balance', sa.Numeric(15, 2), nullable=False),
        sa.Column('interest_rate', sa.Numeric(5, 2), nullable=True),
        sa.Column('minimum_payment', sa.Numeric(15, 2), nullable=True),
        sa.Column('loan_date', sa.Date(), nullable=True),
        sa.Column('due_date', sa.Date(), nullable=True),
        sa.Column('payment_frequency', postgresql.ENUM(
            'weekly', 'biweekly', 'monthly', 'quarterly', 'yearly', 'one_time',
            name='paymentfrequency'
        ), nullable=True),
        sa.Column('status', loan_status_enum, nullable=False, server_default='active'),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now()),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['wallet_id'], ['wallets.id'], ondelete='SET NULL'),
    )

    # Criar índices
    op.create_index(op.f('ix_loans_id'), 'loans', ['id'], unique=False)
    op.create_index(op.f('ix_loans_user_id'), 'loans', ['user_id'], unique=False)
    op.create_index(op.f('ix_loans_wallet_id'), 'loans', ['wallet_id'], unique=False)
    op.create_index(op.f('ix_loans_direction'), 'loans', ['direction'], unique=False)
    op.create_index(op.f('ix_loans_loan_type'), 'loans', ['loan_type'], unique=False)
    op.create_index(op.f('ix_loans_status'), 'loans', ['status'], unique=False)
    op.create_index(op.f('ix_loans_loan_date'), 'loans', ['loan_date'], unique=False)
    op.create_index(op.f('ix_loans_due_date'), 'loans', ['due_date'], unique=False)


def downgrade() -> None:
    # Remover índices
    op.drop_index(op.f('ix_loans_due_date'), table_name='loans')
    op.drop_index(op.f('ix_loans_loan_date'), table_name='loans')
    op.drop_index(op.f('ix_loans_status'), table_name='loans')
    op.drop_index(op.f('ix_loans_loan_type'), table_name='loans')
    op.drop_index(op.f('ix_loans_direction'), table_name='loans')
    op.drop_index(op.f('ix_loans_wallet_id'), table_name='loans')
    op.drop_index(op.f('ix_loans_user_id'), table_name='loans')
    op.drop_index(op.f('ix_loans_id'), table_name='loans')

    # Remover tabela
    op.drop_table('loans')

    # Remover enums
    loan_status_enum = postgresql.ENUM(
        'active', 'paid', 'defaulted', 'settled', 'cancelled',
        name='loanstatus'
    )
    loan_status_enum.drop(op.get_bind(), checkfirst=True)

    loan_type_enum = postgresql.ENUM(
        'personal', 'business', 'family', 'friend', 'bank', 'other',
        name='loantype'
    )
    loan_type_enum.drop(op.get_bind(), checkfirst=True)

    loan_direction_enum = postgresql.ENUM(
        'given', 'received',
        name='loandirection'
    )
    loan_direction_enum.drop(op.get_bind(), checkfirst=True)

