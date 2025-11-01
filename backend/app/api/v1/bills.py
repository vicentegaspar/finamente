"""
Rotas de contas a pagar (Bills).
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid

from app.database import get_db
from app.schemas.bill import BillCreate, BillUpdate, BillResponse, BillPayRequest
from app.services.bill_service import BillService
from app.middleware.auth import get_current_user
from app.models.user import User
from app.models.bill import BillStatus, BillType

router = APIRouter()


@router.get("", response_model=List[BillResponse])
async def list_bills(
    status_filter: Optional[str] = Query(None, description="Filtrar por status"),
    bill_type: Optional[str] = Query(None, description="Filtrar por tipo"),
    wallet_id: Optional[uuid.UUID] = Query(None, description="Filtrar por carteira"),
    overdue: Optional[bool] = Query(None, description="Filtrar por vencidas"),
    is_active: Optional[bool] = Query(None, description="Filtrar por ativo/inativo"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Lista todas as contas a pagar do usuário autenticado.
    
    Args:
        status_filter: Status para filtrar (opcional)
        bill_type: Tipo de conta para filtrar (opcional)
        wallet_id: Filtrar por carteira (opcional)
        overdue: Filtrar por vencidas (opcional)
        is_active: Filtrar por ativo/inativo (opcional)
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Lista de contas do usuário
    """
    bill_service = BillService(db)
    
    bill_status = None
    if status_filter:
        try:
            bill_status = BillStatus(status_filter)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Status inválido: {status_filter}"
            )
    
    bill_type_enum = None
    if bill_type:
        try:
            bill_type_enum = BillType(bill_type)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Tipo de conta inválido: {bill_type}"
            )
    
    bills = bill_service.get_user_bills(
        current_user.id,
        status=bill_status,
        bill_type=bill_type_enum,
        wallet_id=wallet_id,
        overdue=overdue,
        is_active=is_active
    )
    return bills


@router.post("", response_model=BillResponse, status_code=status.HTTP_201_CREATED)
async def create_bill(
    bill_data: BillCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Cria uma nova conta a pagar para o usuário autenticado.
    
    Args:
        bill_data: Dados da conta a ser criada
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Conta criada
    
    Raises:
        HTTPException: Se houver erro de validação
    """
    bill_service = BillService(db)
    try:
        bill = bill_service.create_bill(bill_data, current_user.id)
        return bill
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/{bill_id}", response_model=BillResponse)
async def get_bill(
    bill_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna detalhes de uma conta específica.
    
    Valida se a conta pertence ao usuário autenticado.
    
    Args:
        bill_id: ID da conta
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Conta encontrada
    
    Raises:
        HTTPException: Se a conta não for encontrada ou não pertencer ao usuário
    """
    bill_service = BillService(db)
    bill = bill_service.get_bill_by_id(bill_id, current_user.id)
    
    if not bill:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conta não encontrada"
        )
    
    return bill


@router.put("/{bill_id}", response_model=BillResponse)
async def update_bill(
    bill_id: uuid.UUID,
    bill_data: BillUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Atualiza uma conta a pagar.
    
    Valida se a conta pertence ao usuário autenticado.
    
    Args:
        bill_id: ID da conta
        bill_data: Dados a serem atualizados
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Conta atualizada
    
    Raises:
        HTTPException: Se a conta não for encontrada ou não pertencer ao usuário
    """
    bill_service = BillService(db)
    try:
        bill = bill_service.update_bill(bill_id, bill_data, current_user.id)
        
        if not bill:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Conta não encontrada"
            )
        
        return bill
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.delete("/{bill_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_bill(
    bill_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Deleta uma conta a pagar.
    
    Valida se a conta pertence ao usuário autenticado.
    
    Args:
        bill_id: ID da conta
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Raises:
        HTTPException: Se a conta não for encontrada ou não pertencer ao usuário
    """
    bill_service = BillService(db)
    deleted = bill_service.delete_bill(bill_id, current_user.id)
    
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conta não encontrada"
        )


@router.post("/{bill_id}/pay", response_model=BillResponse)
async def pay_bill(
    bill_id: uuid.UUID,
    pay_request: BillPayRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Marca uma conta como paga.
    
    Valida se a conta pertence ao usuário autenticado.
    
    Args:
        bill_id: ID da conta
        pay_request: Dados do pagamento
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Conta atualizada
    
    Raises:
        HTTPException: Se a conta não for encontrada ou não pertencer ao usuário
    """
    bill_service = BillService(db)
    bill = bill_service.mark_as_paid(
        bill_id,
        pay_request,
        current_user.id,
        create_transaction=pay_request.create_transaction
    )
    
    if not bill:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conta não encontrada"
        )
    
    return bill


@router.get("/overdue", response_model=List[BillResponse])
async def get_overdue_bills(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna todas as contas vencidas do usuário autenticado.
    
    Args:
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Lista de contas vencidas
    """
    bill_service = BillService(db)
    bills = bill_service.get_overdue_bills(current_user.id)
    return bills


@router.get("/upcoming", response_model=List[BillResponse])
async def get_upcoming_bills(
    days: int = Query(7, ge=1, le=90, description="Número de dias à frente para buscar"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna contas com vencimento nos próximos N dias.
    
    Args:
        days: Número de dias à frente para buscar (padrão: 7, máximo: 90)
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Lista de contas próximas
    """
    bill_service = BillService(db)
    bills = bill_service.get_upcoming_bills(current_user.id, days=days)
    return bills


@router.get("/{bill_id}/remaining-amount")
async def get_remaining_amount(
    bill_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna o valor restante de uma conta.
    
    Args:
        bill_id: ID da conta
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Valor restante
    
    Raises:
        HTTPException: Se a conta não for encontrada ou não pertencer ao usuário
    """
    bill_service = BillService(db)
    
    # Verificar se a conta existe e pertence ao usuário
    bill = bill_service.get_bill_by_id(bill_id, current_user.id)
    if not bill:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conta não encontrada"
        )
    
    remaining_amount = bill_service.calculate_remaining_amount(bill_id)
    
    return {
        "bill_id": str(bill_id),
        "remaining_amount": float(remaining_amount),
        "paid_amount": float(bill.paid_amount),
        "amount": float(bill.amount)
    }

