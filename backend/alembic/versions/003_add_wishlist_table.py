"""add_wishlist_table

Revision ID: 003_add_wishlist
Revises: 002_add_debts
Create Date: 2024-01-03 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '003_add_wishlist'
down_revision = '002_add_debts'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Criar enum para prioridade
    wishlist_priority_enum = postgresql.ENUM(
        'high', 'medium', 'low',
        name='wishlistpriority'
    )
    wishlist_priority_enum.create(op.get_bind(), checkfirst=True)

    # Criar enum para status
    wishlist_status_enum = postgresql.ENUM(
        'wishlist', 'saved', 'purchased', 'cancelled',
        name='wishliststatus'
    )
    wishlist_status_enum.create(op.get_bind(), checkfirst=True)

    # Criar enum para categoria
    wishlist_category_enum = postgresql.ENUM(
        'electronics', 'clothing', 'travel', 'food', 'entertainment',
        'home', 'health', 'education', 'sports', 'other',
        name='wishlistcategory'
    )
    wishlist_category_enum.create(op.get_bind(), checkfirst=True)

    # Criar tabela wishlist_items
    op.create_table(
        'wishlist_items',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('wallet_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('target_price', sa.Numeric(15, 2), nullable=False),
        sa.Column('current_saved_amount', sa.Numeric(15, 2), nullable=False, server_default='0.00'),
        sa.Column('priority', wishlist_priority_enum, nullable=False, server_default='medium'),
        sa.Column('category', wishlist_category_enum, nullable=False, server_default='other'),
        sa.Column('status', wishlist_status_enum, nullable=False, server_default='wishlist'),
        sa.Column('target_date', sa.Date(), nullable=True),
        sa.Column('purchase_date', sa.Date(), nullable=True),
        sa.Column('actual_price', sa.Numeric(15, 2), nullable=True),
        sa.Column('image_url', sa.String(500), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now()),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['wallet_id'], ['wallets.id'], ondelete='SET NULL'),
    )

    # Criar índices
    op.create_index(op.f('ix_wishlist_items_id'), 'wishlist_items', ['id'], unique=False)
    op.create_index(op.f('ix_wishlist_items_user_id'), 'wishlist_items', ['user_id'], unique=False)
    op.create_index(op.f('ix_wishlist_items_wallet_id'), 'wishlist_items', ['wallet_id'], unique=False)
    op.create_index(op.f('ix_wishlist_items_priority'), 'wishlist_items', ['priority'], unique=False)
    op.create_index(op.f('ix_wishlist_items_category'), 'wishlist_items', ['category'], unique=False)
    op.create_index(op.f('ix_wishlist_items_status'), 'wishlist_items', ['status'], unique=False)
    op.create_index(op.f('ix_wishlist_items_target_date'), 'wishlist_items', ['target_date'], unique=False)


def downgrade() -> None:
    # Remover índices
    op.drop_index(op.f('ix_wishlist_items_target_date'), table_name='wishlist_items')
    op.drop_index(op.f('ix_wishlist_items_status'), table_name='wishlist_items')
    op.drop_index(op.f('ix_wishlist_items_category'), table_name='wishlist_items')
    op.drop_index(op.f('ix_wishlist_items_priority'), table_name='wishlist_items')
    op.drop_index(op.f('ix_wishlist_items_wallet_id'), table_name='wishlist_items')
    op.drop_index(op.f('ix_wishlist_items_user_id'), table_name='wishlist_items')
    op.drop_index(op.f('ix_wishlist_items_id'), table_name='wishlist_items')

    # Remover tabela
    op.drop_table('wishlist_items')

    # Remover enums
    wishlist_category_enum = postgresql.ENUM(
        'electronics', 'clothing', 'travel', 'food', 'entertainment',
        'home', 'health', 'education', 'sports', 'other',
        name='wishlistcategory'
    )
    wishlist_category_enum.drop(op.get_bind(), checkfirst=True)

    wishlist_status_enum = postgresql.ENUM(
        'wishlist', 'saved', 'purchased', 'cancelled',
        name='wishliststatus'
    )
    wishlist_status_enum.drop(op.get_bind(), checkfirst=True)

    wishlist_priority_enum = postgresql.ENUM(
        'high', 'medium', 'low',
        name='wishlistpriority'
    )
    wishlist_priority_enum.drop(op.get_bind(), checkfirst=True)

