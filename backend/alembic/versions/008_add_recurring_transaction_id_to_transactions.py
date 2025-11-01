"""add_recurring_transaction_id_to_transactions

Revision ID: 008_add_recurring_transaction_id
Revises: 007_add_recurring_transactions
Create Date: 2024-01-05 12:05:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '008_add_recurring_transaction_id'
down_revision = '007_add_recurring_transactions'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Adicionar coluna recurring_transaction_id à tabela transactions
    op.add_column(
        'transactions',
        sa.Column('recurring_transaction_id', postgresql.UUID(as_uuid=True), nullable=True)
    )
    
    # Adicionar foreign key constraint
    op.create_foreign_key(
        'fk_transactions_recurring_transaction_id',
        'transactions',
        'recurring_transactions',
        ['recurring_transaction_id'],
        ['id'],
        ondelete='SET NULL'
    )
    
    # Criar índice
    op.create_index(
        op.f('ix_transactions_recurring_transaction_id'),
        'transactions',
        ['recurring_transaction_id'],
        unique=False
    )


def downgrade() -> None:
    # Remover índice
    op.drop_index(op.f('ix_transactions_recurring_transaction_id'), table_name='transactions')
    
    # Remover foreign key constraint
    op.drop_constraint('fk_transactions_recurring_transaction_id', 'transactions', type_='foreignkey')
    
    # Remover coluna
    op.drop_column('transactions', 'recurring_transaction_id')

