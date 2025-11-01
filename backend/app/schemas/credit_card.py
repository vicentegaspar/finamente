"""
Schemas de validação e serialização de cartão de crédito.
"""
from pydantic import BaseModel, Field, model_validator
from datetime import datetime
from typing import Optional
from decimal import Decimal
import uuid

from app.models.credit_card import CreditCardBrand


class CreditCardBase(BaseModel):
    """Schema base para cartão de crédito."""
    name: str = Field(..., min_length=1, max_length=255)
    brand: CreditCardBrand
    last_four_digits: str = Field(..., min_length=4, max_length=4, pattern="^[0-9]{4}$")
    expiration_month: int = Field(..., ge=1, le=12)
    expiration_year: int = Field(..., ge=1900, le=2200)
    credit_limit: Decimal = Field(..., decimal_places=2, ge=0)
    current_balance: Decimal = Field(default=Decimal("0.00"), decimal_places=2, ge=0)
    due_day: int = Field(..., ge=1, le=31)
    wallet_id: Optional[uuid.UUID] = None
    is_active: bool = Field(default=True)

    @model_validator(mode='after')
    def validate_balance_not_exceed_limit(self):
        """Valida que o saldo não exceda o limite."""
        if self.current_balance > self.credit_limit:
            raise ValueError('O saldo atual não pode exceder o limite de crédito')
        return self


class CreditCardCreate(CreditCardBase):
    """Schema para criação de cartão de crédito."""
    pass


class CreditCardUpdate(BaseModel):
    """Schema para atualização de cartão de crédito."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    brand: Optional[CreditCardBrand] = None
    last_four_digits: Optional[str] = Field(None, min_length=4, max_length=4, pattern="^[0-9]{4}$")
    expiration_month: Optional[int] = Field(None, ge=1, le=12)
    expiration_year: Optional[int] = Field(None, ge=1900, le=2200)
    credit_limit: Optional[Decimal] = Field(None, decimal_places=2, ge=0)
    current_balance: Optional[Decimal] = Field(None, decimal_places=2, ge=0)
    due_day: Optional[int] = Field(None, ge=1, le=31)
    wallet_id: Optional[uuid.UUID] = None
    is_active: Optional[bool] = None

    @model_validator(mode='after')
    def validate_balance_not_exceed_limit(self):
        """Valida que o saldo não exceda o limite."""
        if self.current_balance is not None and self.credit_limit is not None:
            if self.current_balance > self.credit_limit:
                raise ValueError('O saldo atual não pode exceder o limite de crédito')
        return self


class CreditCardResponse(CreditCardBase):
    """Schema de resposta do cartão de crédito."""
    id: uuid.UUID
    user_id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

