"""
Rotas de cartões de crédito.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import uuid

from app.database import get_db
from app.schemas.credit_card import CreditCardCreate, CreditCardUpdate, CreditCardResponse
from app.services.credit_card_service import CreditCardService
from app.middleware.auth import get_current_user
from app.models.user import User

router = APIRouter()


@router.get("", response_model=List[CreditCardResponse])
async def list_credit_cards(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Lista todos os cartões de crédito do usuário autenticado.
    
    Args:
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Lista de cartões de crédito do usuário
    """
    credit_card_service = CreditCardService(db)
    credit_cards = credit_card_service.get_user_credit_cards(current_user.id)
    return credit_cards


@router.post("", response_model=CreditCardResponse, status_code=status.HTTP_201_CREATED)
async def create_credit_card(
    credit_card_data: CreditCardCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Cria um novo cartão de crédito para o usuário autenticado.
    
    Args:
        credit_card_data: Dados do cartão a ser criado
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Cartão de crédito criado
    """
    credit_card_service = CreditCardService(db)
    credit_card = credit_card_service.create_credit_card(credit_card_data, current_user.id)
    return credit_card


@router.get("/{credit_card_id}", response_model=CreditCardResponse)
async def get_credit_card(
    credit_card_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna detalhes de um cartão de crédito específico.
    
    Valida se o cartão pertence ao usuário autenticado.
    
    Args:
        credit_card_id: ID do cartão de crédito
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Cartão de crédito encontrado
    
    Raises:
        HTTPException: Se o cartão não for encontrado ou não pertencer ao usuário
    """
    credit_card_service = CreditCardService(db)
    credit_card = credit_card_service.get_credit_card_by_id(credit_card_id, current_user.id)
    
    if not credit_card:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cartão de crédito não encontrado"
        )
    
    return credit_card


@router.put("/{credit_card_id}", response_model=CreditCardResponse)
async def update_credit_card(
    credit_card_id: uuid.UUID,
    credit_card_data: CreditCardUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Atualiza um cartão de crédito.
    
    Valida se o cartão pertence ao usuário autenticado.
    
    Args:
        credit_card_id: ID do cartão de crédito
        credit_card_data: Dados a serem atualizados
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Cartão de crédito atualizado
    
    Raises:
        HTTPException: Se o cartão não for encontrado ou não pertencer ao usuário
    """
    credit_card_service = CreditCardService(db)
    credit_card = credit_card_service.update_credit_card(
        credit_card_id, credit_card_data, current_user.id
    )
    
    if not credit_card:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cartão de crédito não encontrado"
        )
    
    return credit_card


@router.delete("/{credit_card_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_credit_card(
    credit_card_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Deleta um cartão de crédito.
    
    Valida se o cartão pertence ao usuário autenticado.
    
    Args:
        credit_card_id: ID do cartão de crédito
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Raises:
        HTTPException: Se o cartão não for encontrado ou não pertencer ao usuário
    """
    credit_card_service = CreditCardService(db)
    deleted = credit_card_service.delete_credit_card(credit_card_id, current_user.id)
    
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cartão de crédito não encontrado"
        )


@router.get("/{credit_card_id}/available-credit")
async def get_available_credit(
    credit_card_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna o crédito disponível de um cartão.
    
    Crédito disponível = Limite de crédito - Saldo atual
    
    Args:
        credit_card_id: ID do cartão de crédito
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Crédito disponível
    
    Raises:
        HTTPException: Se o cartão não for encontrado ou não pertencer ao usuário
    """
    credit_card_service = CreditCardService(db)
    
    # Verificar se o cartão existe e pertence ao usuário
    credit_card = credit_card_service.get_credit_card_by_id(credit_card_id, current_user.id)
    if not credit_card:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cartão de crédito não encontrado"
        )
    
    available_credit = credit_card_service.calculate_available_credit(credit_card_id)
    
    return {
        "credit_card_id": str(credit_card_id),
        "available_credit": float(available_credit),
        "credit_limit": float(credit_card.credit_limit),
        "current_balance": float(credit_card.current_balance)
    }

