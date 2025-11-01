"""
Modelo de conta a pagar (Bill).
"""
from sqlalchemy import Column, String, Text, Date, DateTime, Numeric, Boolean, ForeignKey, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum
from datetime import date

from app.database import Base
from app.models.transaction import RecurrenceFrequency


class BillType(str, enum.Enum):
    """Tipo de conta."""
    UTILITY = "utility"
    RENT = "rent"
    SUBSCRIPTION = "subscription"
    INSURANCE = "insurance"
    TAX = "tax"
    MEDICAL = "medical"
    EDUCATION = "education"
    OTHER = "other"


class BillStatus(str, enum.Enum):
    """Status da conta."""
    PENDING = "pending"
    PAID = "paid"
    OVERDUE = "overdue"
    CANCELLED = "cancelled"


class Bill(Base):
    """
    Modelo de conta a pagar.
    
    Representa uma conta/fatura que o usuário precisa pagar,
    como contas de luz, água, aluguel, assinaturas, etc.
    """
    __tablename__ = "bills"
    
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
    bill_type = Column(
        SQLEnum(BillType),
        nullable=False,
        default=BillType.OTHER,
        index=True
    )
    amount = Column(Numeric(15, 2), nullable=False)
    paid_amount = Column(Numeric(15, 2), nullable=False, default=0.00)
    due_date = Column(Date, nullable=False, index=True)
    reminder_date = Column(Date, nullable=True)
    paid_date = Column(Date, nullable=True)
    is_recurring = Column(Boolean, nullable=False, default=False)
    recurrence_frequency = Column(
        SQLEnum(RecurrenceFrequency),
        nullable=True
    )
    next_due_date = Column(Date, nullable=True, index=True)
    status = Column(
        SQLEnum(BillStatus),
        nullable=False,
        default=BillStatus.PENDING,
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
    user = relationship("User", backref="bills")
    wallet = relationship("Wallet", backref="bills")
    category = relationship("Category", backref="bills")
    
    @property
    def remaining_amount(self):
        """Calcula o valor restante a pagar."""
        return max(self.amount - self.paid_amount, 0)
    
    @property
    def is_overdue(self):
        """Verifica se a conta está vencida."""
        if self.status == BillStatus.PAID or self.status == BillStatus.CANCELLED:
            return False
        return self.due_date < date.today() and self.status != BillStatus.PAID
    
    def mark_as_paid(self, paid_amount: float = None, paid_date: date = None):
        """Marca a conta como paga."""
        if paid_amount is None:
            paid_amount = float(self.amount)
        
        if paid_date is None:
            paid_date = date.today()
        
        self.paid_amount = paid_amount
        self.paid_date = paid_date
        self.status = BillStatus.PAID
        
        # Se é recorrente, calcular próxima data
        if self.is_recurring and self.recurrence_frequency:
            self._calculate_next_due_date()
    
    def _calculate_next_due_date(self):
        """Calcula a próxima data de vencimento para contas recorrentes."""
        if not self.is_recurring or not self.recurrence_frequency:
            return
        
        from dateutil.relativedelta import relativedelta
        
        if self.recurrence_frequency == RecurrenceFrequency.DAILY:
            self.next_due_date = self.due_date + relativedelta(days=1)
        elif self.recurrence_frequency == RecurrenceFrequency.WEEKLY:
            self.next_due_date = self.due_date + relativedelta(weeks=1)
        elif self.recurrence_frequency == RecurrenceFrequency.MONTHLY:
            self.next_due_date = self.due_date + relativedelta(months=1)
        elif self.recurrence_frequency == RecurrenceFrequency.YEARLY:
            self.next_due_date = self.due_date + relativedelta(years=1)

