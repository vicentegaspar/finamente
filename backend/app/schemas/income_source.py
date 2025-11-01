"""
Schemas de validação e serialização de fontes de renda.
"""
from pydantic import BaseModel, Field, model_validator
from datetime import datetime, date
from typing import Optional
from decimal import Decimal
import uuid

from app.models.income_source import IncomeSourceType, IncomeStatus, IncomePaymentFrequency


class IncomeSourceBase(BaseModel):
    """Schema base para fonte de renda."""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    income_type: IncomeSourceType = Field(default=IncomeSourceType.OTHER)
    expected_monthly_amount: Decimal = Field(..., decimal_places=2, gt=0)
    payment_frequency: IncomePaymentFrequency = Field(default=IncomePaymentFrequency.MONTHLY)
    status: IncomeStatus = Field(default=IncomeStatus.ACTIVE)
    start_date: date = Field(...)
    end_date: Optional[date] = None
    last_payment_date: Optional[date] = None
    is_active: bool = Field(default=True)
    is_taxable: bool = Field(default=True)
    wallet_id: Optional[uuid.UUID] = None

    @model_validator(mode='after')
    def validate_dates(self):
        """Valida que a data de término seja posterior à data de início."""
        if self.end_date and self.start_date:
            if self.end_date < self.start_date:
                raise ValueError('A data de término deve ser posterior à data de início')
        return self


class IncomeSourceCreate(IncomeSourceBase):
    """Schema para criação de fonte de renda."""
    pass


class IncomeSourceUpdate(BaseModel):
    """Schema para atualização de fonte de renda."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    income_type: Optional[IncomeSourceType] = None
    expected_monthly_amount: Optional[Decimal] = Field(None, decimal_places=2, gt=0)
    payment_frequency: Optional[IncomePaymentFrequency] = None
    status: Optional[IncomeStatus] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    last_payment_date: Optional[date] = None
    is_active: Optional[bool] = None
    is_taxable: Optional[bool] = None
    wallet_id: Optional[uuid.UUID] = None

    @model_validator(mode='after')
    def validate_dates(self):
        """Valida que a data de término seja posterior à data de início."""
        if self.end_date is not None and self.start_date is not None:
            if self.end_date < self.start_date:
                raise ValueError('A data de término deve ser posterior à data de início')
        return self


class IncomeSourceResponse(IncomeSourceBase):
    """Schema de resposta da fonte de renda."""
    id: uuid.UUID
    user_id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

