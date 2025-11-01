"""
Schemas de validação e serialização de carteira.
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from decimal import Decimal
import uuid


class WalletBase(BaseModel):
    """Schema base para carteira."""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=500)
    initial_balance: Decimal = Field(default=Decimal("0.00"), decimal_places=2)
    currency: str = Field(default="BRL", max_length=3)


class WalletCreate(WalletBase):
    """Schema para criação de carteira."""
    pass


class WalletUpdate(BaseModel):
    """Schema para atualização de carteira."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=500)
    initial_balance: Optional[Decimal] = Field(None, decimal_places=2)
    currency: Optional[str] = Field(None, max_length=3)
    is_active: Optional[bool] = None


class WalletResponse(WalletBase):
    """Schema de resposta da carteira."""
    id: uuid.UUID
    user_id: uuid.UUID
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

