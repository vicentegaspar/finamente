"""
Serviço de usuários.

Responsável pela lógica de negócio relacionada a usuários,
incluindo atualização de perfil, alteração de senha e gerenciamento de configurações.
"""
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import Optional, Tuple
import uuid

from app.models.user import User, UserSettings
from app.schemas.user import (
    UserUpdate,
    PasswordChange,
    UserSettingsUpdate,
    UserSettingsResponse
)
from app.utils.security import (
    get_password_hash,
    verify_password,
)


class UserService:
    """
    Serviço para gerenciamento de usuários.
    
    Responsabilidades:
    - Atualizar perfil do usuário (email/username)
    - Alterar senha do usuário
    - Gerenciar configurações do usuário
    """
    
    def __init__(self, db: Session):
        """
        Inicializa o serviço com uma sessão do banco de dados.
        
        Args:
            db: Sessão do SQLAlchemy
        """
        self.db = db
    
    def update_profile(
        self,
        user: User,
        profile_data: UserUpdate
    ) -> Tuple[Optional[User], Optional[str]]:
        """
        Atualiza o perfil do usuário (email e/ou username).
        
        Args:
            user: Objeto User a ser atualizado
            profile_data: Dados para atualização
        
        Returns:
            Tuple (objeto User atualizado, mensagem de erro se houver)
        """
        # Verificar se email já existe (se está sendo alterado)
        if profile_data.email and profile_data.email != user.email:
            existing_user = self.db.query(User).filter(
                User.email == profile_data.email
            ).first()
            if existing_user:
                return None, "Email já cadastrado"
            user.email = profile_data.email
        
        # Verificar se username já existe (se está sendo alterado)
        if profile_data.username and profile_data.username != user.username:
            existing_user = self.db.query(User).filter(
                User.username == profile_data.username
            ).first()
            if existing_user:
                return None, "Nome de usuário já cadastrado"
            user.username = profile_data.username
        
        try:
            self.db.commit()
            self.db.refresh(user)
            return user, None
        except IntegrityError:
            self.db.rollback()
            return None, "Erro ao atualizar perfil. Email ou username já cadastrado."
    
    def change_password(
        self,
        user: User,
        password_data: PasswordChange
    ) -> Tuple[bool, Optional[str]]:
        """
        Altera a senha do usuário.
        
        Args:
            user: Objeto User
            password_data: Dados de alteração de senha (senha atual e nova)
        
        Returns:
            Tuple (True se sucesso, mensagem de erro se houver)
        """
        # Verificar senha atual
        if not verify_password(password_data.current_password, user.hashed_password):
            return False, "Senha atual incorreta"
        
        # Atualizar senha
        user.hashed_password = get_password_hash(password_data.new_password)
        
        try:
            self.db.commit()
            return True, None
        except Exception as e:
            self.db.rollback()
            return False, f"Erro ao alterar senha: {str(e)}"
    
    def get_settings(self, user: User) -> Optional[UserSettings]:
        """
        Retorna as configurações do usuário, criando se não existirem.
        
        Args:
            user: Objeto User
        
        Returns:
            Objeto UserSettings
        """
        settings = self.db.query(UserSettings).filter(
            UserSettings.user_id == user.id
        ).first()
        
        # Criar configurações padrão se não existirem
        if not settings:
            settings = UserSettings(
                user_id=user.id,
                currency="BRL",
                date_format="DD/MM/YYYY",
                language="pt-BR",
                theme="dark",
                notifications_enabled=True
            )
            self.db.add(settings)
            self.db.commit()
            self.db.refresh(settings)
        
        return settings
    
    def update_settings(
        self,
        user: User,
        settings_data: UserSettingsUpdate
    ) -> Tuple[Optional[UserSettings], Optional[str]]:
        """
        Atualiza as configurações do usuário.
        
        Args:
            user: Objeto User
            settings_data: Dados para atualização das configurações
        
        Returns:
            Tuple (objeto UserSettings atualizado, mensagem de erro se houver)
        """
        # Buscar ou criar configurações
        settings = self.get_settings(user)
        
        # Atualizar apenas campos fornecidos
        update_data = settings_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(settings, field, value)
        
        try:
            self.db.commit()
            self.db.refresh(settings)
            return settings, None
        except Exception as e:
            self.db.rollback()
            return None, f"Erro ao atualizar configurações: {str(e)}"

