"""
Modelo de categoria de transações.
"""
from sqlalchemy import Column, String, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum

from app.database import Base


class CategoryType(str, enum.Enum):
    """Tipo de categoria."""
    INCOME = "income"
    EXPENSE = "expense"
    BOTH = "both"


class Category(Base):
    """
    Modelo de categoria de transações.
    
    Representa uma categoria ou subcategoria de transações financeiras.
    Suporta hierarquia através do campo parent_id.
    """
    __tablename__ = "categories"
    
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )
    name = Column(String(255), nullable=False, index=True)
    type = Column(
        SQLEnum(CategoryType),
        nullable=False,
        default=CategoryType.BOTH
    )
    parent_id = Column(
        UUID(as_uuid=True),
        ForeignKey("categories.id", ondelete="CASCADE"),
        nullable=True,
        index=True
    )
    icon = Column(String(100), nullable=True)
    color = Column(String(7), nullable=True)  # Hex color
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )
    
    # Relacionamentos
    parent = relationship("Category", remote_side=[id], backref="subcategories")

