"""
Schemas de validação e serialização de investimentos.
"""
from pydantic import BaseModel, Field
from datetime import datetime, date
from typing import Optional
from decimal import Decimal
import uuid

from app.models.investment import InvestmentType, InvestmentStatus


class InvestmentBase(BaseModel):
    """Schema base para investimento."""
    name: str = Field(..., min_length=1, max_length=255)
    symbol: Optional[str] = Field(None, max_length=50)
    investment_type: InvestmentType
    purchase_date: date
    purchase_price: Decimal = Field(..., decimal_places=6, gt=0)
    quantity: Decimal = Field(..., decimal_places=6, gt=0)
    current_price: Optional[Decimal] = Field(None, decimal_places=6, ge=0)
    currency: str = Field(default="BRL", max_length=10)
    broker_platform: Optional[str] = Field(None, max_length=255)
    status: InvestmentStatus = Field(default=InvestmentStatus.ACTIVE)
    notes: Optional[str] = None
    dividend_yield: Optional[Decimal] = Field(None, decimal_places=2, ge=0, le=100)
    wallet_id: Optional[uuid.UUID] = None


class InvestmentCreate(InvestmentBase):
    """Schema para criação de investimento."""
    pass


class InvestmentUpdate(BaseModel):
    """Schema para atualização de investimento."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    symbol: Optional[str] = Field(None, max_length=50)
    investment_type: Optional[InvestmentType] = None
    purchase_date: Optional[date] = None
    purchase_price: Optional[Decimal] = Field(None, decimal_places=6, gt=0)
    quantity: Optional[Decimal] = Field(None, decimal_places=6, gt=0)
    current_price: Optional[Decimal] = Field(None, decimal_places=6, ge=0)
    currency: Optional[str] = Field(None, max_length=10)
    broker_platform: Optional[str] = Field(None, max_length=255)
    status: Optional[InvestmentStatus] = None
    notes: Optional[str] = None
    dividend_yield: Optional[Decimal] = Field(None, decimal_places=2, ge=0, le=100)
    wallet_id: Optional[uuid.UUID] = None


class InvestmentResponse(InvestmentBase):
    """Schema de resposta do investimento."""
    id: uuid.UUID
    user_id: uuid.UUID
    total_purchase_value: Decimal
    current_value: Decimal
    total_return: Decimal
    return_percentage: float
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class InvestmentPerformanceResponse(BaseModel):
    """Schema de resposta para performance do investimento."""
    investment_id: uuid.UUID
    total_purchase_value: Decimal
    current_value: Decimal
    total_return: Decimal
    return_percentage: float
    current_price: Optional[Decimal]
    purchase_price: Decimal
    quantity: Decimal
    
    class Config:
        from_attributes = True

