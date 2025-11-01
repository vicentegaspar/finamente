"""
Schemas de validação e serialização de conta a pagar (Bill).
"""
from pydantic import BaseModel, Field, model_validator
from datetime import datetime, date
from typing import Optional
from decimal import Decimal
import uuid

from app.models.bill import BillType, BillStatus
from app.models.transaction import RecurrenceFrequency


class BillBase(BaseModel):
    """Schema base para conta a pagar."""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    bill_type: BillType = Field(default=BillType.OTHER)
    amount: Decimal = Field(..., decimal_places=2, ge=0)
    paid_amount: Decimal = Field(default=0.00, decimal_places=2, ge=0)
    due_date: date
    reminder_date: Optional[date] = None
    is_recurring: bool = Field(default=False)
    recurrence_frequency: Optional[RecurrenceFrequency] = None
    wallet_id: Optional[uuid.UUID] = None
    category_id: Optional[uuid.UUID] = None
    status: BillStatus = Field(default=BillStatus.PENDING)
    is_active: bool = Field(default=True)

    @model_validator(mode='after')
    def validate_amounts(self):
        """Valida que o valor pago não exceda o valor total."""
        if self.paid_amount > self.amount:
            raise ValueError('O valor pago não pode exceder o valor total da conta')
        return self

    @model_validator(mode='after')
    def validate_recurring(self):
        """Valida que contas recorrentes tenham frequência definida."""
        if self.is_recurring and not self.recurrence_frequency:
            raise ValueError('Contas recorrentes devem ter uma frequência definida')
        return self


class BillCreate(BillBase):
    """Schema para criação de conta a pagar."""
    pass


class BillUpdate(BaseModel):
    """Schema para atualização de conta a pagar."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    bill_type: Optional[BillType] = None
    amount: Optional[Decimal] = Field(None, decimal_places=2, ge=0)
    paid_amount: Optional[Decimal] = Field(None, decimal_places=2, ge=0)
    due_date: Optional[date] = None
    reminder_date: Optional[date] = None
    paid_date: Optional[date] = None
    is_recurring: Optional[bool] = None
    recurrence_frequency: Optional[RecurrenceFrequency] = None
    next_due_date: Optional[date] = None
    wallet_id: Optional[uuid.UUID] = None
    category_id: Optional[uuid.UUID] = None
    status: Optional[BillStatus] = None
    is_active: Optional[bool] = None

    @model_validator(mode='after')
    def validate_amounts(self):
        """Valida que o valor pago não exceda o valor total."""
        if self.paid_amount is not None and self.amount is not None:
            if self.paid_amount > self.amount:
                raise ValueError('O valor pago não pode exceder o valor total da conta')
        return self


class BillResponse(BillBase):
    """Schema de resposta da conta a pagar."""
    id: uuid.UUID
    user_id: uuid.UUID
    paid_date: Optional[date] = None
    next_due_date: Optional[date] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class BillPayRequest(BaseModel):
    """Schema para marcar conta como paga."""
    paid_amount: Optional[Decimal] = Field(None, decimal_places=2, ge=0)
    paid_date: Optional[date] = None
    create_transaction: bool = Field(default=False, description="Criar transação automaticamente ao pagar")

