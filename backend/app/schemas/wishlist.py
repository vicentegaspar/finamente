"""
Schemas de validação e serialização de wishlist.
"""
from pydantic import BaseModel, Field, model_validator
from datetime import datetime, date
from typing import Optional
from decimal import Decimal
import uuid

from app.models.wishlist import WishlistPriority, WishlistStatus, WishlistCategory


class WishlistItemBase(BaseModel):
    """Schema base para item da wishlist."""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    target_price: Decimal = Field(..., decimal_places=2, gt=0)
    current_saved_amount: Decimal = Field(default=Decimal("0.00"), decimal_places=2, ge=0)
    priority: WishlistPriority = Field(default=WishlistPriority.MEDIUM)
    category: WishlistCategory = Field(default=WishlistCategory.OTHER)
    status: WishlistStatus = Field(default=WishlistStatus.WISHLIST)
    target_date: Optional[date] = None
    purchase_date: Optional[date] = None
    actual_price: Optional[Decimal] = Field(None, decimal_places=2, ge=0)
    image_url: Optional[str] = Field(None, max_length=500)
    wallet_id: Optional[uuid.UUID] = None

    @model_validator(mode='after')
    def validate_saved_amount_not_exceed_target(self):
        """Valida que o valor salvo não exceda o preço alvo."""
        if self.current_saved_amount > self.target_price:
            raise ValueError('O valor salvo não pode exceder o preço alvo')
        return self


class WishlistItemCreate(WishlistItemBase):
    """Schema para criação de item da wishlist."""
    pass


class WishlistItemUpdate(BaseModel):
    """Schema para atualização de item da wishlist."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    target_price: Optional[Decimal] = Field(None, decimal_places=2, gt=0)
    current_saved_amount: Optional[Decimal] = Field(None, decimal_places=2, ge=0)
    priority: Optional[WishlistPriority] = None
    category: Optional[WishlistCategory] = None
    status: Optional[WishlistStatus] = None
    target_date: Optional[date] = None
    purchase_date: Optional[date] = None
    actual_price: Optional[Decimal] = Field(None, decimal_places=2, ge=0)
    image_url: Optional[str] = Field(None, max_length=500)
    wallet_id: Optional[uuid.UUID] = None

    @model_validator(mode='after')
    def validate_saved_amount_not_exceed_target(self):
        """Valida que o valor salvo não exceda o preço alvo."""
        if self.current_saved_amount is not None and self.target_price is not None:
            if self.current_saved_amount > self.target_price:
                raise ValueError('O valor salvo não pode exceder o preço alvo')
        return self


class WishlistItemResponse(WishlistItemBase):
    """Schema de resposta do item da wishlist."""
    id: uuid.UUID
    user_id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

