"""
Modelo de lembrete (Reminder).
"""
from sqlalchemy import Column, String, Text, Date, Time, DateTime, Boolean, ForeignKey, Enum as SQLEnum, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum
from datetime import date, timedelta

from app.database import Base


class ReminderType(str, enum.Enum):
    """Tipo de lembrete."""
    BILL = "bill"
    PAYMENT = "payment"
    GOAL = "goal"
    SUBSCRIPTION = "subscription"
    DEBT = "debt"
    CUSTOM = "custom"


class ReminderStatus(str, enum.Enum):
    """Status do lembrete."""
    PENDING = "pending"
    COMPLETED = "completed"
    DISMISSED = "dismissed"
    OVERDUE = "overdue"


class ReminderPriority(str, enum.Enum):
    """Prioridade do lembrete."""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class RecurrenceFrequency(str, enum.Enum):
    """Frequência de recorrência."""
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    YEARLY = "yearly"


class Reminder(Base):
    """
    Modelo de lembrete.
    
    Representa um lembrete para tarefas financeiras como pagamentos,
    metas, assinaturas, etc. Pode ser único ou recorrente.
    """
    __tablename__ = "reminders"
    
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
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    reminder_type = Column(
        SQLEnum(ReminderType),
        nullable=False,
        default=ReminderType.CUSTOM,
        index=True
    )
    reminder_date = Column(Date, nullable=False, index=True)
    reminder_time = Column(Time, nullable=True)
    is_recurring = Column(Boolean, nullable=False, default=False)
    recurrence_frequency = Column(
        SQLEnum(RecurrenceFrequency),
        nullable=True
    )
    recurrence_interval = Column(Integer, nullable=False, default=1)
    next_reminder_date = Column(Date, nullable=True, index=True)
    status = Column(
        SQLEnum(ReminderStatus),
        nullable=False,
        default=ReminderStatus.PENDING,
        index=True
    )
    priority = Column(
        SQLEnum(ReminderPriority),
        nullable=False,
        default=ReminderPriority.MEDIUM,
        index=True
    )
    is_active = Column(Boolean, nullable=False, default=True, index=True)
    
    # Optional foreign keys to related entities
    bill_id = Column(
        UUID(as_uuid=True),
        ForeignKey("bills.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )
    subscription_id = Column(
        UUID(as_uuid=True),
        ForeignKey("subscriptions.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )
    debt_id = Column(
        UUID(as_uuid=True),
        ForeignKey("debts.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )
    savings_goal_id = Column(
        UUID(as_uuid=True),
        ForeignKey("savings_goals.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )
    
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )
    
    # Relacionamentos
    user = relationship("User", backref="reminders")
    bill = relationship("Bill", backref="reminders")
    subscription = relationship("Subscription", backref="reminders")
    debt = relationship("Debt", backref="reminders")
    savings_goal = relationship("SavingsGoal", backref="reminders")
    
    def calculate_next_reminder_date(self, from_date: date = None) -> date:
        """
        Calcula a próxima data de lembrete baseada na frequência de recorrência.
        
        Args:
            from_date: Data de referência (usa reminder_date se não fornecido)
        
        Returns:
            Próxima data de lembrete ou None se não recorrente
        """
        if not self.is_recurring or not self.recurrence_frequency:
            return None
        
        if from_date is None:
            from_date = self.next_reminder_date or self.reminder_date
        
        if not from_date:
            return None
        
        delta_days = 0
        
        if self.recurrence_frequency == RecurrenceFrequency.DAILY:
            delta_days = self.recurrence_interval
        elif self.recurrence_frequency == RecurrenceFrequency.WEEKLY:
            delta_days = self.recurrence_interval * 7
        elif self.recurrence_frequency == RecurrenceFrequency.MONTHLY:
            # Usar timedelta aproximado para meses
            delta_days = self.recurrence_interval * 30
        elif self.recurrence_frequency == RecurrenceFrequency.YEARLY:
            delta_days = self.recurrence_interval * 365
        
        return from_date + timedelta(days=delta_days)
    
    @property
    def is_overdue(self) -> bool:
        """Verifica se o lembrete está vencido."""
        if self.status in [ReminderStatus.COMPLETED, ReminderStatus.DISMISSED]:
            return False
        return self.reminder_date < date.today()

