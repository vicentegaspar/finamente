"""
Modelo de orçamento (Budget).
"""
from sqlalchemy import Column, String, Text, Date, DateTime, Numeric, Boolean, ForeignKey, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum
from datetime import date

from app.database import Base


class BudgetPeriod(str, enum.Enum):
    """Período do orçamento."""
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    YEARLY = "yearly"
    CUSTOM = "custom"


class BudgetStatus(str, enum.Enum):
    """Status do orçamento."""
    ACTIVE = "active"
    EXCEEDED = "exceeded"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class Budget(Base):
    """
    Modelo de orçamento.
    
    Representa um limite de gastos definido pelo usuário para uma categoria
    em um período específico (mês, trimestre, ano).
    """
    __tablename__ = "budgets"
    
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
    amount = Column(Numeric(15, 2), nullable=False)
    period = Column(
        SQLEnum(BudgetPeriod),
        nullable=False,
        default=BudgetPeriod.MONTHLY,
        index=True
    )
    start_date = Column(Date, nullable=False, index=True)
    end_date = Column(Date, nullable=False, index=True)
    status = Column(
        SQLEnum(BudgetStatus),
        nullable=False,
        default=BudgetStatus.ACTIVE,
        index=True
    )
    alert_threshold = Column(Numeric(5, 2), nullable=True, default=80.00)  # Percentual para alerta
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )
    
    # Relacionamentos
    user = relationship("User", backref="budgets")
    wallet = relationship("Wallet", backref="budgets")
    category = relationship("Category", backref="budgets")
    
    @property
    def is_exceeded(self):
        """Verifica se o orçamento foi excedido."""
        # Será calculado pelo service baseado nas transações
        return self.status == BudgetStatus.EXCEEDED
    
    @property
    def is_in_period(self):
        """Verifica se estamos no período do orçamento."""
        today = date.today()
        return self.start_date <= today <= self.end_date
    
    def calculate_remaining_amount(self, spent_amount: float) -> float:
        """Calcula o valor restante do orçamento."""
        return max(float(self.amount) - spent_amount, 0)
    
    def calculate_percentage_used(self, spent_amount: float) -> float:
        """Calcula o percentual usado do orçamento."""
        if float(self.amount) == 0:
            return 100.0
        return min((spent_amount / float(self.amount)) * 100, 100.0)
    
    def should_alert(self, spent_amount: float) -> bool:
        """Verifica se deve alertar o usuário."""
        if not self.alert_threshold:
            return False
        percentage = self.calculate_percentage_used(spent_amount)
        return percentage >= float(self.alert_threshold)

