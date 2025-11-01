"""
Modelo de metas de economia (cofrinhos).
"""
from sqlalchemy import Column, String, Text, Date, DateTime, Numeric, Boolean, ForeignKey, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
import enum

from app.database import Base


class SavingsStatus(str, enum.Enum):
    """Status da meta de economia."""
    ACTIVE = "active"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    PAUSED = "paused"


class SavingsPriority(str, enum.Enum):
    """Prioridade da meta de economia."""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class SavingsGoal(Base):
    """
    Modelo de meta de economia (cofrinho).
    
    Representa uma meta de economia com valor alvo e acompanhamento de progresso.
    """
    __tablename__ = "savings_goals"
    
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
    target_amount = Column(Numeric(15, 2), nullable=False)
    current_amount = Column(Numeric(15, 2), nullable=False, default=0.00)
    target_date = Column(Date, nullable=True, index=True)
    status = Column(
        SQLEnum(SavingsStatus),
        nullable=False,
        default=SavingsStatus.ACTIVE,
        index=True
    )
    priority = Column(
        SQLEnum(SavingsPriority),
        nullable=False,
        default=SavingsPriority.MEDIUM,
        index=True
    )
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )
    
    # Relacionamentos
    user = relationship("User", backref="savings_goals")
    wallet = relationship("Wallet", backref="savings_goals")

