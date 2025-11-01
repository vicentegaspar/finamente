"""
Schemas de validação e serialização de transação.
"""
from pydantic import BaseModel, Field
from datetime import date, datetime
from typing import Optional, List
from decimal import Decimal
import uuid
from enum import Enum


class TransactionTypeEnum(str, Enum):
    """Enum para tipo de transação."""
    INCOME = "income"
    EXPENSE = "expense"


class TransactionClassificationEnum(str, Enum):
    """Enum para classificação da transação."""
    FIXED = "fixed"
    VARIABLE = "variable"


class TransactionStatusEnum(str, Enum):
    """Enum para status da transação."""
    PENDING = "pending"
    PAID = "paid"
    OVERDUE = "overdue"
    CANCELLED = "cancelled"


class RecurrenceFrequencyEnum(str, Enum):
    """Enum para frequência de recorrência."""
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    YEARLY = "yearly"


class TransactionBase(BaseModel):
    """Schema base para transação."""
    type: TransactionTypeEnum
    classification: TransactionClassificationEnum = TransactionClassificationEnum.VARIABLE
    category_id: uuid.UUID
    subcategory_id: Optional[uuid.UUID] = None
    value: Decimal = Field(..., gt=0, decimal_places=2)
    due_date: date
    paid_date: Optional[date] = None
    description: str = Field(..., min_length=1, max_length=500)
    notes: Optional[str] = None
    is_recurring: bool = False
    recurrence_frequency: Optional[RecurrenceFrequencyEnum] = None
    status: TransactionStatusEnum = TransactionStatusEnum.PENDING
    tags: Optional[List[str]] = None


class TransactionCreate(TransactionBase):
    """Schema para criação de transação."""
    wallet_id: uuid.UUID


class TransactionUpdate(BaseModel):
    """Schema para atualização de transação."""
    type: Optional[TransactionTypeEnum] = None
    classification: Optional[TransactionClassificationEnum] = None
    category_id: Optional[uuid.UUID] = None
    subcategory_id: Optional[uuid.UUID] = None
    value: Optional[Decimal] = Field(None, gt=0, decimal_places=2)
    due_date: Optional[date] = None
    paid_date: Optional[date] = None
    description: Optional[str] = Field(None, min_length=1, max_length=500)
    notes: Optional[str] = None
    is_recurring: Optional[bool] = None
    recurrence_frequency: Optional[RecurrenceFrequencyEnum] = None
    status: Optional[TransactionStatusEnum] = None
    tags: Optional[List[str]] = None


class TransactionResponse(TransactionBase):
    """Schema de resposta da transação."""
    id: uuid.UUID
    wallet_id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class TransactionFilter(BaseModel):
    """Schema para filtros de busca de transações."""
    wallet_id: Optional[uuid.UUID] = None
    type: Optional[TransactionTypeEnum] = None
    category_id: Optional[uuid.UUID] = None
    status: Optional[TransactionStatusEnum] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    min_value: Optional[Decimal] = None
    max_value: Optional[Decimal] = None
    tags: Optional[List[str]] = None

