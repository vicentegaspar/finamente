"""
Schemas de validação e serialização de evento do calendário.
"""
from pydantic import BaseModel, Field
from datetime import datetime, date
from typing import Optional, List, Dict
from decimal import Decimal
import uuid

from app.models.calendar import CalendarEventType, CalendarEventStatus


class CalendarEventBase(BaseModel):
    """Schema base para evento do calendário."""
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    event_date: date
    event_type: CalendarEventType
    related_entity_type: Optional[str] = Field(None, max_length=50)
    related_entity_id: Optional[uuid.UUID] = None
    is_reminder: bool = Field(default=False)
    reminder_days_before: Optional[int] = Field(None, ge=0, le=365)
    reminder_sent: bool = Field(default=False)
    status: CalendarEventStatus = Field(default=CalendarEventStatus.UPCOMING)
    color: Optional[str] = Field(None, pattern="^#[0-9A-Fa-f]{6}$")


class CalendarEventCreate(CalendarEventBase):
    """Schema para criação de evento do calendário."""
    pass


class CalendarEventUpdate(BaseModel):
    """Schema para atualização de evento do calendário."""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    event_date: Optional[date] = None
    event_type: Optional[CalendarEventType] = None
    related_entity_type: Optional[str] = Field(None, max_length=50)
    related_entity_id: Optional[uuid.UUID] = None
    is_reminder: Optional[bool] = None
    reminder_days_before: Optional[int] = Field(None, ge=0, le=365)
    reminder_sent: Optional[bool] = None
    status: Optional[CalendarEventStatus] = None
    color: Optional[str] = Field(None, pattern="^#[0-9A-Fa-f]{6}$")


class CalendarEventResponse(CalendarEventBase):
    """Schema de resposta do evento do calendário."""
    id: uuid.UUID
    user_id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class CalendarEventFilter(BaseModel):
    """Schema para filtrar eventos do calendário."""
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    event_type: Optional[CalendarEventType] = None
    status: Optional[CalendarEventStatus] = None
    is_reminder: Optional[bool] = None


class CalendarAggregatedResponse(BaseModel):
    """Schema para resposta agregada de eventos por data."""
    date: date
    events: List[CalendarEventResponse]
    
    class Config:
        from_attributes = True

