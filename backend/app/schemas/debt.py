"""
Schemas de validação e serialização de dívida.
"""
from pydantic import BaseModel, Field, model_validator
from datetime import datetime, date
from typing import Optional
from decimal import Decimal
import uuid

from app.models.debt import DebtType, DebtStatus, PaymentFrequency


class DebtBase(BaseModel):
    """Schema base para dívida."""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    creditor_name: str = Field(..., min_length=1, max_length=255)
    debt_type: DebtType
    total_amount: Decimal = Field(..., decimal_places=2, ge=0)
    current_balance: Decimal = Field(..., decimal_places=2, ge=0)
    interest_rate: Optional[Decimal] = Field(None, decimal_places=2, ge=0, le=100)
    due_date: Optional[date] = None
    minimum_payment: Optional[Decimal] = Field(None, decimal_places=2, ge=0)
    payment_frequency: Optional[PaymentFrequency] = None
    wallet_id: Optional[uuid.UUID] = None
    status: DebtStatus = Field(default=DebtStatus.ACTIVE)
    is_active: bool = Field(default=True)

    @model_validator(mode='after')
    def validate_balance_not_exceed_total(self):
        """Valida que o saldo atual não exceda o valor total."""
        if self.current_balance > self.total_amount:
            raise ValueError('O saldo atual não pode exceder o valor total da dívida')
        return self


class DebtCreate(DebtBase):
    """Schema para criação de dívida."""
    pass


class DebtUpdate(BaseModel):
    """Schema para atualização de dívida."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    creditor_name: Optional[str] = Field(None, min_length=1, max_length=255)
    debt_type: Optional[DebtType] = None
    total_amount: Optional[Decimal] = Field(None, decimal_places=2, ge=0)
    current_balance: Optional[Decimal] = Field(None, decimal_places=2, ge=0)
    interest_rate: Optional[Decimal] = Field(None, decimal_places=2, ge=0, le=100)
    due_date: Optional[date] = None
    minimum_payment: Optional[Decimal] = Field(None, decimal_places=2, ge=0)
    payment_frequency: Optional[PaymentFrequency] = None
    wallet_id: Optional[uuid.UUID] = None
    status: Optional[DebtStatus] = None
    is_active: Optional[bool] = None

    @model_validator(mode='after')
    def validate_balance_not_exceed_total(self):
        """Valida que o saldo atual não exceda o valor total."""
        if self.current_balance is not None and self.total_amount is not None:
            if self.current_balance > self.total_amount:
                raise ValueError('O saldo atual não pode exceder o valor total da dívida')
        return self


class DebtResponse(DebtBase):
    """Schema de resposta da dívida."""
    id: uuid.UUID
    user_id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

