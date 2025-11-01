"""
Modelo de assinatura (Subscription).
"""
from sqlalchemy import Column, String, Text, Date, DateTime, Numeric, Boolean, ForeignKey, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum
from datetime import date

from app.database import Base


class SubscriptionType(str, enum.Enum):
    """Tipo de assinatura."""
    STREAMING = "streaming"
    SOFTWARE = "software"
    GYM = "gym"
    MUSIC = "music"
    NEWS = "news"
    CLOUD = "cloud"
    OTHER = "other"


class SubscriptionStatus(str, enum.Enum):
    """Status da assinatura."""
    ACTIVE = "active"
    PAUSED = "paused"
    CANCELLED = "cancelled"
    EXPIRED = "expired"


class BillingFrequency(str, enum.Enum):
    """Frequência de cobrança."""
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    ANNUAL = "annual"


class Subscription(Base):
    """
    Modelo de assinatura.
    
    Representa uma assinatura recorrente do usuário,
    como Netflix, Spotify, serviços de nuvem, etc.
    """
    __tablename__ = "subscriptions"
    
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
    category_id = Column(
        UUID(as_uuid=True),
        ForeignKey("categories.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    service_name = Column(String(255), nullable=True)
    provider_name = Column(String(255), nullable=True)
    subscription_type = Column(
        SQLEnum(SubscriptionType),
        nullable=False,
        default=SubscriptionType.OTHER,
        index=True
    )
    amount = Column(Numeric(15, 2), nullable=False)
    billing_frequency = Column(
        SQLEnum(BillingFrequency),
        nullable=False,
        index=True
    )
    start_date = Column(Date, nullable=False, index=True)
    end_date = Column(Date, nullable=True, index=True)
    next_billing_date = Column(Date, nullable=True, index=True)
    cancellation_date = Column(Date, nullable=True)
    status = Column(
        SQLEnum(SubscriptionStatus),
        nullable=False,
        default=SubscriptionStatus.ACTIVE,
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
    user = relationship("User", backref="subscriptions")
    wallet = relationship("Wallet", backref="subscriptions")
    category = relationship("Category", backref="subscriptions")
    
    def calculate_next_billing_date(self, from_date: date = None):
        """Calcula a próxima data de cobrança baseada na frequência."""
        if from_date is None:
            from_date = self.next_billing_date or self.start_date
        
        if not from_date:
            return None
        
        from dateutil.relativedelta import relativedelta
        
        if self.billing_frequency == BillingFrequency.DAILY:
            return from_date + relativedelta(days=1)
        elif self.billing_frequency == BillingFrequency.WEEKLY:
            return from_date + relativedelta(weeks=1)
        elif self.billing_frequency == BillingFrequency.MONTHLY:
            return from_date + relativedelta(months=1)
        elif self.billing_frequency == BillingFrequency.QUARTERLY:
            return from_date + relativedelta(months=3)
        elif self.billing_frequency == BillingFrequency.ANNUAL:
            return from_date + relativedelta(years=1)
        
        return None
    
    @property
    def is_expired(self):
        """Verifica se a assinatura está expirada."""
        if not self.end_date:
            return False
        return self.end_date < date.today()
    
    @property
    def monthly_cost(self):
        """Calcula o custo mensal equivalente."""
        if self.billing_frequency == BillingFrequency.DAILY:
            return float(self.amount * 30)
        elif self.billing_frequency == BillingFrequency.WEEKLY:
            return float(self.amount * 4.33)  # Aproximação
        elif self.billing_frequency == BillingFrequency.MONTHLY:
            return float(self.amount)
        elif self.billing_frequency == BillingFrequency.QUARTERLY:
            return float(self.amount / 3)
        elif self.billing_frequency == BillingFrequency.ANNUAL:
            return float(self.amount / 12)
        
        return float(self.amount)
    
    @property
    def annual_cost(self):
        """Calcula o custo anual equivalente."""
        if self.billing_frequency == BillingFrequency.DAILY:
            return float(self.amount * 365)
        elif self.billing_frequency == BillingFrequency.WEEKLY:
            return float(self.amount * 52)
        elif self.billing_frequency == BillingFrequency.MONTHLY:
            return float(self.amount * 12)
        elif self.billing_frequency == BillingFrequency.QUARTERLY:
            return float(self.amount * 4)
        elif self.billing_frequency == BillingFrequency.ANNUAL:
            return float(self.amount)
        
        return float(self.amount)

