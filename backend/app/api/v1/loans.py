"""
Rotas de empréstimos.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid

from app.database import get_db
from app.schemas.loan import LoanCreate, LoanUpdate, LoanResponse
from app.services.loan_service import LoanService
from app.middleware.auth import get_current_user
from app.models.user import User
from app.models.loan import LoanStatus, LoanDirection

router = APIRouter()


@router.get("", response_model=List[LoanResponse])
async def list_loans(
    direction: Optional[str] = Query(None, description="Filtrar por direção (given/received)"),
    status_filter: Optional[str] = Query(None, description="Filtrar por status", alias="status"),
    is_active: Optional[bool] = Query(None, description="Filtrar por ativo/inativo"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Lista todos os empréstimos do usuário autenticado.
    
    Args:
        direction: Direção para filtrar (opcional)
        status_filter: Status para filtrar (opcional)
        is_active: Filtrar por ativo/inativo (opcional)
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Lista de empréstimos do usuário
    """
    loan_service = LoanService(db)
    
    loan_direction = None
    if direction:
        try:
            loan_direction = LoanDirection(direction)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Direção inválida: {direction}"
            )
    
    loan_status = None
    if status_filter:
        try:
            loan_status = LoanStatus(status_filter)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Status inválido: {status_filter}"
            )
    
    loans = loan_service.get_user_loans(
        current_user.id,
        direction=loan_direction,
        status=loan_status,
        is_active=is_active
    )
    return loans


@router.post("", response_model=LoanResponse, status_code=status.HTTP_201_CREATED)
async def create_loan(
    loan_data: LoanCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Cria um novo empréstimo para o usuário autenticado.
    
    Args:
        loan_data: Dados do empréstimo a ser criado
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Empréstimo criado
    """
    loan_service = LoanService(db)
    loan = loan_service.create_loan(loan_data, current_user.id)
    return loan


@router.get("/{loan_id}", response_model=LoanResponse)
async def get_loan(
    loan_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna detalhes de um empréstimo específico.
    
    Valida se o empréstimo pertence ao usuário autenticado.
    
    Args:
        loan_id: ID do empréstimo
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Empréstimo encontrado
    
    Raises:
        HTTPException: Se o empréstimo não for encontrado ou não pertencer ao usuário
    """
    loan_service = LoanService(db)
    loan = loan_service.get_loan_by_id(loan_id, current_user.id)
    
    if not loan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Empréstimo não encontrado"
        )
    
    return loan


@router.put("/{loan_id}", response_model=LoanResponse)
async def update_loan(
    loan_id: uuid.UUID,
    loan_data: LoanUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Atualiza um empréstimo.
    
    Valida se o empréstimo pertence ao usuário autenticado.
    
    Args:
        loan_id: ID do empréstimo
        loan_data: Dados a serem atualizados
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Empréstimo atualizado
    
    Raises:
        HTTPException: Se o empréstimo não for encontrado ou não pertencer ao usuário
    """
    loan_service = LoanService(db)
    loan = loan_service.update_loan(loan_id, loan_data, current_user.id)
    
    if not loan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Empréstimo não encontrado"
        )
    
    return loan


@router.delete("/{loan_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_loan(
    loan_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Deleta um empréstimo.
    
    Valida se o empréstimo pertence ao usuário autenticado.
    
    Args:
        loan_id: ID do empréstimo
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Raises:
        HTTPException: Se o empréstimo não for encontrado ou não pertencer ao usuário
    """
    loan_service = LoanService(db)
    deleted = loan_service.delete_loan(loan_id, current_user.id)
    
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Empréstimo não encontrado"
        )


@router.get("/{loan_id}/remaining-amount")
async def get_remaining_amount(
    loan_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna o valor restante de um empréstimo.
    
    Args:
        loan_id: ID do empréstimo
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Valor restante
    
    Raises:
        HTTPException: Se o empréstimo não for encontrado ou não pertencer ao usuário
    """
    loan_service = LoanService(db)
    
    # Verificar se o empréstimo existe e pertence ao usuário
    loan = loan_service.get_loan_by_id(loan_id, current_user.id)
    if not loan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Empréstimo não encontrado"
        )
    
    remaining_amount = loan_service.calculate_remaining_amount(loan_id)
    
    return {
        "loan_id": str(loan_id),
        "remaining_amount": float(remaining_amount),
        "current_balance": float(loan.current_balance),
        "total_amount": float(loan.total_amount)
    }


@router.get("/{loan_id}/total-paid")
async def get_total_paid(
    loan_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna o total já pago/recebido de um empréstimo.
    
    Args:
        loan_id: ID do empréstimo
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Total pago/recebido
    
    Raises:
        HTTPException: Se o empréstimo não for encontrado ou não pertencer ao usuário
    """
    loan_service = LoanService(db)
    
    # Verificar se o empréstimo existe e pertence ao usuário
    loan = loan_service.get_loan_by_id(loan_id, current_user.id)
    if not loan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Empréstimo não encontrado"
        )
    
    total_paid = loan_service.calculate_total_paid(loan_id)
    
    return {
        "loan_id": str(loan_id),
        "total_paid": float(total_paid),
        "current_balance": float(loan.current_balance),
        "total_amount": float(loan.total_amount)
    }


@router.get("/{loan_id}/progress")
async def get_loan_progress(
    loan_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna o progresso de pagamento/recebimento de um empréstimo.
    
    Args:
        loan_id: ID do empréstimo
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Progresso de pagamento/recebimento (porcentagem e valores)
    
    Raises:
        HTTPException: Se o empréstimo não for encontrado ou não pertencer ao usuário
    """
    loan_service = LoanService(db)
    
    # Verificar se o empréstimo existe e pertence ao usuário
    loan = loan_service.get_loan_by_id(loan_id, current_user.id)
    if not loan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Empréstimo não encontrado"
        )
    
    progress_percentage = loan_service.calculate_progress_percentage(loan_id)
    total_paid = loan_service.calculate_total_paid(loan_id)
    remaining_amount = loan_service.calculate_remaining_amount(loan_id)
    
    return {
        "loan_id": str(loan_id),
        "progress_percentage": progress_percentage,
        "total_paid": float(total_paid),
        "remaining_amount": float(remaining_amount),
        "total_amount": float(loan.total_amount),
        "current_balance": float(loan.current_balance)
    }

