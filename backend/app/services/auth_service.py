"""
Serviço de autenticação.

Responsável pela lógica de negócio relacionada a autenticação,
incluindo registro, login, validação de credenciais e geração de tokens JWT.
"""
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import Optional
import uuid

from app.models.user import User
from app.schemas.user import UserCreate, UserLogin
from app.utils.security import (
    get_password_hash,
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token,
)


class AuthService:
    """
    Serviço para gerenciamento de autenticação.
    
    Responsabilidades:
    - Criar novos usuários
    - Validar credenciais de login
    - Gerar tokens JWT (access e refresh)
    - Validar tokens
    """
    
    def __init__(self, db: Session):
        """
        Inicializa o serviço com uma sessão do banco de dados.
        
        Args:
            db: Sessão do SQLAlchemy
        """
        self.db = db
    
    def register_user(self, user_data: UserCreate) -> tuple[Optional[User], Optional[str]]:
        """
        Registra um novo usuário no sistema.
        
        Valida se o email e username são únicos antes de criar.
        
        Args:
            user_data: Dados do usuário a ser criado
        
        Returns:
            Tuple (objeto User criado, mensagem de erro se houver)
        
        Raises:
            ValueError: Se email ou username já existirem
        """
        # Verificar se email já existe
        existing_user = self.db.query(User).filter(User.email == user_data.email).first()
        if existing_user:
            return None, "Email já cadastrado"
        
        # Verificar se username já existe
        existing_user = self.db.query(User).filter(User.username == user_data.username).first()
        if existing_user:
            return None, "Nome de usuário já cadastrado"
        
        # Criar novo usuário
        hashed_password = get_password_hash(user_data.password)
        new_user = User(
            email=user_data.email,
            username=user_data.username,
            hashed_password=hashed_password
        )
        
        try:
            self.db.add(new_user)
            self.db.commit()
            self.db.refresh(new_user)
            return new_user, None
        except IntegrityError:
            self.db.rollback()
            return None, "Erro ao criar usuário. Email ou username já cadastrado."
    
    def authenticate_user(self, login_data: UserLogin) -> tuple[Optional[User], Optional[str]]:
        """
        Autentica um usuário com email/username e senha.
        
        Args:
            login_data: Dados de login (email ou username + senha)
        
        Returns:
            Tuple (objeto User se autenticado, mensagem de erro se houver)
        """
        # Buscar usuário por email ou username
        user = None
        if login_data.email:
            user = self.db.query(User).filter(User.email == login_data.email).first()
        elif login_data.username:
            user = self.db.query(User).filter(User.username == login_data.username).first()
        
        if not user:
            return None, "Credenciais inválidas"
        
        # Verificar senha
        if not verify_password(login_data.password, user.hashed_password):
            return None, "Credenciais inválidas"
        
        return user, None
    
    def create_tokens(self, user: User) -> dict:
        """
        Cria tokens JWT (access e refresh) para um usuário.
        
        Args:
            user: Objeto User
        
        Returns:
            Dicionário com access_token, refresh_token e token_type
        """
        token_data = {
            "sub": str(user.id),
            "email": user.email,
        }
        
        access_token = create_access_token(token_data)
        refresh_token = create_refresh_token(token_data)
        
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer"
        }
    
    def refresh_access_token(self, refresh_token: str) -> Optional[dict]:
        """
        Gera um novo access token a partir de um refresh token válido.
        
        Args:
            refresh_token: Refresh token JWT
        
        Returns:
            Dicionário com novo access_token ou None se refresh token inválido
        """
        payload = decode_token(refresh_token)
        if payload is None or payload.get("type") != "refresh":
            return None
        
        user_id = payload.get("sub")
        email = payload.get("email")
        
        if not user_id or not email:
            return None
        
        # Verificar se usuário ainda existe
        user = self.db.query(User).filter(User.id == uuid.UUID(user_id)).first()
        if not user:
            return None
        
        # Gerar novo access token
        token_data = {
            "sub": str(user.id),
            "email": user.email,
        }
        access_token = create_access_token(token_data)
        
        return {
            "access_token": access_token,
            "token_type": "bearer"
        }
    
    def get_user_by_id(self, user_id: uuid.UUID) -> Optional[User]:
        """
        Busca um usuário pelo ID.
        
        Args:
            user_id: UUID do usuário
        
        Returns:
            Objeto User ou None se não encontrado
        """
        return self.db.query(User).filter(User.id == user_id).first()

