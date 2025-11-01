"""
Schemas de validação e serialização de transações recorrentes.
"""
from pydantic import BaseModel, Field
from datetime import datetime, date
from typing import Optional, List
from decimal import Decimal
import uuid

from app.models.recurring_transaction import RecurringStatus
from app.models.transaction import TransactionType, TransactionClassification, RecurrenceFrequency


class RecurringTransactionBase(BaseModel):
    """Schema base para transação recorrente."""
    wallet_id: uuid.UUID
    category_id: uuid.UUID
    subcategory_id: Optional[uuid.UUID] = None
    type: TransactionType
    classification: TransactionClassification = TransactionClassification.FIXED
    value: Decimal = Field(..., decimal_places=2, gt=0)
    description: str = Field(..., min_length=1, max_length=500)
    notes: Optional[str] = None
    frequency: RecurrenceFrequency
    start_date: date
    end_date: Optional[date] = None
    day_of_month: Optional[int] = Field(None, ge=1, le=31)
    day_of_week: Optional[int] = Field(None, ge=0, le=6)  # 0=Monday, 6=Sunday


class RecurringTransactionCreate(RecurringTransactionBase):
    """Schema para criação de transação recorrente."""
    pass


class RecurringTransactionUpdate(BaseModel):
    """Schema para atualização de transação recorrente."""
    wallet_id: Optional[uuid.UUID] = None
    category_id: Optional[uuid.UUID] = None
    subcategory_id: Optional[uuid.UUID] = None
    type: Optional[TransactionType] = None
    classification: Optional[TransactionClassification] = None
    value: Optional[Decimal] = Field(None, decimal_places=2, gt=0)
    description: Optional[str] = Field(None, min_length=1, max_length=500)
    notes: Optional[str] = None
    frequency: Optional[RecurrenceFrequency] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    day_of_month: Optional[int] = Field(None, ge=1, le=31)
    day_of_week: Optional[int] = Field(None, ge=0, le=6)
    status: Optional[RecurringStatus] = None


class RecurringTransactionOccurrence(BaseModel):
    """Schema para uma ocorrência de transação recorrente."""
    due_date: date
    value: Decimal
    description: str
    will_be_generated: bool = False  # Se já foi gerada ou será gerada


class RecurringTransactionResponse(RecurringTransactionBase):
    """Schema de resposta da transação recorrente."""
    id: uuid.UUID
    user_id: uuid.UUID
    status: RecurringStatus
    last_generated_date: Optional[date] = None
    next_due_date: Optional[date] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class RecurringTransactionOccurrenceResponse(BaseModel):
    """Schema de resposta para lista de ocorrências."""
    recurring_transaction_id: uuid.UUID
    occurrences: List[RecurringTransactionOccurrence]
    total_upcoming: int
    next_due_date: Optional[date] = None
    
    class Config:
        from_attributes = True

