"""
Modelo de transação financeira.
"""
from sqlalchemy import Column, String, Text, Date, DateTime, Numeric, Boolean, ForeignKey, Enum as SQLEnum, ARRAY, JSON
from sqlalchemy.dialects.postgresql import UUID, ARRAY as PG_ARRAY
from sqlalchemy.dialects.sqlite import JSON as SQLiteJSON
from sqlalchemy.types import TypeDecorator
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum
from typing import List, Optional

from app.database import Base


class StringArray(TypeDecorator):
    """
    Type decorator que usa JSON para SQLite e ARRAY para PostgreSQL.
    Compatível com ambos os bancos de dados.
    """
    impl = String
    cache_ok = True

    def load_dialect_impl(self, dialect):
        if dialect.name == 'postgresql':
            return dialect.type_descriptor(PG_ARRAY(String))
        elif dialect.name == 'sqlite':
            return dialect.type_descriptor(JSON)
        else:
            return dialect.type_descriptor(String)

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        if dialect.name == 'sqlite':
            return value if isinstance(value, list) else []
        return value

    def process_result_value(self, value, dialect):
        if value is None:
            return []
        if dialect.name == 'sqlite':
            return value if isinstance(value, list) else []
        return value if isinstance(value, list) else []


class TransactionType(str, enum.Enum):
    """Tipo de transação."""
    INCOME = "income"
    EXPENSE = "expense"


class TransactionClassification(str, enum.Enum):
    """Classificação da transação."""
    FIXED = "fixed"
    VARIABLE = "variable"


class TransactionStatus(str, enum.Enum):
    """Status da transação."""
    PENDING = "pending"
    PAID = "paid"
    OVERDUE = "overdue"
    CANCELLED = "cancelled"


class RecurrenceFrequency(str, enum.Enum):
    """Frequência de recorrência."""
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    YEARLY = "yearly"


class Transaction(Base):
    """
    Modelo de transação financeira.
    
    Representa uma receita ou despesa vinculada a uma carteira.
    """
    __tablename__ = "transactions"
    
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )
    wallet_id = Column(
        UUID(as_uuid=True),
        ForeignKey("wallets.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    type = Column(
        SQLEnum(TransactionType),
        nullable=False,
        index=True
    )
    classification = Column(
        SQLEnum(TransactionClassification),
        nullable=False,
        default=TransactionClassification.VARIABLE
    )
    category_id = Column(
        UUID(as_uuid=True),
        ForeignKey("categories.id", ondelete="SET NULL"),
        nullable=False,
        index=True
    )
    subcategory_id = Column(
        UUID(as_uuid=True),
        ForeignKey("categories.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )
    value = Column(Numeric(15, 2), nullable=False)
    due_date = Column(Date, nullable=False, index=True)
    paid_date = Column(Date, nullable=True)
    description = Column(String(500), nullable=False)
    notes = Column(Text, nullable=True)
    is_recurring = Column(Boolean, nullable=False, default=False)
    recurrence_frequency = Column(
        SQLEnum(RecurrenceFrequency),
        nullable=True
    )
    status = Column(
        SQLEnum(TransactionStatus),
        nullable=False,
        default=TransactionStatus.PENDING,
        index=True
    )
    tags = Column(StringArray, nullable=True, default=[])
    recurring_transaction_id = Column(
        UUID(as_uuid=True),
        ForeignKey("recurring_transactions.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )
    
    # Relacionamentos
    wallet = relationship("Wallet", backref="transactions")
    category = relationship("Category", foreign_keys=[category_id], backref="transactions")
    subcategory = relationship("Category", foreign_keys=[subcategory_id])
    recurring_transaction = relationship("RecurringTransaction", backref="generated_transactions")

