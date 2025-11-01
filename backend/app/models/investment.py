"""
Modelo de investimentos.
"""
from sqlalchemy import Column, String, Text, Date, DateTime, Numeric, Boolean, ForeignKey, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum

from app.database import Base


class InvestmentType(str, enum.Enum):
    """Tipo de investimento."""
    STOCKS = "stocks"
    FIXED_INCOME = "fixed_income"
    REAL_ESTATE = "real_estate"
    CRYPTOCURRENCY = "cryptocurrency"


class InvestmentStatus(str, enum.Enum):
    """Status do investimento."""
    ACTIVE = "active"
    SOLD = "sold"
    MATURED = "matured"
    CANCELLED = "cancelled"


class Investment(Base):
    """
    Modelo de investimento.
    
    Representa um investimento do usuário com informações de compra,
    valor atual e performance.
    """
    __tablename__ = "investments"
    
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
    symbol = Column(String(50), nullable=True)
    investment_type = Column(
        SQLEnum(InvestmentType),
        nullable=False,
        index=True
    )
    purchase_date = Column(Date, nullable=False, index=True)
    purchase_price = Column(Numeric(15, 6), nullable=False)
    quantity = Column(Numeric(15, 6), nullable=False)
    current_price = Column(Numeric(15, 6), nullable=True)
    currency = Column(String(10), nullable=False, default="BRL")
    broker_platform = Column(String(255), nullable=True)
    status = Column(
        SQLEnum(InvestmentStatus),
        nullable=False,
        default=InvestmentStatus.ACTIVE,
        index=True
    )
    notes = Column(Text, nullable=True)
    dividend_yield = Column(Numeric(5, 2), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )
    
    # Relacionamentos
    user = relationship("User", backref="investments")
    wallet = relationship("Wallet", backref="investments")
    
    @property
    def total_purchase_value(self):
        """Calcula o valor total de compra."""
        if self.purchase_price and self.quantity:
            return float(self.purchase_price * self.quantity)
        return 0.0
    
    @property
    def current_value(self):
        """Calcula o valor atual do investimento."""
        if self.current_price and self.quantity:
            return float(self.current_price * self.quantity)
        return 0.0
    
    @property
    def total_return(self):
        """Calcula o retorno total."""
        current_val = self.current_value
        purchase_val = self.total_purchase_value
        return current_val - purchase_val
    
    @property
    def return_percentage(self):
        """Calcula o percentual de retorno."""
        purchase_val = self.total_purchase_value
        if purchase_val == 0:
            return 0.0
        return ((self.total_return / purchase_val) * 100)

