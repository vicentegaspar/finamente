"""
Schemas de validação e serialização de metas de economia.
"""
from pydantic import BaseModel, Field, model_validator
from datetime import datetime, date
from typing import Optional
from decimal import Decimal
import uuid

from app.models.savings import SavingsPriority, SavingsStatus


class SavingsGoalBase(BaseModel):
    """Schema base para meta de economia."""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    target_amount: Decimal = Field(..., decimal_places=2, gt=0)
    current_amount: Decimal = Field(default=Decimal("0.00"), decimal_places=2, ge=0)
    target_date: Optional[date] = None
    priority: SavingsPriority = Field(default=SavingsPriority.MEDIUM)
    status: SavingsStatus = Field(default=SavingsStatus.ACTIVE)
    wallet_id: Optional[uuid.UUID] = None

    @model_validator(mode='after')
    def validate_current_amount_not_exceed_target(self):
        """Valida que o valor atual não exceda o valor alvo."""
        if self.current_amount > self.target_amount:
            raise ValueError('O valor atual não pode exceder o valor alvo')
        return self


class SavingsGoalCreate(SavingsGoalBase):
    """Schema para criação de meta de economia."""
    pass


class SavingsGoalUpdate(BaseModel):
    """Schema para atualização de meta de economia."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    target_amount: Optional[Decimal] = Field(None, decimal_places=2, gt=0)
    current_amount: Optional[Decimal] = Field(None, decimal_places=2, ge=0)
    target_date: Optional[date] = None
    priority: Optional[SavingsPriority] = None
    status: Optional[SavingsStatus] = None
    wallet_id: Optional[uuid.UUID] = None

    @model_validator(mode='after')
    def validate_current_amount_not_exceed_target(self):
        """Valida que o valor atual não exceda o valor alvo."""
        if self.current_amount is not None and self.target_amount is not None:
            if self.current_amount > self.target_amount:
                raise ValueError('O valor atual não pode exceder o valor alvo')
        return self


class SavingsGoalResponse(SavingsGoalBase):
    """Schema de resposta da meta de economia."""
    id: uuid.UUID
    user_id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

