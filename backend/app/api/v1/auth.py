"""
Rotas de autenticação.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.user import UserCreate, UserLogin, UserResponse, Token
from app.services.auth_service import AuthService
from app.middleware.auth import get_current_user, security
from app.models.user import User

router = APIRouter()


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    """
    Registra um novo usuário no sistema.
    
    Args:
        user_data: Dados do usuário a ser criado
        db: Sessão do banco de dados
    
    Returns:
        Objeto User criado
    
    Raises:
        HTTPException: Se email ou username já existirem
    """
    auth_service = AuthService(db)
    user, error = auth_service.register_user(user_data)
    
    if error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )
    
    return user


@router.post("/login", response_model=Token)
async def login(
    login_data: UserLogin,
    db: Session = Depends(get_db)
):
    """
    Autentica um usuário e retorna tokens JWT.
    
    Args:
        login_data: Dados de login (email ou username + senha)
        db: Sessão do banco de dados
    
    Returns:
        Tokens JWT (access e refresh)
    
    Raises:
        HTTPException: Se as credenciais forem inválidas
    """
    try:
        auth_service = AuthService(db)
        user, error = auth_service.authenticate_user(login_data)
        
        if error:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=error,
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        tokens = auth_service.create_tokens(user)
        return tokens
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro interno do servidor: {str(e)}"
        )


@router.post("/refresh")
async def refresh_token(
    token_data: dict,
    db: Session = Depends(get_db)
):
    """
    Gera um novo access token a partir de um refresh token.
    
    Args:
        token_data: Dicionário com refresh_token
        db: Sessão do banco de dados
    
    Returns:
        Novo access token
    
    Raises:
        HTTPException: Se o refresh token for inválido
    """
    refresh_token = token_data.get("refresh_token")
    if not refresh_token:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="refresh_token é obrigatório"
        )
    
    auth_service = AuthService(db)
    tokens = auth_service.refresh_access_token(refresh_token)
    
    if tokens is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token inválido ou expirado",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return tokens


@router.post("/logout")
async def logout(
    current_user: User = Depends(get_current_user)
):
    """
    Logout do usuário.
    
    Nota: Em uma implementação completa, o refresh token deveria ser
    invalidado em uma blacklist ou banco de dados. Por simplicidade,
    apenas retornamos sucesso aqui.
    
    Args:
        current_user: Usuário autenticado
    
    Returns:
        Mensagem de sucesso
    """
    return {"message": "Logout realizado com sucesso"}


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_user)
):
    """
    Retorna informações do usuário autenticado.
    
    Args:
        current_user: Usuário autenticado
    
    Returns:
        Objeto User com informações do usuário atual
    """
    return current_user

