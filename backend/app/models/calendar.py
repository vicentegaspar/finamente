"""
Modelo de evento do calendário financeiro.
"""
from sqlalchemy import Column, String, Text, Integer, Date, DateTime, Boolean, ForeignKey, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum

from app.database import Base


class CalendarEventType(str, enum.Enum):
    """Tipo de evento do calendário."""
    TRANSACTION = "transaction"
    DEBT = "debt"
    CREDIT_CARD = "credit_card"
    WISHLIST = "wishlist"
    CUSTOM = "custom"


class CalendarEventStatus(str, enum.Enum):
    """Status do evento do calendário."""
    UPCOMING = "upcoming"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class CalendarEvent(Base):
    """
    Modelo de evento do calendário financeiro.
    
    Representa um evento no calendário do usuário, podendo ser originado de
    transações, dívidas, cartões de crédito, wishlist ou eventos customizados.
    """
    __tablename__ = "calendar_events"
    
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
    event_date = Column(Date, nullable=False, index=True)
    event_type = Column(
        SQLEnum(CalendarEventType),
        nullable=False,
        index=True
    )
    related_entity_type = Column(String(50), nullable=True)
    related_entity_id = Column(UUID(as_uuid=True), nullable=True)
    is_reminder = Column(Boolean, nullable=False, default=False)
    reminder_days_before = Column(Integer, nullable=True)
    reminder_sent = Column(Boolean, nullable=False, default=False)
    status = Column(
        SQLEnum(CalendarEventStatus),
        nullable=False,
        default=CalendarEventStatus.UPCOMING,
        index=True
    )
    color = Column(String(7), nullable=True, default="#3B82F6")  # Hex color for UI
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )
    
    # Relacionamentos
    user = relationship("User", backref="calendar_events")

