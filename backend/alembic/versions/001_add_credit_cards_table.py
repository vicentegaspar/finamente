"""add_credit_cards_table

Revision ID: 001_add_credit_cards
Revises: 
Create Date: 2024-01-01 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '001_add_credit_cards'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Criar enum para marca do cartão
    credit_card_brand_enum = postgresql.ENUM(
        'visa', 'mastercard', 'amex', 'elo', 'hipercard', 
        'diners', 'discover', 'jcb', 'other',
        name='creditcardbrand'
    )
    credit_card_brand_enum.create(op.get_bind(), checkfirst=True)

    # Criar tabela credit_cards
    op.create_table(
        'credit_cards',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('wallet_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('brand', credit_card_brand_enum, nullable=False),
        sa.Column('last_four_digits', sa.String(4), nullable=False),
        sa.Column('expiration_month', sa.Integer(), nullable=False),
        sa.Column('expiration_year', sa.Integer(), nullable=False),
        sa.Column('credit_limit', sa.Numeric(15, 2), nullable=False, server_default='0.00'),
        sa.Column('current_balance', sa.Numeric(15, 2), nullable=False, server_default='0.00'),
        sa.Column('due_day', sa.Integer(), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now()),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['wallet_id'], ['wallets.id'], ondelete='SET NULL'),
    )

    # Criar índices
    op.create_index(op.f('ix_credit_cards_id'), 'credit_cards', ['id'], unique=False)
    op.create_index(op.f('ix_credit_cards_user_id'), 'credit_cards', ['user_id'], unique=False)
    op.create_index(op.f('ix_credit_cards_wallet_id'), 'credit_cards', ['wallet_id'], unique=False)
    op.create_index(op.f('ix_credit_cards_brand'), 'credit_cards', ['brand'], unique=False)


def downgrade() -> None:
    # Remover índices
    op.drop_index(op.f('ix_credit_cards_brand'), table_name='credit_cards')
    op.drop_index(op.f('ix_credit_cards_wallet_id'), table_name='credit_cards')
    op.drop_index(op.f('ix_credit_cards_user_id'), table_name='credit_cards')
    op.drop_index(op.f('ix_credit_cards_id'), table_name='credit_cards')

    # Remover tabela
    op.drop_table('credit_cards')

    # Remover enum
    credit_card_brand_enum = postgresql.ENUM(
        'visa', 'mastercard', 'amex', 'elo', 'hipercard',
        'diners', 'discover', 'jcb', 'other',
        name='creditcardbrand'
    )
    credit_card_brand_enum.drop(op.get_bind(), checkfirst=True)

