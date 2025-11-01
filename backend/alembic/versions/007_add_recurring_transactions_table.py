"""add_recurring_transactions_table

Revision ID: 007_add_recurring_transactions
Revises: 006_add_investments
Create Date: 2024-01-05 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '007_add_recurring_transactions'
down_revision = '006_add_investments'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Criar enum para status de transação recorrente
    recurring_status_enum = postgresql.ENUM(
        'active', 'paused', 'cancelled',
        name='recurringstatus'
    )
    recurring_status_enum.create(op.get_bind(), checkfirst=True)

    # Criar enum para TransactionType se não existir
    transaction_type_enum = postgresql.ENUM(
        'income', 'expense',
        name='transactiontype'
    )
    transaction_type_enum.create(op.get_bind(), checkfirst=True)

    # Criar enum para TransactionClassification se não existir
    transaction_classification_enum = postgresql.ENUM(
        'fixed', 'variable',
        name='transactionclassification'
    )
    transaction_classification_enum.create(op.get_bind(), checkfirst=True)

    # Criar enum para RecurrenceFrequency se não existir
    recurrence_frequency_enum = postgresql.ENUM(
        'daily', 'weekly', 'monthly', 'yearly',
        name='recurrencefrequency'
    )
    recurrence_frequency_enum.create(op.get_bind(), checkfirst=True)

    # Criar tabela recurring_transactions
    op.create_table(
        'recurring_transactions',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('wallet_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('category_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('subcategory_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('type', transaction_type_enum, nullable=False),
        sa.Column('classification', transaction_classification_enum, nullable=False, server_default='fixed'),
        sa.Column('value', sa.Numeric(15, 2), nullable=False),
        sa.Column('description', sa.String(500), nullable=False),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('frequency', recurrence_frequency_enum, nullable=False),
        sa.Column('start_date', sa.Date(), nullable=False),
        sa.Column('end_date', sa.Date(), nullable=True),
        sa.Column('day_of_month', sa.Integer(), nullable=True),
        sa.Column('day_of_week', sa.Integer(), nullable=True),
        sa.Column('status', recurring_status_enum, nullable=False, server_default='active'),
        sa.Column('last_generated_date', sa.Date(), nullable=True),
        sa.Column('next_due_date', sa.Date(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now()),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['wallet_id'], ['wallets.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['category_id'], ['categories.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['subcategory_id'], ['categories.id'], ondelete='SET NULL'),
    )

    # Criar índices
    op.create_index(op.f('ix_recurring_transactions_id'), 'recurring_transactions', ['id'], unique=False)
    op.create_index(op.f('ix_recurring_transactions_user_id'), 'recurring_transactions', ['user_id'], unique=False)
    op.create_index(op.f('ix_recurring_transactions_wallet_id'), 'recurring_transactions', ['wallet_id'], unique=False)
    op.create_index(op.f('ix_recurring_transactions_category_id'), 'recurring_transactions', ['category_id'], unique=False)
    op.create_index(op.f('ix_recurring_transactions_subcategory_id'), 'recurring_transactions', ['subcategory_id'], unique=False)
    op.create_index(op.f('ix_recurring_transactions_type'), 'recurring_transactions', ['type'], unique=False)
    op.create_index(op.f('ix_recurring_transactions_frequency'), 'recurring_transactions', ['frequency'], unique=False)
    op.create_index(op.f('ix_recurring_transactions_start_date'), 'recurring_transactions', ['start_date'], unique=False)
    op.create_index(op.f('ix_recurring_transactions_status'), 'recurring_transactions', ['status'], unique=False)
    op.create_index(op.f('ix_recurring_transactions_next_due_date'), 'recurring_transactions', ['next_due_date'], unique=False)


def downgrade() -> None:
    # Remover índices
    op.drop_index(op.f('ix_recurring_transactions_next_due_date'), table_name='recurring_transactions')
    op.drop_index(op.f('ix_recurring_transactions_status'), table_name='recurring_transactions')
    op.drop_index(op.f('ix_recurring_transactions_start_date'), table_name='recurring_transactions')
    op.drop_index(op.f('ix_recurring_transactions_frequency'), table_name='recurring_transactions')
    op.drop_index(op.f('ix_recurring_transactions_type'), table_name='recurring_transactions')
    op.drop_index(op.f('ix_recurring_transactions_subcategory_id'), table_name='recurring_transactions')
    op.drop_index(op.f('ix_recurring_transactions_category_id'), table_name='recurring_transactions')
    op.drop_index(op.f('ix_recurring_transactions_wallet_id'), table_name='recurring_transactions')
    op.drop_index(op.f('ix_recurring_transactions_user_id'), table_name='recurring_transactions')
    op.drop_index(op.f('ix_recurring_transactions_id'), table_name='recurring_transactions')

    # Remover tabela
    op.drop_table('recurring_transactions')

    # Remover enum (apenas recurringstatus, os outros podem ser usados por outras tabelas)
    recurring_status_enum = postgresql.ENUM(
        'active', 'paused', 'cancelled',
        name='recurringstatus'
    )
    recurring_status_enum.drop(op.get_bind(), checkfirst=True)

