"""
Schemas de validação e serialização de empréstimo.
"""
from pydantic import BaseModel, Field, model_validator
from datetime import datetime, date
from typing import Optional
from decimal import Decimal
import uuid

from app.models.loan import LoanDirection, LoanType, LoanStatus
from app.models.debt import PaymentFrequency


class LoanBase(BaseModel):
    """Schema base para empréstimo."""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    direction: LoanDirection
    loan_type: LoanType
    borrower_name: Optional[str] = Field(None, min_length=1, max_length=255)
    lender_name: Optional[str] = Field(None, min_length=1, max_length=255)
    total_amount: Decimal = Field(..., decimal_places=2, ge=0)
    current_balance: Decimal = Field(..., decimal_places=2, ge=0)
    interest_rate: Optional[Decimal] = Field(None, decimal_places=2, ge=0, le=100)
    minimum_payment: Optional[Decimal] = Field(None, decimal_places=2, ge=0)
    loan_date: Optional[date] = None
    due_date: Optional[date] = None
    payment_frequency: Optional[PaymentFrequency] = None
    wallet_id: Optional[uuid.UUID] = None
    status: LoanStatus = Field(default=LoanStatus.ACTIVE)
    is_active: bool = Field(default=True)

    @model_validator(mode='after')
    def validate_balance_not_exceed_total(self):
        """Valida que o saldo atual não exceda o valor total."""
        if self.current_balance > self.total_amount:
            raise ValueError('O saldo atual não pode exceder o valor total do empréstimo')
        return self

    @model_validator(mode='after')
    def validate_borrower_or_lender_name(self):
        """Valida que borrower_name seja fornecido para GIVEN e lender_name para RECEIVED."""
        if self.direction == LoanDirection.GIVEN and not self.borrower_name:
            raise ValueError('borrower_name é obrigatório para empréstimos dados (GIVEN)')
        if self.direction == LoanDirection.RECEIVED and not self.lender_name:
            raise ValueError('lender_name é obrigatório para empréstimos recebidos (RECEIVED)')
        return self


class LoanCreate(LoanBase):
    """Schema para criação de empréstimo."""
    pass


class LoanUpdate(BaseModel):
    """Schema para atualização de empréstimo."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    direction: Optional[LoanDirection] = None
    loan_type: Optional[LoanType] = None
    borrower_name: Optional[str] = Field(None, min_length=1, max_length=255)
    lender_name: Optional[str] = Field(None, min_length=1, max_length=255)
    total_amount: Optional[Decimal] = Field(None, decimal_places=2, ge=0)
    current_balance: Optional[Decimal] = Field(None, decimal_places=2, ge=0)
    interest_rate: Optional[Decimal] = Field(None, decimal_places=2, ge=0, le=100)
    minimum_payment: Optional[Decimal] = Field(None, decimal_places=2, ge=0)
    loan_date: Optional[date] = None
    due_date: Optional[date] = None
    payment_frequency: Optional[PaymentFrequency] = None
    wallet_id: Optional[uuid.UUID] = None
    status: Optional[LoanStatus] = None
    is_active: Optional[bool] = None

    @model_validator(mode='after')
    def validate_balance_not_exceed_total(self):
        """Valida que o saldo atual não exceda o valor total."""
        if self.current_balance is not None and self.total_amount is not None:
            if self.current_balance > self.total_amount:
                raise ValueError('O saldo atual não pode exceder o valor total do empréstimo')
        return self


class LoanResponse(LoanBase):
    """Schema de resposta do empréstimo."""
    id: uuid.UUID
    user_id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

