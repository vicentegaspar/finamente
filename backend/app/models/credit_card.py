"""
Modelo de cartão de crédito.
"""
from sqlalchemy import Column, String, Integer, Numeric, Boolean, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum

from app.database import Base


class CreditCardBrand(str, enum.Enum):
    """Marca do cartão de crédito."""
    VISA = "visa"
    MASTERCARD = "mastercard"
    AMEX = "amex"
    ELO = "elo"
    HIPERCARD = "hipercard"
    DINERS = "diners"
    DISCOVER = "discover"
    JCB = "jcb"
    OTHER = "other"


class CreditCard(Base):
    """
    Modelo de cartão de crédito.
    
    Representa um cartão de crédito do usuário vinculado opcionalmente a uma carteira.
    """
    __tablename__ = "credit_cards"
    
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
    brand = Column(
        SQLEnum(CreditCardBrand),
        nullable=False,
        index=True
    )
    last_four_digits = Column(String(4), nullable=False)
    expiration_month = Column(Integer, nullable=False)
    expiration_year = Column(Integer, nullable=False)
    credit_limit = Column(Numeric(15, 2), nullable=False, default=0.00)
    current_balance = Column(Numeric(15, 2), nullable=False, default=0.00)
    due_day = Column(Integer, nullable=False)
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )
    
    # Relacionamentos
    user = relationship("User", backref="credit_cards")
    wallet = relationship("Wallet", backref="credit_cards")

