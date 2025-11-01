"""
Modelo de transação recorrente.
"""
from sqlalchemy import Column, String, Text, Date, DateTime, Numeric, Boolean, ForeignKey, Integer, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum
from datetime import date, timedelta
from dateutil.relativedelta import relativedelta

from app.database import Base
from app.models.transaction import TransactionType, TransactionClassification, RecurrenceFrequency


class RecurringStatus(str, enum.Enum):
    """Status da transação recorrente."""
    ACTIVE = "active"
    PAUSED = "paused"
    CANCELLED = "cancelled"


class RecurringTransaction(Base):
    """
    Modelo de transação recorrente.
    
    Representa um template de transação que se repete automaticamente
    com base em uma frequência definida (diária, semanal, mensal, anual).
    """
    __tablename__ = "recurring_transactions"
    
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
        ForeignKey("wallets.id", ondelete="CASCADE"),
        nullable=False,
        index=True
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
    type = Column(
        SQLEnum(TransactionType),
        nullable=False,
        index=True
    )
    classification = Column(
        SQLEnum(TransactionClassification),
        nullable=False,
        default=TransactionClassification.FIXED
    )
    value = Column(Numeric(15, 2), nullable=False)
    description = Column(String(500), nullable=False)
    notes = Column(Text, nullable=True)
    frequency = Column(
        SQLEnum(RecurrenceFrequency),
        nullable=False,
        index=True
    )
    start_date = Column(Date, nullable=False, index=True)
    end_date = Column(Date, nullable=True)
    day_of_month = Column(Integer, nullable=True)  # For monthly: 1-31
    day_of_week = Column(Integer, nullable=True)  # For weekly: 0-6 (Monday=0, Sunday=6)
    status = Column(
        SQLEnum(RecurringStatus),
        nullable=False,
        default=RecurringStatus.ACTIVE,
        index=True
    )
    last_generated_date = Column(Date, nullable=True)
    next_due_date = Column(Date, nullable=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )
    
    # Relacionamentos
    user = relationship("User", backref="recurring_transactions")
    wallet = relationship("Wallet", backref="recurring_transactions")
    category = relationship("Category", foreign_keys=[category_id], backref="recurring_transactions")
    subcategory = relationship("Category", foreign_keys=[subcategory_id])
    
    @property
    def is_active(self):
        """Verifica se a transação recorrente está ativa."""
        return self.status == RecurringStatus.ACTIVE
    
    def calculate_next_due_date(self, reference_date: date = None) -> date:
        """
        Calcula a próxima data de vencimento baseada na frequência.
        
        Args:
            reference_date: Data de referência (usa hoje se não fornecido)
        
        Returns:
            Próxima data de vencimento ou None se já passou do end_date
        """
        if reference_date is None:
            reference_date = date.today()
        
        # Se tem end_date e já passou, retorna None
        if self.end_date and reference_date > self.end_date:
            return None
        
        # Se ainda não começou, retorna start_date
        if reference_date < self.start_date:
            return self.start_date
        
        # Se está pausada ou cancelada, retorna None
        if self.status != RecurringStatus.ACTIVE:
            return None
        
        current_date = reference_date
        if self.last_generated_date and self.last_generated_date > current_date:
            current_date = self.last_generated_date
        
        if self.frequency == RecurrenceFrequency.DAILY:
            next_date = current_date + timedelta(days=1)
        elif self.frequency == RecurrenceFrequency.WEEKLY:
            # Calcular próximo dia da semana
            if self.day_of_week is not None:
                days_ahead = self.day_of_week - current_date.weekday()
                if days_ahead <= 0:  # Target day already happened this week
                    days_ahead += 7
                next_date = current_date + timedelta(days=days_ahead)
            else:
                # Se não especificado, usa o dia da semana do start_date
                days_ahead = self.start_date.weekday() - current_date.weekday()
                if days_ahead <= 0:
                    days_ahead += 7
                next_date = current_date + timedelta(days=days_ahead)
        elif self.frequency == RecurrenceFrequency.MONTHLY:
            # Calcular próximo mês
            if self.day_of_month is not None:
                # Tentar usar o dia especificado do próximo mês
                try:
                    next_date = (current_date + relativedelta(months=1)).replace(day=self.day_of_month)
                except ValueError:
                    # Se o dia não existe (ex: 31 de fevereiro), usar último dia do mês
                    next_month = current_date + relativedelta(months=1)
                    last_day = (next_month + relativedelta(day=1) - timedelta(days=1)).day
                    next_date = next_month.replace(day=min(self.day_of_month, last_day))
            else:
                # Usa o mesmo dia do mês do start_date
                next_date = current_date + relativedelta(months=1)
                try:
                    next_date = next_date.replace(day=self.start_date.day)
                except ValueError:
                    # Ajustar para último dia do mês se necessário
                    last_day = (next_date + relativedelta(day=1) - timedelta(days=1)).day
                    next_date = next_date.replace(day=min(self.start_date.day, last_day))
        elif self.frequency == RecurrenceFrequency.YEARLY:
            # Calcular próximo ano
            next_date = current_date + relativedelta(years=1)
            try:
                next_date = next_date.replace(month=self.start_date.month, day=self.start_date.day)
            except ValueError:
                # Ajustar para último dia do mês se necessário (ex: 29 de fevereiro)
                last_day = (next_date + relativedelta(day=1) - timedelta(days=1)).day
                next_date = next_date.replace(day=min(self.start_date.day, last_day))
        else:
            return None
        
        # Se tem end_date e passou, retorna None
        if self.end_date and next_date > self.end_date:
            return None
        
        return next_date

