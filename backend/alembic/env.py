"""
Configuração do Alembic para migrations do banco de dados.
"""
from logging.config import fileConfig
from sqlalchemy import engine_from_config
from sqlalchemy import pool
from alembic import context
import os
import sys

# Adicionar o diretório raiz ao path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

# Importar configurações e base
from app.config import settings
from app.database import Base

# Importar todos os modelos para que o Alembic possa detectá-los
from app.models.user import User, UserSettings  # noqa
from app.models.wallet import Wallet  # noqa
from app.models.category import Category  # noqa
from app.models.transaction import Transaction  # noqa
from app.models.credit_card import CreditCard  # noqa
from app.models.debt import Debt  # noqa
from app.models.wishlist import WishlistItem  # noqa
from app.models.calendar import CalendarEvent  # noqa
from app.models.savings import SavingsGoal  # noqa
from app.models.investment import Investment  # noqa
from app.models.recurring_transaction import RecurringTransaction  # noqa
from app.models.bill import Bill  # noqa
from app.models.income_source import IncomeSource  # noqa
from app.models.budget import Budget  # noqa
from app.models.loan import Loan  # noqa
from app.models.subscription import Subscription  # noqa
from app.models.reminder import Reminder  # noqa

# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config

# Interpretar o arquivo de configuração do log
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Sobrescrever a URL do banco com a do settings
config.set_main_option("sqlalchemy.url", settings.DATABASE_URL)

# Adicionar MetaData do modelo para autogenerate support
target_metadata = Base.metadata

# other values from the config, defined by the needs of env.py,
# can be acquired:
# my_important_option = config.get_main_option("my_important_option")
# ... etc.


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.

    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.

    """
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
