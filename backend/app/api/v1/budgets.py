"""
Rotas de orçamentos (Budgets).
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid

from app.database import get_db
from app.schemas.budget import (
    BudgetCreate,
    BudgetUpdate,
    BudgetResponse,
    BudgetWithSpentResponse,
    BudgetSummaryResponse
)
from app.services.budget_service import BudgetService
from app.middleware.auth import get_current_user
from app.models.user import User
from app.models.budget import BudgetPeriod, BudgetStatus

router = APIRouter()


@router.get("", response_model=List[BudgetResponse])
async def list_budgets(
    period: Optional[str] = Query(None, description="Filtrar por período"),
    status_filter: Optional[str] = Query(None, description="Filtrar por status"),
    category_id: Optional[uuid.UUID] = Query(None, description="Filtrar por categoria"),
    wallet_id: Optional[uuid.UUID] = Query(None, description="Filtrar por carteira"),
    is_active: Optional[bool] = Query(None, description="Filtrar por ativo/inativo"),
    include_expired: bool = Query(False, description="Incluir orçamentos expirados"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Lista todos os orçamentos do usuário autenticado.
    
    Args:
        period: Período para filtrar (opcional)
        status_filter: Status para filtrar (opcional)
        category_id: Filtrar por categoria (opcional)
        wallet_id: Filtrar por carteira (opcional)
        is_active: Filtrar por ativo/inativo (opcional)
        include_expired: Se True, inclui orçamentos expirados
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Lista de orçamentos do usuário
    """
    budget_service = BudgetService(db)
    
    period_enum = None
    if period:
        try:
            period_enum = BudgetPeriod(period)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Período inválido: {period}"
            )
    
    status_enum = None
    if status_filter:
        try:
            status_enum = BudgetStatus(status_filter)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Status inválido: {status_filter}"
            )
    
    budgets = budget_service.get_user_budgets(
        current_user.id,
        period=period_enum,
        status=status_enum,
        category_id=category_id,
        wallet_id=wallet_id,
        is_active=is_active,
        include_expired=include_expired
    )
    return budgets


@router.post("", response_model=BudgetResponse, status_code=status.HTTP_201_CREATED)
async def create_budget(
    budget_data: BudgetCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Cria um novo orçamento para o usuário autenticado.
    
    Args:
        budget_data: Dados do orçamento a ser criado
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Orçamento criado
    
    Raises:
        HTTPException: Se houver erro de validação
    """
    budget_service = BudgetService(db)
    try:
        budget = budget_service.create_budget(budget_data, current_user.id)
        return budget
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/{budget_id}", response_model=BudgetWithSpentResponse)
async def get_budget(
    budget_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna detalhes de um orçamento específico com valores gastos.
    
    Valida se o orçamento pertence ao usuário autenticado.
    
    Args:
        budget_id: ID do orçamento
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Orçamento encontrado com valores calculados
    
    Raises:
        HTTPException: Se o orçamento não for encontrado ou não pertencer ao usuário
    """
    budget_service = BudgetService(db)
    budget_data = budget_service.get_budget_with_spent(budget_id, current_user.id)
    
    if not budget_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Orçamento não encontrado"
        )
    
    budget = budget_data["budget"]
    return BudgetWithSpentResponse(
        id=budget.id,
        user_id=budget.user_id,
        name=budget.name,
        description=budget.description,
        amount=budget.amount,
        period=budget.period,
        start_date=budget.start_date,
        end_date=budget.end_date,
        alert_threshold=budget.alert_threshold,
        wallet_id=budget.wallet_id,
        category_id=budget.category_id,
        status=budget.status,
        is_active=budget.is_active,
        created_at=budget.created_at,
        updated_at=budget.updated_at,
        spent_amount=budget_data["spent_amount"],
        remaining_amount=budget_data["remaining_amount"],
        percentage_used=budget_data["percentage_used"],
        is_exceeded=budget_data["is_exceeded"],
        should_alert=budget_data["should_alert"]
    )


