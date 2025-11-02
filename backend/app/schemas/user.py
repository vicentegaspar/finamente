"""
Schemas de validação e serialização de usuário.
"""
from pydantic import BaseModel, EmailStr, field_validator, model_validator
from datetime import datetime
from typing import Optional
import uuid
import re


class UserBase(BaseModel):
    """Schema base para usuário."""
    email: EmailStr
    username: str


class UserCreate(UserBase):
    """Schema para criação de usuário."""
    password: str
    
    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        """
        Valida se a senha atende aos requisitos:
        - Mínimo 8 caracteres
        - Pelo menos uma letra
        - Pelo menos um número
        """
        if len(v) < 8:
            raise ValueError("A senha deve ter no mínimo 8 caracteres")
        if not re.search(r"[A-Za-z]", v):
            raise ValueError("A senha deve conter pelo menos uma letra")
        if not re.search(r"\d", v):
            raise ValueError("A senha deve conter pelo menos um número")
        return v
    
    @field_validator("username")
    @classmethod
    def validate_username(cls, v: str) -> str:
        """Valida o nome de usuário."""
        if len(v) < 3:
            raise ValueError("O nome de usuário deve ter no mínimo 3 caracteres")
        if not re.match(r"^[a-zA-Z0-9_]+$", v):
            raise ValueError("O nome de usuário pode conter apenas letras, números e underscore")
        return v


class UserLogin(BaseModel):
    """Schema para login."""
    email: Optional[EmailStr] = None
    username: Optional[str] = None
    password: str
    
    @model_validator(mode="after")
    def validate_login_fields(self):
        """Valida que pelo menos email ou username seja fornecido."""
        if self.email is None and self.username is None:
            raise ValueError("Email ou nome de usuário deve ser fornecido")
        return self


class UserResponse(UserBase):
    """Schema de resposta do usuário."""
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class Token(BaseModel):
    """Schema de token JWT."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Schema de dados do token."""
    user_id: Optional[uuid.UUID] = None
    email: Optional[str] = None


class UserSettingsBase(BaseModel):
    """Schema base para configurações do usuário."""
    currency: Optional[str] = "BRL"
    date_format: Optional[str] = "DD/MM/YYYY"
    language: Optional[str] = "pt-BR"
    theme: Optional[str] = "dark"
    notifications_enabled: Optional[bool] = True


class UserSettingsUpdate(BaseModel):
    """Schema para atualização de configurações do usuário."""
    currency: Optional[str] = None
    date_format: Optional[str] = None
    language: Optional[str] = None
    theme: Optional[str] = None
    notifications_enabled: Optional[bool] = None


class UserSettingsResponse(UserSettingsBase):
    """Schema de resposta das configurações do usuário."""
    id: uuid.UUID
    user_id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class UserUpdate(BaseModel):
    """Schema para atualização de perfil do usuário."""
    email: Optional[EmailStr] = None
    username: Optional[str] = None
    
    @field_validator("username")
    @classmethod
    def validate_username(cls, v: Optional[str]) -> Optional[str]:
        """Valida o nome de usuário."""
        if v is not None:
            if len(v) < 3:
                raise ValueError("O nome de usuário deve ter no mínimo 3 caracteres")
            if not re.match(r"^[a-zA-Z0-9_]+$", v):
                raise ValueError("O nome de usuário pode conter apenas letras, números e underscore")
        return v


class PasswordChange(BaseModel):
    """Schema para alteração de senha."""
    current_password: str
    new_password: str
    
    @field_validator("new_password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        """
        Valida se a nova senha atende aos requisitos:
        - Mínimo 8 caracteres
        - Pelo menos uma letra
        - Pelo menos um número
        """
        if len(v) < 8:
            raise ValueError("A senha deve ter no mínimo 8 caracteres")
        if not re.search(r"[A-Za-z]", v):
            raise ValueError("A senha deve conter pelo menos uma letra")
        if not re.search(r"\d", v):
            raise ValueError("A senha deve conter pelo menos um número")
        return v

