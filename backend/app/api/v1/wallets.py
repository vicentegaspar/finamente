"""
Rotas de carteiras financeiras.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import uuid

from app.database import get_db
from app.schemas.wallet import WalletCreate, WalletUpdate, WalletResponse
from app.services.wallet_service import WalletService
from app.middleware.auth import get_current_user
from app.models.user import User

router = APIRouter()


@router.get("", response_model=List[WalletResponse])
async def list_wallets(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Lista todas as carteiras do usuário autenticado.
    
    Args:
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Lista de carteiras do usuário
    """
    wallet_service = WalletService(db)
    wallets = wallet_service.get_user_wallets(current_user.id)
    return wallets


@router.post("", response_model=WalletResponse, status_code=status.HTTP_201_CREATED)
async def create_wallet(
    wallet_data: WalletCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Cria uma nova carteira para o usuário autenticado.
    
    Args:
        wallet_data: Dados da carteira a ser criada
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Carteira criada
    """
    wallet_service = WalletService(db)
    wallet = wallet_service.create_wallet(wallet_data, current_user.id)
    return wallet


@router.get("/{wallet_id}", response_model=WalletResponse)
async def get_wallet(
    wallet_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna detalhes de uma carteira específica.
    
    Valida se a carteira pertence ao usuário autenticado.
    
    Args:
        wallet_id: ID da carteira
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Carteira encontrada
    
    Raises:
        HTTPException: Se a carteira não for encontrada ou não pertencer ao usuário
    """
    wallet_service = WalletService(db)
    wallet = wallet_service.get_wallet_by_id(wallet_id, current_user.id)
    
    if not wallet:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Carteira não encontrada"
        )
    
    return wallet


@router.put("/{wallet_id}", response_model=WalletResponse)
async def update_wallet(
    wallet_id: uuid.UUID,
    wallet_data: WalletUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Atualiza uma carteira.
    
    Valida se a carteira pertence ao usuário autenticado.
    
    Args:
        wallet_id: ID da carteira
        wallet_data: Dados a serem atualizados
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Carteira atualizada
    
    Raises:
        HTTPException: Se a carteira não for encontrada ou não pertencer ao usuário
    """
    wallet_service = WalletService(db)
    wallet = wallet_service.update_wallet(wallet_id, wallet_data, current_user.id)
    
    if not wallet:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Carteira não encontrada"
        )
    
    return wallet


@router.delete("/{wallet_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_wallet(
    wallet_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Deleta uma carteira.
    
    Valida se a carteira pertence ao usuário autenticado.
    
    Args:
        wallet_id: ID da carteira
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Raises:
        HTTPException: Se a carteira não for encontrada ou não pertencer ao usuário
    """
    wallet_service = WalletService(db)
    deleted = wallet_service.delete_wallet(wallet_id, current_user.id)
    
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Carteira não encontrada"
        )


@router.patch("/{wallet_id}/set-active", response_model=WalletResponse)
async def set_active_wallet(
    wallet_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Define uma carteira como ativa.
    
    Desativa automaticamente as outras carteiras do usuário.
    
    Args:
        wallet_id: ID da carteira a ser ativada
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Carteira ativada
    
    Raises:
        HTTPException: Se a carteira não for encontrada ou não pertencer ao usuário
    """
    wallet_service = WalletService(db)
    wallet = wallet_service.set_active_wallet(wallet_id, current_user.id)
    
    if not wallet:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Carteira não encontrada"
        )
    
    return wallet

