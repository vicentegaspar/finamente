"""
Schemas de validação e serialização de lembrete (Reminder).
"""
from pydantic import BaseModel, Field, model_validator
from datetime import datetime, date, time
from typing import Optional
import uuid

from app.models.reminder import ReminderType, ReminderStatus, ReminderPriority, RecurrenceFrequency


class ReminderBase(BaseModel):
    """Schema base para lembrete."""
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    reminder_type: ReminderType = Field(default=ReminderType.CUSTOM)
    reminder_date: date
    reminder_time: Optional[time] = None
    is_recurring: bool = Field(default=False)
    recurrence_frequency: Optional[RecurrenceFrequency] = None
    recurrence_interval: int = Field(default=1, ge=1)
    next_reminder_date: Optional[date] = None
    status: ReminderStatus = Field(default=ReminderStatus.PENDING)
    priority: ReminderPriority = Field(default=ReminderPriority.MEDIUM)
    is_active: bool = Field(default=True)
    bill_id: Optional[uuid.UUID] = None
    subscription_id: Optional[uuid.UUID] = None
    debt_id: Optional[uuid.UUID] = None
    savings_goal_id: Optional[uuid.UUID] = None

    @model_validator(mode='after')
    def validate_recurrence(self):
        """Valida que se é recorrente, deve ter frequência definida."""
        if self.is_recurring and not self.recurrence_frequency:
            raise ValueError('Lembretes recorrentes devem ter uma frequência definida')
        
        if not self.is_recurring and self.recurrence_frequency:
            raise ValueError('Apenas lembretes recorrentes podem ter frequência definida')
        
        return self

    @model_validator(mode='after')
    def validate_dates(self):
        """Valida que as datas estejam em ordem lógica."""
        if self.next_reminder_date and self.reminder_date:
            if self.next_reminder_date < self.reminder_date:
                raise ValueError('A próxima data de lembrete não pode ser anterior à data do lembrete')
        
        return self


class ReminderCreate(ReminderBase):
    """Schema para criação de lembrete."""
    pass


class ReminderUpdate(BaseModel):
    """Schema para atualização de lembrete."""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    reminder_type: Optional[ReminderType] = None
    reminder_date: Optional[date] = None
    reminder_time: Optional[time] = None
    is_recurring: Optional[bool] = None
    recurrence_frequency: Optional[RecurrenceFrequency] = None
    recurrence_interval: Optional[int] = Field(None, ge=1)
    next_reminder_date: Optional[date] = None
    status: Optional[ReminderStatus] = None
    priority: Optional[ReminderPriority] = None
    is_active: Optional[bool] = None
    bill_id: Optional[uuid.UUID] = None
    subscription_id: Optional[uuid.UUID] = None
    debt_id: Optional[uuid.UUID] = None
    savings_goal_id: Optional[uuid.UUID] = None

    @model_validator(mode='after')
    def validate_recurrence(self):
        """Valida que se é recorrente, deve ter frequência definida."""
        if self.is_recurring is not None and self.recurrence_frequency is not None:
            if self.is_recurring and not self.recurrence_frequency:
                raise ValueError('Lembretes recorrentes devem ter uma frequência definida')
        
        if self.is_recurring is False and self.recurrence_frequency is not None:
            raise ValueError('Apenas lembretes recorrentes podem ter frequência definida')
        
        return self

    @model_validator(mode='after')
    def validate_dates(self):
        """Valida que as datas estejam em ordem lógica."""
        if self.next_reminder_date and self.reminder_date:
            if self.next_reminder_date < self.reminder_date:
                raise ValueError('A próxima data de lembrete não pode ser anterior à data do lembrete')
        
        return self


class ReminderResponse(ReminderBase):
    """Schema de resposta do lembrete."""
    id: uuid.UUID
    user_id: uuid.UUID
    completed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

