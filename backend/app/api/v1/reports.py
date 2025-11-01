"""
Rotas de relatórios financeiros.
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import date
import uuid

from app.database import get_db
from app.services.report_service import ReportService
from app.middleware.auth import get_current_user
from app.models.user import User
from app.models.transaction import TransactionType

router = APIRouter()


@router.get("/summary")
async def get_summary(
    wallet_id: Optional[uuid.UUID] = Query(None),
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna resumo geral do dashboard.
    
    Args:
        wallet_id: Filtrar por carteira (opcional)
        start_date: Data inicial (opcional)
        end_date: Data final (opcional)
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Resumo com receitas, despesas, saldo e saldo das carteiras
    """
    report_service = ReportService(db)
    summary = report_service.get_summary(
        current_user.id,
        wallet_id=wallet_id,
        start_date=start_date,
        end_date=end_date
    )
    return summary


@router.get("/evolution")
async def get_evolution(
    wallet_id: Optional[uuid.UUID] = Query(None),
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    group_by: str = Query("month", regex="^(day|week|month|year)$"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna evolução temporal de receitas e despesas.
    
    Args:
        wallet_id: Filtrar por carteira (opcional)
        start_date: Data inicial (opcional)
        end_date: Data final (opcional)
        group_by: Agrupar por 'day', 'week', 'month' ou 'year'
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Lista com evolução temporal
    """
    report_service = ReportService(db)
    evolution = report_service.get_evolution(
        current_user.id,
        wallet_id=wallet_id,
        start_date=start_date,
        end_date=end_date,
        group_by=group_by
    )
    return evolution


@router.get("/category-distribution")
async def get_category_distribution(
    wallet_id: Optional[uuid.UUID] = Query(None),
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    type: Optional[TransactionType] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna distribuição de transações por categoria.
    
    Args:
        wallet_id: Filtrar por carteira (opcional)
        start_date: Data inicial (opcional)
        end_date: Data final (opcional)
        type: Filtrar por tipo de transação (opcional)
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Lista com distribuição por categoria
    """
    report_service = ReportService(db)
    distribution = report_service.get_category_distribution(
        current_user.id,
        wallet_id=wallet_id,
        start_date=start_date,
        end_date=end_date,
        transaction_type=type
    )
    return distribution


@router.get("/upcoming-due")
async def get_upcoming_due(
    wallet_id: Optional[uuid.UUID] = Query(None),
    days: int = Query(7, ge=1, le=30),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna transações com vencimento nos próximos N dias.
    
    Args:
        wallet_id: Filtrar por carteira (opcional)
        days: Número de dias para frente (padrão: 7)
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Lista de transações com vencimento próximo
    """
    report_service = ReportService(db)
    upcoming = report_service.get_upcoming_due(
        current_user.id,
        wallet_id=wallet_id,
        days=days
    )
    return upcoming


@router.get("/overdue")
async def get_overdue(
    wallet_id: Optional[uuid.UUID] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna transações vencidas (não pagas).
    
    Args:
        wallet_id: Filtrar por carteira (opcional)
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Lista de transações vencidas
    """
    report_service = ReportService(db)
    overdue = report_service.get_overdue(
        current_user.id,
        wallet_id=wallet_id
    )
    return overdue

