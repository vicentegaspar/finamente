"""add_bills_table

Revision ID: 009_add_bills
Revises: 008_add_recurring_transaction_id_to_transactions
Create Date: 2024-01-06 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '009_add_bills'
down_revision = '008_add_recurring_transaction_id_to_transactions'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Criar enum para tipo de conta
    bill_type_enum = postgresql.ENUM(
        'utility', 'rent', 'subscription', 'insurance',
        'tax', 'medical', 'education', 'other',
        name='billtype'
    )
    bill_type_enum.create(op.get_bind(), checkfirst=True)

    # Criar enum para status da conta
    bill_status_enum = postgresql.ENUM(
        'pending', 'paid', 'overdue', 'cancelled',
        name='billstatus'
    )
    bill_status_enum.create(op.get_bind(), checkfirst=True)

    # Criar enum para RecurrenceFrequency se não existir (reusar de recurring_transactions)
    recurrence_frequency_enum = postgresql.ENUM(
        'daily', 'weekly', 'monthly', 'yearly',
        name='recurrencefrequency'
    )
    recurrence_frequency_enum.create(op.get_bind(), checkfirst=True)

    # Criar tabela bills
    op.create_table(
        'bills',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('wallet_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('category_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('bill_type', bill_type_enum, nullable=False, server_default='other'),
        sa.Column('amount', sa.Numeric(15, 2), nullable=False),
        sa.Column('paid_amount', sa.Numeric(15, 2), nullable=False, server_default='0.00'),
        sa.Column('due_date', sa.Date(), nullable=False),
        sa.Column('reminder_date', sa.Date(), nullable=True),
        sa.Column('paid_date', sa.Date(), nullable=True),
        sa.Column('is_recurring', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('recurrence_frequency', recurrence_frequency_enum, nullable=True),
        sa.Column('next_due_date', sa.Date(), nullable=True),
        sa.Column('status', bill_status_enum, nullable=False, server_default='pending'),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now()),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['wallet_id'], ['wallets.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['category_id'], ['categories.id'], ondelete='SET NULL'),
    )

    # Criar índices
    op.create_index(op.f('ix_bills_id'), 'bills', ['id'], unique=False)
    op.create_index(op.f('ix_bills_user_id'), 'bills', ['user_id'], unique=False)
    op.create_index(op.f('ix_bills_wallet_id'), 'bills', ['wallet_id'], unique=False)
    op.create_index(op.f('ix_bills_category_id'), 'bills', ['category_id'], unique=False)
    op.create_index(op.f('ix_bills_bill_type'), 'bills', ['bill_type'], unique=False)
    op.create_index(op.f('ix_bills_status'), 'bills', ['status'], unique=False)
    op.create_index(op.f('ix_bills_due_date'), 'bills', ['due_date'], unique=False)
    op.create_index(op.f('ix_bills_next_due_date'), 'bills', ['next_due_date'], unique=False)


def downgrade() -> None:
    # Remover índices
    op.drop_index(op.f('ix_bills_next_due_date'), table_name='bills')
    op.drop_index(op.f('ix_bills_due_date'), table_name='bills')
    op.drop_index(op.f('ix_bills_status'), table_name='bills')
    op.drop_index(op.f('ix_bills_bill_type'), table_name='bills')
    op.drop_index(op.f('ix_bills_category_id'), table_name='bills')
    op.drop_index(op.f('ix_bills_wallet_id'), table_name='bills')
    op.drop_index(op.f('ix_bills_user_id'), table_name='bills')
    op.drop_index(op.f('ix_bills_id'), table_name='bills')

    # Remover tabela
    op.drop_table('bills')

    # Remover enums
    bill_status_enum = postgresql.ENUM(
        'pending', 'paid', 'overdue', 'cancelled',
        name='billstatus'
    )
    bill_status_enum.drop(op.get_bind(), checkfirst=True)

    bill_type_enum = postgresql.ENUM(
        'utility', 'rent', 'subscription', 'insurance',
        'tax', 'medical', 'education', 'other',
        name='billtype'
    )
    bill_type_enum.drop(op.get_bind(), checkfirst=True)

