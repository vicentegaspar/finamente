"""
Schemas de validação e serialização de subcategoria.
"""
from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from typing import Optional
import uuid
from enum import Enum

from app.schemas.category import CategoryTypeEnum


class SubcategoryBase(BaseModel):
    """Schema base para subcategoria."""
    name: str = Field(..., min_length=1, max_length=255)
    type: CategoryTypeEnum = CategoryTypeEnum.BOTH
    parent_id: uuid.UUID = Field(..., description="ID da categoria pai (obrigatório)")
    icon: Optional[str] = Field(None, max_length=100)
    color: Optional[str] = Field(None, pattern=r"^#[0-9A-Fa-f]{6}$")


class SubcategoryCreate(SubcategoryBase):
    """Schema para criação de subcategoria."""
    pass


class SubcategoryUpdate(BaseModel):
    """Schema para atualização de subcategoria."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    type: Optional[CategoryTypeEnum] = None
    parent_id: Optional[uuid.UUID] = Field(None, description="ID da categoria pai")
    icon: Optional[str] = Field(None, max_length=100)
    color: Optional[str] = Field(None, pattern=r"^#[0-9A-Fa-f]{6}$")


class ParentCategoryInfo(BaseModel):
    """Informações da categoria pai."""
    id: uuid.UUID
    name: str
    type: CategoryTypeEnum
    
    class Config:
        from_attributes = True


class SubcategoryResponse(BaseModel):
    """Schema de resposta da subcategoria."""
    id: uuid.UUID
    name: str
    type: CategoryTypeEnum
    parent_id: uuid.UUID
    parent: Optional[ParentCategoryInfo] = None
    icon: Optional[str] = None
    color: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

