"""
Modelo de fonte de renda (Income Source).
"""
from sqlalchemy import Column, String, Text, Date, DateTime, Numeric, Boolean, ForeignKey, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum

from app.database import Base


class IncomeSourceType(str, enum.Enum):
    """Tipo de fonte de renda."""
    SALARY = "salary"
    FREELANCE = "freelance"
    BUSINESS = "business"
    INVESTMENT = "investment"
    RENTAL = "rental"
    PENSION = "pension"
    OTHER = "other"


class IncomeStatus(str, enum.Enum):
    """Status da fonte de renda."""
    ACTIVE = "active"
    INACTIVE = "inactive"
    ON_HOLD = "on_hold"


class IncomePaymentFrequency(str, enum.Enum):
    """Frequência de pagamento."""
    DAILY = "daily"
    WEEKLY = "weekly"
    BIWEEKLY = "biweekly"
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    YEARLY = "yearly"
    IRREGULAR = "irregular"


class IncomeSource(Base):
    """
    Modelo de fonte de renda.
    
    Representa uma fonte de renda do usuário, como salário, freelance,
    negócios, investimentos, aluguéis, etc.
    """
    __tablename__ = "income_sources"
    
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
    income_type = Column(
        SQLEnum(IncomeSourceType),
        nullable=False,
        default=IncomeSourceType.OTHER,
        index=True
    )
    expected_monthly_amount = Column(Numeric(15, 2), nullable=False)
    payment_frequency = Column(
        SQLEnum(IncomePaymentFrequency),
        nullable=False,
        default=IncomePaymentFrequency.MONTHLY,
        index=True
    )
    status = Column(
        SQLEnum(IncomeStatus),
        nullable=False,
        default=IncomeStatus.ACTIVE,
        index=True
    )
    start_date = Column(Date, nullable=False, index=True)
    end_date = Column(Date, nullable=True, index=True)
    last_payment_date = Column(Date, nullable=True)
    is_active = Column(Boolean, nullable=False, default=True, index=True)
    is_taxable = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )
    
    # Relacionamentos
    user = relationship("User", backref="income_sources")
    wallet = relationship("Wallet", backref="income_sources")
    
    @property
    def is_currently_active(self):
        """Verifica se a fonte de renda está ativa no momento."""
        from datetime import date
        if not self.is_active or self.status != IncomeStatus.ACTIVE:
            return False
        
        today = date.today()
        if self.start_date and self.start_date > today:
            return False
        
        if self.end_date and self.end_date < today:
            return False
        
        return True

