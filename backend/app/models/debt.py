"""
Modelo de dívida.
"""
from sqlalchemy import Column, String, Text, Date, DateTime, Numeric, Boolean, ForeignKey, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum

from app.database import Base


class DebtType(str, enum.Enum):
    """Tipo de dívida."""
    LOAN = "loan"
    CREDIT_CARD = "credit_card"
    PERSONAL = "personal"
    MORTGAGE = "mortgage"
    STUDENT_LOAN = "student_loan"
    CAR_LOAN = "car_loan"
    OTHER = "other"


class DebtStatus(str, enum.Enum):
    """Status da dívida."""
    ACTIVE = "active"
    PAID = "paid"
    DEFAULTED = "defaulted"
    SETTLED = "settled"
    IN_COLLECTION = "in_collection"


class PaymentFrequency(str, enum.Enum):
    """Frequência de pagamento."""
    WEEKLY = "weekly"
    BIWEEKLY = "biweekly"
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    YEARLY = "yearly"
    ONE_TIME = "one_time"


class Debt(Base):
    """
    Modelo de dívida.
    
    Representa uma dívida do usuário, como empréstimos, financiamentos, etc.
    """
    __tablename__ = "debts"
    
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    wallet_id = Column(
        UUID(as_uuid=True),
        ForeignKey("wallets.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    creditor_name = Column(String(255), nullable=False)
    debt_type = Column(
        SQLEnum(DebtType),
        nullable=False,
        index=True
    )
    total_amount = Column(Numeric(15, 2), nullable=False)
    current_balance = Column(Numeric(15, 2), nullable=False)
    interest_rate = Column(Numeric(5, 2), nullable=True)
    due_date = Column(Date, nullable=True, index=True)
    minimum_payment = Column(Numeric(15, 2), nullable=True)
    payment_frequency = Column(
        SQLEnum(PaymentFrequency),
        nullable=True
    )
    status = Column(
        SQLEnum(DebtStatus),
        nullable=False,
        default=DebtStatus.ACTIVE,
        index=True
    )
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )
    
    # Relacionamentos
    user = relationship("User", backref="debts")
    wallet = relationship("Wallet", backref="debts")

