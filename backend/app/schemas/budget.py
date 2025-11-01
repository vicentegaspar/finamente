"""
Schemas de validação e serialização de orçamento (Budget).
"""
from pydantic import BaseModel, Field, model_validator
from datetime import datetime, date
from typing import Optional
from decimal import Decimal
import uuid

from app.models.budget import BudgetPeriod, BudgetStatus


class BudgetBase(BaseModel):
    """Schema base para orçamento."""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    amount: Decimal = Field(..., decimal_places=2, ge=0)
    period: BudgetPeriod = Field(default=BudgetPeriod.MONTHLY)
    start_date: date
    end_date: date
    alert_threshold: Optional[Decimal] = Field(None, decimal_places=2, ge=0, le=100)
    wallet_id: Optional[uuid.UUID] = None
    category_id: Optional[uuid.UUID] = None
    status: BudgetStatus = Field(default=BudgetStatus.ACTIVE)
    is_active: bool = Field(default=True)

    @model_validator(mode='after')
    def validate_dates(self):
        """Valida que a data final seja posterior à data inicial."""
        if self.end_date < self.start_date:
            raise ValueError('A data final deve ser posterior à data inicial')
        return self


class BudgetCreate(BudgetBase):
    """Schema para criação de orçamento."""
    pass


class BudgetUpdate(BaseModel):
    """Schema para atualização de orçamento."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    amount: Optional[Decimal] = Field(None, decimal_places=2, ge=0)
    period: Optional[BudgetPeriod] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    alert_threshold: Optional[Decimal] = Field(None, decimal_places=2, ge=0, le=100)
    wallet_id: Optional[uuid.UUID] = None
    category_id: Optional[uuid.UUID] = None
    status: Optional[BudgetStatus] = None
    is_active: Optional[bool] = None

    @model_validator(mode='after')
    def validate_dates(self):
        """Valida que a data final seja posterior à data inicial."""
        if self.start_date and self.end_date:
            if self.end_date < self.start_date:
                raise ValueError('A data final deve ser posterior à data inicial')
        return self


class BudgetResponse(BudgetBase):
    """Schema de resposta do orçamento."""
    id: uuid.UUID
    user_id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class BudgetWithSpentResponse(BudgetResponse):
    """Schema de resposta do orçamento com valores gastos."""
    spent_amount: Decimal = Field(default=0.00, decimal_places=2, ge=0)
    remaining_amount: Decimal = Field(default=0.00, decimal_places=2)
    percentage_used: float = Field(default=0.0, ge=0, le=100)
    is_exceeded: bool = Field(default=False)
    should_alert: bool = Field(default=False)


class BudgetSummaryResponse(BaseModel):
    """Schema de resumo de orçamentos."""
    total_budgets: int
    active_budgets: int
    exceeded_budgets: int
    total_budgeted: Decimal
    total_spent: Decimal
    total_remaining: Decimal
    budgets: list[BudgetWithSpentResponse]
    
    class Config:
        from_attributes = True

