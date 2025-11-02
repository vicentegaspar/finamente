"""
Rotas de usuários.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.user import (
    UserUpdate,
    PasswordChange,
    UserSettingsUpdate,
    UserSettingsResponse,
    UserResponse
)
from app.services.user_service import UserService
from app.middleware.auth import get_current_user
from app.models.user import User

router = APIRouter()


@router.get("/me/settings", response_model=UserSettingsResponse)
async def get_user_settings(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna as configurações do usuário autenticado.
    
    Args:
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Configurações do usuário
    """
    user_service = UserService(db)
    settings = user_service.get_settings(current_user)
    
    if not settings:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Configurações não encontradas"
        )
    
    return settings


@router.put("/me/settings", response_model=UserSettingsResponse)
async def update_user_settings(
    settings_data: UserSettingsUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Atualiza as configurações do usuário autenticado.
    
    Args:
        settings_data: Dados para atualização das configurações
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Configurações atualizadas
    
    Raises:
        HTTPException: Se houver erro ao atualizar
    """
    user_service = UserService(db)
    settings, error = user_service.update_settings(current_user, settings_data)
    
    if error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )
    
    return settings


@router.put("/me/profile", response_model=UserResponse)
async def update_user_profile(
    profile_data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Atualiza o perfil do usuário autenticado (email e/ou username).
    
    Args:
        profile_data: Dados para atualização do perfil
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Usuário atualizado
    
    Raises:
        HTTPException: Se email ou username já existirem
    """
    # Verificar se pelo menos um campo foi fornecido
    if not profile_data.email and not profile_data.username:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Pelo menos um campo (email ou username) deve ser fornecido"
        )
    
    user_service = UserService(db)
    user, error = user_service.update_profile(current_user, profile_data)
    
    if error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )
    
    return user


@router.put("/me/password", status_code=status.HTTP_200_OK)
async def change_user_password(
    password_data: PasswordChange,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Altera a senha do usuário autenticado.
    
    Args:
        password_data: Dados para alteração de senha (senha atual e nova)
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Mensagem de sucesso
    
    Raises:
        HTTPException: Se a senha atual estiver incorreta ou houver erro
    """
    user_service = UserService(db)
    success, error = user_service.change_password(current_user, password_data)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )
    
    return {"message": "Senha alterada com sucesso"}

