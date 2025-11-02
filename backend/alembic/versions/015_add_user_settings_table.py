"""add_user_settings_table

Revision ID: 015_add_user_settings
Revises: 014_add_reminders
Create Date: 2024-01-09 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '015_add_user_settings'
down_revision = '014_add_reminders'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Criar tabela user_settings
    op.create_table(
        'user_settings',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('currency', sa.String(3), nullable=False, server_default='BRL'),
        sa.Column('date_format', sa.String(20), nullable=False, server_default='DD/MM/YYYY'),
        sa.Column('language', sa.String(10), nullable=False, server_default='pt-BR'),
        sa.Column('theme', sa.String(10), nullable=False, server_default='dark'),
        sa.Column('notifications_enabled', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now()),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.UniqueConstraint('user_id', name='uq_user_settings_user_id'),
    )
    
    # Criar índices
    op.create_index(op.f('ix_user_settings_id'), 'user_settings', ['id'], unique=False)
    op.create_index(op.f('ix_user_settings_user_id'), 'user_settings', ['user_id'], unique=False)
    
    # Criar configurações padrão para usuários existentes
    op.execute("""
        INSERT INTO user_settings (user_id, currency, date_format, language, theme, notifications_enabled)
        SELECT id, 'BRL', 'DD/MM/YYYY', 'pt-BR', 'dark', true
        FROM users
        WHERE id NOT IN (SELECT user_id FROM user_settings)
    """)


def downgrade() -> None:
    # Remover índices
    op.drop_index(op.f('ix_user_settings_user_id'), table_name='user_settings')
    op.drop_index(op.f('ix_user_settings_id'), table_name='user_settings')
    
    # Remover tabela
    op.drop_table('user_settings')

