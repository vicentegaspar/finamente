"""add_subscriptions_table

Revision ID: 013_add_subscriptions
Revises: 012_add_loans
Create Date: 2024-01-08 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '013_add_subscriptions'
down_revision = '012_add_loans'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Criar enum para tipo de assinatura
    subscription_type_enum = postgresql.ENUM(
        'streaming', 'software', 'gym', 'music', 'news', 'cloud', 'other',
        name='subscriptiontype'
    )
    subscription_type_enum.create(op.get_bind(), checkfirst=True)

    # Criar enum para status da assinatura
    subscription_status_enum = postgresql.ENUM(
        'active', 'paused', 'cancelled', 'expired',
        name='subscriptionstatus'
    )
    subscription_status_enum.create(op.get_bind(), checkfirst=True)

    # Criar enum para frequência de cobrança
    billing_frequency_enum = postgresql.ENUM(
        'daily', 'weekly', 'monthly', 'quarterly', 'annual',
        name='billingfrequency'
    )
    billing_frequency_enum.create(op.get_bind(), checkfirst=True)

    # Criar tabela subscriptions
    op.create_table(
        'subscriptions',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('wallet_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('category_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('service_name', sa.String(255), nullable=True),
        sa.Column('provider_name', sa.String(255), nullable=True),
        sa.Column('subscription_type', subscription_type_enum, nullable=False, server_default='other'),
        sa.Column('amount', sa.Numeric(15, 2), nullable=False),
        sa.Column('billing_frequency', billing_frequency_enum, nullable=False),
        sa.Column('start_date', sa.Date(), nullable=False),
        sa.Column('end_date', sa.Date(), nullable=True),
        sa.Column('next_billing_date', sa.Date(), nullable=True),
        sa.Column('cancellation_date', sa.Date(), nullable=True),
        sa.Column('status', subscription_status_enum, nullable=False, server_default='active'),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now()),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['wallet_id'], ['wallets.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['category_id'], ['categories.id'], ondelete='SET NULL'),
    )

    # Criar índices
    op.create_index(op.f('ix_subscriptions_id'), 'subscriptions', ['id'], unique=False)
    op.create_index(op.f('ix_subscriptions_user_id'), 'subscriptions', ['user_id'], unique=False)
    op.create_index(op.f('ix_subscriptions_wallet_id'), 'subscriptions', ['wallet_id'], unique=False)
    op.create_index(op.f('ix_subscriptions_category_id'), 'subscriptions', ['category_id'], unique=False)
    op.create_index(op.f('ix_subscriptions_subscription_type'), 'subscriptions', ['subscription_type'], unique=False)
    op.create_index(op.f('ix_subscriptions_billing_frequency'), 'subscriptions', ['billing_frequency'], unique=False)
    op.create_index(op.f('ix_subscriptions_status'), 'subscriptions', ['status'], unique=False)
    op.create_index(op.f('ix_subscriptions_start_date'), 'subscriptions', ['start_date'], unique=False)
    op.create_index(op.f('ix_subscriptions_end_date'), 'subscriptions', ['end_date'], unique=False)
    op.create_index(op.f('ix_subscriptions_next_billing_date'), 'subscriptions', ['next_billing_date'], unique=False)


def downgrade() -> None:
    # Remover índices
    op.drop_index(op.f('ix_subscriptions_next_billing_date'), table_name='subscriptions')
    op.drop_index(op.f('ix_subscriptions_end_date'), table_name='subscriptions')
    op.drop_index(op.f('ix_subscriptions_start_date'), table_name='subscriptions')
    op.drop_index(op.f('ix_subscriptions_status'), table_name='subscriptions')
    op.drop_index(op.f('ix_subscriptions_billing_frequency'), table_name='subscriptions')
    op.drop_index(op.f('ix_subscriptions_subscription_type'), table_name='subscriptions')
    op.drop_index(op.f('ix_subscriptions_category_id'), table_name='subscriptions')
    op.drop_index(op.f('ix_subscriptions_wallet_id'), table_name='subscriptions')
    op.drop_index(op.f('ix_subscriptions_user_id'), table_name='subscriptions')
    op.drop_index(op.f('ix_subscriptions_id'), table_name='subscriptions')

    # Remover tabela
    op.drop_table('subscriptions')

    # Remover enums
    billing_frequency_enum = postgresql.ENUM(
        'daily', 'weekly', 'monthly', 'quarterly', 'annual',
        name='billingfrequency'
    )
    billing_frequency_enum.drop(op.get_bind(), checkfirst=True)

    subscription_status_enum = postgresql.ENUM(
        'active', 'paused', 'cancelled', 'expired',
        name='subscriptionstatus'
    )
    subscription_status_enum.drop(op.get_bind(), checkfirst=True)

    subscription_type_enum = postgresql.ENUM(
        'streaming', 'software', 'gym', 'music', 'news', 'cloud', 'other',
        name='subscriptiontype'
    )
    subscription_type_enum.drop(op.get_bind(), checkfirst=True)

