"""
Rotas de transações recorrentes.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date
import uuid

from app.database import get_db
from app.schemas.recurring_transaction import (
    RecurringTransactionCreate,
    RecurringTransactionUpdate,
    RecurringTransactionResponse,
    RecurringTransactionOccurrenceResponse,
    RecurringTransactionOccurrence
)
from app.services.recurring_transaction_service import RecurringTransactionService
from app.middleware.auth import get_current_user
from app.models.user import User
from app.models.recurring_transaction import RecurringStatus

router = APIRouter()


@router.get("", response_model=List[RecurringTransactionResponse])
async def list_recurring_transactions(
    status_filter: Optional[str] = Query(None, description="Filtrar por status"),
    wallet_id: Optional[uuid.UUID] = Query(None, description="Filtrar por carteira"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Lista todas as transações recorrentes do usuário autenticado.
    
    Args:
        status_filter: Filtrar por status (active, paused, cancelled)
        wallet_id: Filtrar por carteira (opcional)
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Lista de transações recorrentes do usuário
    """
    recurring_service = RecurringTransactionService(db)
    
    rec_status = None
    if status_filter:
        try:
            rec_status = RecurringStatus(status_filter)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Status inválido: {status_filter}"
            )
    
    recurring_transactions = recurring_service.get_user_recurring_transactions(
        current_user.id,
        status=rec_status,
        wallet_id=wallet_id
    )
    
    return recurring_transactions


@router.post("", response_model=RecurringTransactionResponse, status_code=status.HTTP_201_CREATED)
async def create_recurring_transaction(
    recurring_data: RecurringTransactionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Cria uma nova transação recorrente.
    
    Args:
        recurring_data: Dados da transação recorrente
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Transação recorrente criada
    
    Raises:
        HTTPException: Se a carteira não pertencer ao usuário
    """
    recurring_service = RecurringTransactionService(db)
    
    try:
        recurring = recurring_service.create_recurring_transaction(
            recurring_data,
            current_user.id
        )
        return recurring
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/{recurring_id}", response_model=RecurringTransactionResponse)
async def get_recurring_transaction(
    recurring_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna detalhes de uma transação recorrente específica.
    
    Valida se a transação recorrente pertence ao usuário autenticado.
    
    Args:
        recurring_id: ID da transação recorrente
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Transação recorrente encontrada
    
    Raises:
        HTTPException: Se a transação recorrente não for encontrada
    """
    recurring_service = RecurringTransactionService(db)
    recurring = recurring_service.get_recurring_transaction_by_id(
        recurring_id,
        current_user.id
    )
    
    if not recurring:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transação recorrente não encontrada"
        )
    
    return recurring


@router.put("/{recurring_id}", response_model=RecurringTransactionResponse)
async def update_recurring_transaction(
    recurring_id: uuid.UUID,
    recurring_data: RecurringTransactionUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Atualiza uma transação recorrente.
    
    Valida se a transação recorrente pertence ao usuário autenticado.
    
    Args:
        recurring_id: ID da transação recorrente
        recurring_data: Dados a serem atualizados
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Transação recorrente atualizada
    
    Raises:
        HTTPException: Se a transação recorrente não for encontrada
    """
    recurring_service = RecurringTransactionService(db)
    
    try:
        recurring = recurring_service.update_recurring_transaction(
            recurring_id,
            recurring_data,
            current_user.id
        )
        
        if not recurring:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Transação recorrente não encontrada"
            )
        
        return recurring
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.delete("/{recurring_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_recurring_transaction(
    recurring_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Deleta (cancela) uma transação recorrente.
    
    Valida se a transação recorrente pertence ao usuário autenticado.
    
    Args:
        recurring_id: ID da transação recorrente
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Raises:
        HTTPException: Se a transação recorrente não for encontrada
    """
    recurring_service = RecurringTransactionService(db)
    deleted = recurring_service.delete_recurring_transaction(
        recurring_id,
        current_user.id
    )
    
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transação recorrente não encontrada"
        )


@router.post("/{recurring_id}/pause", response_model=RecurringTransactionResponse)
async def pause_recurring_transaction(
    recurring_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Pausa uma transação recorrente.
    
    Args:
        recurring_id: ID da transação recorrente
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Transação recorrente atualizada
    
    Raises:
        HTTPException: Se a transação recorrente não for encontrada
    """
    recurring_service = RecurringTransactionService(db)
    recurring = recurring_service.pause_recurring_transaction(
        recurring_id,
        current_user.id
    )
    
    if not recurring:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transação recorrente não encontrada"
        )
    
    return recurring


@router.post("/{recurring_id}/resume", response_model=RecurringTransactionResponse)
async def resume_recurring_transaction(
    recurring_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Resume uma transação recorrente pausada.
    
    Args:
        recurring_id: ID da transação recorrente
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Transação recorrente atualizada
    
    Raises:
        HTTPException: Se a transação recorrente não for encontrada
    """
    recurring_service = RecurringTransactionService(db)
    recurring = recurring_service.resume_recurring_transaction(
        recurring_id,
        current_user.id
    )
    
    if not recurring:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transação recorrente não encontrada"
        )
    
    return recurring


@router.get("/{recurring_id}/occurrences", response_model=RecurringTransactionOccurrenceResponse)
async def get_recurring_transaction_occurrences(
    recurring_id: uuid.UUID,
    limit: int = Query(10, ge=1, le=50, description="Número máximo de ocorrências"),
    end_date: Optional[date] = Query(None, description="Data limite para buscar ocorrências"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna lista de próximas ocorrências de uma transação recorrente.
    
    Args:
        recurring_id: ID da transação recorrente
        limit: Número máximo de ocorrências a retornar
        end_date: Data limite para buscar ocorrências (opcional)
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Lista de ocorrências futuras
    
    Raises:
        HTTPException: Se a transação recorrente não for encontrada
    """
    recurring_service = RecurringTransactionService(db)
    
    # Verificar se a transação recorrente existe e pertence ao usuário
    recurring = recurring_service.get_recurring_transaction_by_id(
        recurring_id,
        current_user.id
    )
    if not recurring:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transação recorrente não encontrada"
        )
    
    occurrences = recurring_service.get_upcoming_occurrences(
        recurring_id,
        current_user.id,
        limit=limit,
        end_date=end_date
    )
    
    next_due_date = recurring.next_due_date
    
    return RecurringTransactionOccurrenceResponse(
        recurring_transaction_id=recurring_id,
        occurrences=occurrences,
        total_upcoming=len(occurrences),
        next_due_date=next_due_date
    )


@router.post("/{recurring_id}/generate")
async def generate_recurring_transactions(
    recurring_id: uuid.UUID,
    months_ahead: int = Query(3, ge=1, le=12, description="Número de meses à frente para gerar"),
    force: bool = Query(False, description="Regenerar transações já existentes"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Gera transações a partir de uma transação recorrente.
    
    Args:
        recurring_id: ID da transação recorrente
        months_ahead: Número de meses à frente para gerar transações
        force: Se True, regenera transações já existentes
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Número de transações geradas e lista de IDs das transações criadas
    
    Raises:
        HTTPException: Se a transação recorrente não for encontrada
    """
    recurring_service = RecurringTransactionService(db)
    
    generated_count, generated_transactions = recurring_service.generate_transactions(
        recurring_id,
        current_user.id,
        months_ahead=months_ahead,
        force=force
    )
    
    if generated_count == 0 and recurring_service.get_recurring_transaction_by_id(
        recurring_id, current_user.id
    ) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transação recorrente não encontrada"
        )
    
    return {
        "recurring_transaction_id": recurring_id,
        "generated_count": generated_count,
        "transaction_ids": [str(t.id) for t in generated_transactions]
    }

