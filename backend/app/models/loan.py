"""
Modelo de empréstimo.
"""
from sqlalchemy import Column, String, Text, Date, DateTime, Numeric, Boolean, ForeignKey, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum

from app.database import Base
from app.models.debt import PaymentFrequency  # Reuse PaymentFrequency from debt model


class LoanDirection(str, enum.Enum):
    """Direção do empréstimo."""
    GIVEN = "given"
    RECEIVED = "received"


class LoanType(str, enum.Enum):
    """Tipo de empréstimo."""
    PERSONAL = "personal"
    BUSINESS = "business"
    FAMILY = "family"
    FRIEND = "friend"
    BANK = "bank"
    OTHER = "other"


class LoanStatus(str, enum.Enum):
    """Status do empréstimo."""
    ACTIVE = "active"
    PAID = "paid"
    DEFAULTED = "defaulted"
    SETTLED = "settled"
    CANCELLED = "cancelled"


class Loan(Base):
    """
    Modelo de empréstimo.
    
    Representa um empréstimo dado (dinheiro emprestado a outros) 
    ou recebido (dinheiro emprestado de outros).
    """
    __tablename__ = "loans"
    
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
    direction = Column(
        SQLEnum(LoanDirection),
        nullable=False,
        index=True
    )
    loan_type = Column(
        SQLEnum(LoanType),
        nullable=False,
        index=True
    )
    borrower_name = Column(String(255), nullable=True)  # For GIVEN loans
    lender_name = Column(String(255), nullable=True)  # For RECEIVED loans
    total_amount = Column(Numeric(15, 2), nullable=False)
    current_balance = Column(Numeric(15, 2), nullable=False)
    interest_rate = Column(Numeric(5, 2), nullable=True)
    minimum_payment = Column(Numeric(15, 2), nullable=True)
    loan_date = Column(Date, nullable=True, index=True)
    due_date = Column(Date, nullable=True, index=True)
    payment_frequency = Column(
        SQLEnum(PaymentFrequency),
        nullable=True
    )
    status = Column(
        SQLEnum(LoanStatus),
        nullable=False,
        default=LoanStatus.ACTIVE,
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
    user = relationship("User", backref="loans")
    wallet = relationship("Wallet", backref="loans")

