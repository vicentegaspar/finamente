"""
Modelo de wishlist (lista de desejos).
"""
from sqlalchemy import Column, String, Text, Date, DateTime, Numeric, Boolean, ForeignKey, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum

from app.database import Base


class WishlistPriority(str, enum.Enum):
    """Prioridade do item da wishlist."""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class WishlistStatus(str, enum.Enum):
    """Status do item da wishlist."""
    WISHLIST = "wishlist"
    SAVED = "saved"
    PURCHASED = "purchased"
    CANCELLED = "cancelled"


class WishlistCategory(str, enum.Enum):
    """Categoria do item da wishlist."""
    ELECTRONICS = "electronics"
    CLOTHING = "clothing"
    TRAVEL = "travel"
    FOOD = "food"
    ENTERTAINMENT = "entertainment"
    HOME = "home"
    HEALTH = "health"
    EDUCATION = "education"
    SPORTS = "sports"
    OTHER = "other"


class WishlistItem(Base):
    """
    Modelo de item da wishlist.
    
    Representa um item desejado pelo usuário com preço alvo e acompanhamento de progresso.
    """
    __tablename__ = "wishlist_items"
    
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    wallet_id = Column(
        UUID(as_uuid=True),
        ForeignKey("wallets.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    target_price = Column(Numeric(15, 2), nullable=False)
    current_saved_amount = Column(Numeric(15, 2), nullable=False, default=0.00)
    priority = Column(
        SQLEnum(WishlistPriority),
        nullable=False,
        default=WishlistPriority.MEDIUM,
        index=True
    )
    category = Column(
        SQLEnum(WishlistCategory),
        nullable=False,
        default=WishlistCategory.OTHER,
        index=True
    )
    status = Column(
        SQLEnum(WishlistStatus),
        nullable=False,
        default=WishlistStatus.WISHLIST,
        index=True
    )
    target_date = Column(Date, nullable=True, index=True)
    purchase_date = Column(Date, nullable=True)
    actual_price = Column(Numeric(15, 2), nullable=True)
    image_url = Column(String(500), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )
    
    # Relacionamentos
    user = relationship("User", backref="wishlist_items")
    wallet = relationship("Wallet", backref="wishlist_items")

