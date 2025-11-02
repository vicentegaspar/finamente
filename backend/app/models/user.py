"""
Modelo de usuário.
"""
from sqlalchemy import Column, String, DateTime, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid

from app.database import Base


class User(Base):
    """
    Modelo de usuário do sistema.
    
    Representa um usuário do sistema com suas credenciais e informações básicas.
    """
    __tablename__ = "users"
    
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )
    email = Column(String(255), unique=True, nullable=False, index=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )
    
    # Relacionamentos
    settings = relationship("UserSettings", backref="user", uselist=False, cascade="all, delete-orphan")


class UserSettings(Base):
    """
    Modelo de configurações do usuário.
    
    Representa as preferências e configurações do usuário.
    """
    __tablename__ = "user_settings"
    
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True
    )
    currency = Column(String(3), nullable=False, default="BRL")
    date_format = Column(String(20), nullable=False, default="DD/MM/YYYY")
    language = Column(String(10), nullable=False, default="pt-BR")
    theme = Column(String(10), nullable=False, default="dark")
    notifications_enabled = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )

