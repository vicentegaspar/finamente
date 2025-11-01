"""
Rotas de dívidas.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid

from app.database import get_db
from app.schemas.debt import DebtCreate, DebtUpdate, DebtResponse
from app.services.debt_service import DebtService
from app.middleware.auth import get_current_user
from app.models.user import User
from app.models.debt import DebtStatus

router = APIRouter()


@router.get("", response_model=List[DebtResponse])
async def list_debts(
    status: Optional[str] = Query(None, description="Filtrar por status"),
    is_active: Optional[bool] = Query(None, description="Filtrar por ativo/inativo"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Lista todas as dívidas do usuário autenticado.
    
    Args:
        status: Status para filtrar (opcional)
        is_active: Filtrar por ativo/inativo (opcional)
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Lista de dívidas do usuário
    """
    debt_service = DebtService(db)
    
    debt_status = None
    if status:
        try:
            debt_status = DebtStatus(status)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Status inválido: {status}"
            )
    
    debts = debt_service.get_user_debts(
        current_user.id,
        status=debt_status,
        is_active=is_active
    )
    return debts


@router.post("", response_model=DebtResponse, status_code=status.HTTP_201_CREATED)
async def create_debt(
    debt_data: DebtCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Cria uma nova dívida para o usuário autenticado.
    
    Args:
        debt_data: Dados da dívida a ser criada
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Dívida criada
    """
    debt_service = DebtService(db)
    debt = debt_service.create_debt(debt_data, current_user.id)
    return debt


@router.get("/{debt_id}", response_model=DebtResponse)
async def get_debt(
    debt_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna detalhes de uma dívida específica.
    
    Valida se a dívida pertence ao usuário autenticado.
    
    Args:
        debt_id: ID da dívida
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Dívida encontrada
    
    Raises:
        HTTPException: Se a dívida não for encontrada ou não pertencer ao usuário
    """
    debt_service = DebtService(db)
    debt = debt_service.get_debt_by_id(debt_id, current_user.id)
    
    if not debt:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dívida não encontrada"
        )
    
    return debt


@router.put("/{debt_id}", response_model=DebtResponse)
async def update_debt(
    debt_id: uuid.UUID,
    debt_data: DebtUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Atualiza uma dívida.
    
    Valida se a dívida pertence ao usuário autenticado.
    
    Args:
        debt_id: ID da dívida
        debt_data: Dados a serem atualizados
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Dívida atualizada
    
    Raises:
        HTTPException: Se a dívida não for encontrada ou não pertencer ao usuário
    """
    debt_service = DebtService(db)
    debt = debt_service.update_debt(debt_id, debt_data, current_user.id)
    
    if not debt:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dívida não encontrada"
        )
    
    return debt


@router.delete("/{debt_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_debt(
    debt_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Deleta uma dívida.
    
    Valida se a dívida pertence ao usuário autenticado.
    
    Args:
        debt_id: ID da dívida
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Raises:
        HTTPException: Se a dívida não for encontrada ou não pertencer ao usuário
    """
    debt_service = DebtService(db)
    deleted = debt_service.delete_debt(debt_id, current_user.id)
    
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dívida não encontrada"
        )


@router.get("/{debt_id}/remaining-amount")
async def get_remaining_amount(
    debt_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna o valor restante de uma dívida.
    
    Args:
        debt_id: ID da dívida
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Valor restante
    
    Raises:
        HTTPException: Se a dívida não for encontrada ou não pertencer ao usuário
    """
    debt_service = DebtService(db)
    
    # Verificar se a dívida existe e pertence ao usuário
    debt = debt_service.get_debt_by_id(debt_id, current_user.id)
    if not debt:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dívida não encontrada"
        )
    
    remaining_amount = debt_service.calculate_remaining_amount(debt_id)
    
    return {
        "debt_id": str(debt_id),
        "remaining_amount": float(remaining_amount),
        "current_balance": float(debt.current_balance),
        "total_amount": float(debt.total_amount)
    }


@router.get("/{debt_id}/total-paid")
async def get_total_paid(
    debt_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna o total já pago de uma dívida.
    
    Args:
        debt_id: ID da dívida
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Total pago
    
    Raises:
        HTTPException: Se a dívida não for encontrada ou não pertencer ao usuário
    """
    debt_service = DebtService(db)
    
    # Verificar se a dívida existe e pertence ao usuário
    debt = debt_service.get_debt_by_id(debt_id, current_user.id)
    if not debt:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dívida não encontrada"
        )
    
    total_paid = debt_service.calculate_total_paid(debt_id)
    
    return {
        "debt_id": str(debt_id),
        "total_paid": float(total_paid),
        "current_balance": float(debt.current_balance),
        "total_amount": float(debt.total_amount)
    }


@router.get("/{debt_id}/progress")
async def get_debt_progress(
    debt_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna o progresso de pagamento de uma dívida.
    
    Args:
        debt_id: ID da dívida
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Progresso de pagamento (porcentagem e valores)
    
    Raises:
        HTTPException: Se a dívida não for encontrada ou não pertencer ao usuário
    """
    debt_service = DebtService(db)
    
    # Verificar se a dívida existe e pertence ao usuário
    debt = debt_service.get_debt_by_id(debt_id, current_user.id)
    if not debt:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dívida não encontrada"
        )
    
    progress_percentage = debt_service.calculate_progress_percentage(debt_id)
    total_paid = debt_service.calculate_total_paid(debt_id)
    remaining_amount = debt_service.calculate_remaining_amount(debt_id)
    
    return {
        "debt_id": str(debt_id),
        "progress_percentage": progress_percentage,
        "total_paid": float(total_paid),
        "remaining_amount": float(remaining_amount),
        "total_amount": float(debt.total_amount),
        "current_balance": float(debt.current_balance)
    }

