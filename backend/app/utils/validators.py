"""
Validadores utilitários.
"""
import re
from typing import Optional


def validate_password_strength(password: str) -> tuple[bool, Optional[str]]:
    """
    Valida a força da senha.
    
    Args:
        password: Senha a ser validada
    
    Returns:
        Tuple (é_válida, mensagem_erro)
    """
    if len(password) < 8:
        return False, "A senha deve ter no mínimo 8 caracteres"
    if not re.search(r"[A-Za-z]", password):
        return False, "A senha deve conter pelo menos uma letra"
    if not re.search(r"\d", password):
        return False, "A senha deve conter pelo menos um número"
    return True, None


def validate_email(email: str) -> bool:
    """
    Valida formato de email básico.
    
    Args:
        email: Email a ser validado
    
    Returns:
        True se válido, False caso contrário
    """
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, email))


def validate_username(username: str) -> tuple[bool, Optional[str]]:
    """
    Valida formato de nome de usuário.
    
    Args:
        username: Nome de usuário a ser validado
    
    Returns:
        Tuple (é_válido, mensagem_erro)
    """
    if len(username) < 3:
        return False, "O nome de usuário deve ter no mínimo 3 caracteres"
    if len(username) > 100:
        return False, "O nome de usuário deve ter no máximo 100 caracteres"
    if not re.match(r"^[a-zA-Z0-9_]+$", username):
        return False, "O nome de usuário pode conter apenas letras, números e underscore"
    return True, None

