"""
Schemas de validação e serialização de assinatura (Subscription).
"""
from pydantic import BaseModel, Field, model_validator
from datetime import datetime, date
from typing import Optional
from decimal import Decimal
import uuid

from app.models.subscription import SubscriptionType, SubscriptionStatus, BillingFrequency


class SubscriptionBase(BaseModel):
    """Schema base para assinatura."""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    service_name: Optional[str] = Field(None, min_length=1, max_length=255)
    provider_name: Optional[str] = Field(None, min_length=1, max_length=255)
    subscription_type: SubscriptionType = Field(default=SubscriptionType.OTHER)
    amount: Decimal = Field(..., decimal_places=2, ge=0)
    billing_frequency: BillingFrequency
    start_date: date
    end_date: Optional[date] = None
    next_billing_date: Optional[date] = None
    cancellation_date: Optional[date] = None
    wallet_id: Optional[uuid.UUID] = None
    category_id: Optional[uuid.UUID] = None
    status: SubscriptionStatus = Field(default=SubscriptionStatus.ACTIVE)
    is_active: bool = Field(default=True)

    @model_validator(mode='after')
    def validate_dates(self):
        """Valida que as datas estejam em ordem lógica."""
        if self.end_date and self.start_date:
            if self.end_date < self.start_date:
                raise ValueError('A data de término não pode ser anterior à data de início')
        
        if self.cancellation_date and self.start_date:
            if self.cancellation_date < self.start_date:
                raise ValueError('A data de cancelamento não pode ser anterior à data de início')
        
        if self.next_billing_date and self.start_date:
            if self.next_billing_date < self.start_date:
                raise ValueError('A próxima data de cobrança não pode ser anterior à data de início')
        
        return self


class SubscriptionCreate(SubscriptionBase):
    """Schema para criação de assinatura."""
    pass


class SubscriptionUpdate(BaseModel):
    """Schema para atualização de assinatura."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    service_name: Optional[str] = Field(None, min_length=1, max_length=255)
    provider_name: Optional[str] = Field(None, min_length=1, max_length=255)
    subscription_type: Optional[SubscriptionType] = None
    amount: Optional[Decimal] = Field(None, decimal_places=2, ge=0)
    billing_frequency: Optional[BillingFrequency] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    next_billing_date: Optional[date] = None
    cancellation_date: Optional[date] = None
    wallet_id: Optional[uuid.UUID] = None
    category_id: Optional[uuid.UUID] = None
    status: Optional[SubscriptionStatus] = None
    is_active: Optional[bool] = None

    @model_validator(mode='after')
    def validate_dates(self):
        """Valida que as datas estejam em ordem lógica."""
        if self.end_date and self.start_date:
            if self.end_date < self.start_date:
                raise ValueError('A data de término não pode ser anterior à data de início')
        
        if self.cancellation_date and self.start_date:
            if self.cancellation_date < self.start_date:
                raise ValueError('A data de cancelamento não pode ser anterior à data de início')
        
        if self.next_billing_date and self.start_date:
            if self.next_billing_date < self.start_date:
                raise ValueError('A próxima data de cobrança não pode ser anterior à data de início')
        
        return self


class SubscriptionResponse(SubscriptionBase):
    """Schema de resposta da assinatura."""
    id: uuid.UUID
    user_id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