@router.put("/{budget_id}", response_model=BudgetResponse)
async def update_budget(
    budget_id: uuid.UUID,
    budget_data: BudgetUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Atualiza um orçamento.
    
    Valida se o orçamento pertence ao usuário autenticado.
    
    Args:
        budget_id: ID do orçamento
        budget_data: Dados a serem atualizados
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Orçamento atualizado
    
    Raises:
        HTTPException: Se o orçamento não for encontrado ou não pertencer ao usuário
    """
    budget_service = BudgetService(db)
    try:
        budget = budget_service.update_budget(budget_id, budget_data, current_user.id)
        
        if not budget:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Orçamento não encontrado"
            )
        
        return budget
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.delete("/{budget_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_budget(
    budget_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Deleta um orçamento.
    
    Valida se o orçamento pertence ao usuário autenticado.
    
    Args:
        budget_id: ID do orçamento
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Raises:
        HTTPException: Se o orçamento não for encontrado ou não pertencer ao usuário
    """
    budget_service = BudgetService(db)
    deleted = budget_service.delete_budget(budget_id, current_user.id)
    
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Orçamento não encontrado"
        )


@router.get("/active/list", response_model=List[BudgetResponse])
async def get_active_budgets(
    category_id: Optional[uuid.UUID] = Query(None, description="Filtrar por categoria"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna todos os orçamentos ativos do usuário autenticado.
    
    Args:
        category_id: Filtrar por categoria (opcional)
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Lista de orçamentos ativos
    """
    budget_service = BudgetService(db)
    budgets = budget_service.get_active_budgets(current_user.id, category_id=category_id)
    return budgets


@router.get("/exceeded/list", response_model=List[BudgetResponse])
async def get_exceeded_budgets(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna todos os orçamentos excedidos do usuário autenticado.
    
    Args:
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Lista de orçamentos excedidos
    """
    budget_service = BudgetService(db)
    budgets = budget_service.get_exceeded_budgets(current_user.id)
    return budgets


@router.get("/summary/all", response_model=BudgetSummaryResponse)
async def get_budgets_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna um resumo de todos os orçamentos do usuário autenticado.
    
    Args:
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Resumo dos orçamentos
    """
    budget_service = BudgetService(db)
    summary = budget_service.get_budgets_summary(current_user.id)
    
    # Converter budgets para BudgetWithSpentResponse
    budgets_response = []
    for budget_data in summary["budgets"]:
        budget = budget_data["budget"]
        budgets_response.append(
            BudgetWithSpentResponse(
                id=budget.id,
                user_id=budget.user_id,
                name=budget.name,
                description=budget.description,
                amount=budget.amount,
                period=budget.period,
                start_date=budget.start_date,
                end_date=budget.end_date,
                alert_threshold=budget.alert_threshold,
                wallet_id=budget.wallet_id,
                category_id=budget.category_id,
                status=budget.status,
                is_active=budget.is_active,
                created_at=budget.created_at,
                updated_at=budget.updated_at,
                spent_amount=budget_data["spent_amount"],
                remaining_amount=budget_data["remaining_amount"],
                percentage_used=budget_data["percentage_used"],
                is_exceeded=budget_data["is_exceeded"],
                should_alert=budget_data["should_alert"]
            )
        )
    
    return BudgetSummaryResponse(
        total_budgets=summary["total_budgets"],
        active_budgets=summary["active_budgets"],
        exceeded_budgets=summary["exceeded_budgets"],
        total_budgeted=summary["total_budgeted"],
        total_spent=summary["total_spent"],
        total_remaining=summary["total_remaining"],
        budgets=budgets_response
    )


@router.get("/{budget_id}/spent-amount")
async def get_spent_amount(
    budget_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna o valor gasto em um orçamento.
    
    Args:
        budget_id: ID do orçamento
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Valor gasto
    
    Raises:
        HTTPException: Se o orçamento não for encontrado ou não pertencer ao usuário
    """
    budget_service = BudgetService(db)
    
    # Verificar se o orçamento existe e pertence ao usuário
    budget = budget_service.get_budget_by_id(budget_id, current_user.id)
    if not budget:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Orçamento não encontrado"
        )
    
    spent_amount = budget_service.calculate_spent_amount(budget_id, current_user.id)
    
    return {
        "budget_id": str(budget_id),
        "spent_amount": float(spent_amount),
        "budget_amount": float(budget.amount),
        "remaining_amount": float(budget.calculate_remaining_amount(float(spent_amount))),
        "percentage_used": budget.calculate_percentage_used(float(spent_amount))
    }

