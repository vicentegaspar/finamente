"""
Rotas de transações financeiras.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date
import uuid

from app.database import get_db
from app.schemas.transaction import (
    TransactionCreate,
    TransactionUpdate,
    TransactionResponse,
    TransactionFilter,
)
from app.services.transaction_service import TransactionService
from app.middleware.auth import get_current_user
from app.models.user import User

router = APIRouter()


@router.get("", response_model=List[TransactionResponse])
async def list_transactions(
    wallet_id: Optional[uuid.UUID] = Query(None),
    type: Optional[str] = Query(None),
    category_id: Optional[uuid.UUID] = Query(None),
    status: Optional[str] = Query(None),
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Lista transações do usuário com filtros opcionais.
    
    Args:
        wallet_id: Filtrar por carteira
        type: Filtrar por tipo (income/expense)
        category_id: Filtrar por categoria
        status: Filtrar por status
        start_date: Data inicial
        end_date: Data final
        skip: Número de registros para pular
        limit: Número máximo de registros
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Lista de transações
    """
    transaction_service = TransactionService(db)
    
    filters = TransactionFilter(
        wallet_id=wallet_id,
        type=type,
        category_id=category_id,
        status=status,
        start_date=start_date,
        end_date=end_date,
    )
    
    transactions, total = transaction_service.get_user_transactions(
        current_user.id,
        filters=filters,
        skip=skip,
        limit=limit
    )
    
    return transactions


@router.post("", response_model=TransactionResponse, status_code=status.HTTP_201_CREATED)
async def create_transaction(
    transaction_data: TransactionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Cria uma nova transação.
    
    Args:
        transaction_data: Dados da transação
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Transação criada
    
    Raises:
        HTTPException: Se a carteira não pertencer ao usuário
    """
    transaction_service = TransactionService(db)
    
    try:
        transaction = transaction_service.create_transaction(
            transaction_data,
            current_user.id
        )
        return transaction
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/{transaction_id}", response_model=TransactionResponse)
async def get_transaction(
    transaction_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna detalhes de uma transação específica.
    
    Args:
        transaction_id: ID da transação
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Transação encontrada
    
    Raises:
        HTTPException: Se a transação não for encontrada
    """
    transaction_service = TransactionService(db)
    transaction = transaction_service.get_transaction_by_id(
        transaction_id,
        current_user.id
    )
    
    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transação não encontrada"
        )
    
    return transaction


@router.put("/{transaction_id}", response_model=TransactionResponse)
async def update_transaction(
    transaction_id: uuid.UUID,
    transaction_data: TransactionUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Atualiza uma transação.
    
    Args:
        transaction_id: ID da transação
        transaction_data: Dados a serem atualizados
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Transação atualizada
    
    Raises:
        HTTPException: Se a transação não for encontrada
    """
    transaction_service = TransactionService(db)
    transaction = transaction_service.update_transaction(
        transaction_id,
        transaction_data,
        current_user.id
    )
    
    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transação não encontrada"
        )
    
    return transaction


@router.delete("/{transaction_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_transaction(
    transaction_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Deleta uma transação.
    
    Args:
        transaction_id: ID da transação
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Raises:
        HTTPException: Se a transação não for encontrada
    """
    transaction_service = TransactionService(db)
    deleted = transaction_service.delete_transaction(
        transaction_id,
        current_user.id
    )
    
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transação não encontrada"
        )


@router.patch("/{transaction_id}/mark-paid", response_model=TransactionResponse)
async def mark_transaction_paid(
    transaction_id: uuid.UUID,
    paid_date: Optional[date] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Marca uma transação como paga.
    
    Args:
        transaction_id: ID da transação
        paid_date: Data de pagamento (opcional)
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Transação atualizada
    
    Raises:
        HTTPException: Se a transação não for encontrada
    """
    transaction_service = TransactionService(db)
    transaction = transaction_service.mark_as_paid(
        transaction_id,
        current_user.id,
        paid_date
    )
    
    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transação não encontrada"
        )
    
    return transaction

