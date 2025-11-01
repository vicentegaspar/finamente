"""
Schemas de validação e serialização de categoria.
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List
import uuid
from enum import Enum


class CategoryTypeEnum(str, Enum):
    """Enum para tipo de categoria."""
    INCOME = "income"
    EXPENSE = "expense"
    BOTH = "both"


class CategoryBase(BaseModel):
    """Schema base para categoria."""
    name: str = Field(..., min_length=1, max_length=255)
    type: CategoryTypeEnum = CategoryTypeEnum.BOTH
    parent_id: Optional[uuid.UUID] = None
    icon: Optional[str] = Field(None, max_length=100)
    color: Optional[str] = Field(None, pattern=r"^#[0-9A-Fa-f]{6}$")


class CategoryCreate(CategoryBase):
    """Schema para criação de categoria."""
    pass


class CategoryUpdate(BaseModel):
    """Schema para atualização de categoria."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    type: Optional[CategoryTypeEnum] = None
    parent_id: Optional[uuid.UUID] = None
    icon: Optional[str] = Field(None, max_length=100)
    color: Optional[str] = Field(None, pattern=r"^#[0-9A-Fa-f]{6}$")


class CategoryResponse(CategoryBase):
    """Schema de resposta da categoria."""
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    subcategories: Optional[List["CategoryResponse"]] = None
    
    class Config:
        from_attributes = True


# Permite referências recursivas
CategoryResponse.model_rebuild()

