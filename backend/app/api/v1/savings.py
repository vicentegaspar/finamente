"""
Rotas de metas de economia.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid

from app.database import get_db
from app.schemas.savings import SavingsGoalCreate, SavingsGoalUpdate, SavingsGoalResponse
from app.services.savings_service import SavingsService
from app.middleware.auth import get_current_user
from app.models.user import User
from app.models.savings import SavingsStatus, SavingsPriority

router = APIRouter()


@router.get("", response_model=List[SavingsGoalResponse])
async def list_savings_goals(
    status_filter: Optional[str] = Query(None, description="Filtrar por status"),
    priority: Optional[str] = Query(None, description="Filtrar por prioridade"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Lista todas as metas de economia do usuário autenticado.
    
    Args:
        status_filter: Status para filtrar (opcional)
        priority: Prioridade para filtrar (opcional)
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Lista de metas de economia do usuário
    """
    savings_service = SavingsService(db)
    
    savings_status = None
    if status_filter:
        try:
            savings_status = SavingsStatus(status_filter)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Status inválido: {status_filter}"
            )
    
    savings_priority = None
    if priority:
        try:
            savings_priority = SavingsPriority(priority)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Prioridade inválida: {priority}"
            )
    
    goals = savings_service.get_user_savings_goals(
        current_user.id,
        status=savings_status,
        priority=savings_priority
    )
    return goals


@router.post("", response_model=SavingsGoalResponse, status_code=status.HTTP_201_CREATED)
async def create_savings_goal(
    goal_data: SavingsGoalCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Cria uma nova meta de economia para o usuário autenticado.
    
    Args:
        goal_data: Dados da meta a ser criada
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Meta de economia criada
    """
    savings_service = SavingsService(db)
    goal = savings_service.create_savings_goal(goal_data, current_user.id)
    return goal


@router.get("/{goal_id}", response_model=SavingsGoalResponse)
async def get_savings_goal(
    goal_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna detalhes de uma meta de economia específica.
    
    Valida se a meta pertence ao usuário autenticado.
    
    Args:
        goal_id: ID da meta
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Meta de economia encontrada
    
    Raises:
        HTTPException: Se a meta não for encontrada ou não pertencer ao usuário
    """
    savings_service = SavingsService(db)
    goal = savings_service.get_savings_goal_by_id(goal_id, current_user.id)
    
    if not goal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meta de economia não encontrada"
        )
    
    return goal


@router.put("/{goal_id}", response_model=SavingsGoalResponse)
async def update_savings_goal(
    goal_id: uuid.UUID,
    goal_data: SavingsGoalUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Atualiza uma meta de economia.
    
    Valida se a meta pertence ao usuário autenticado.
    
    Args:
        goal_id: ID da meta
        goal_data: Dados a serem atualizados
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Meta de economia atualizada
    
    Raises:
        HTTPException: Se a meta não for encontrada ou não pertencer ao usuário
    """
    savings_service = SavingsService(db)
    goal = savings_service.update_savings_goal(goal_id, goal_data, current_user.id)
    
    if not goal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meta de economia não encontrada"
        )
    
    return goal


@router.delete("/{goal_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_savings_goal(
    goal_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Deleta uma meta de economia.
    
    Valida se a meta pertence ao usuário autenticado.
    
    Args:
        goal_id: ID da meta
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Raises:
        HTTPException: Se a meta não for encontrada ou não pertencer ao usuário
    """
    savings_service = SavingsService(db)
    deleted = savings_service.delete_savings_goal(goal_id, current_user.id)
    
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meta de economia não encontrada"
        )


@router.get("/{goal_id}/progress")
async def get_savings_progress(
    goal_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna o progresso de economia de uma meta.
    
    Args:
        goal_id: ID da meta
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Progresso de economia (porcentagem e valores)
    
    Raises:
        HTTPException: Se a meta não for encontrada ou não pertencer ao usuário
    """
    savings_service = SavingsService(db)
    
    # Verificar se a meta existe e pertence ao usuário
    goal = savings_service.get_savings_goal_by_id(goal_id, current_user.id)
    if not goal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meta de economia não encontrada"
        )
    
    progress_percentage = savings_service.calculate_progress_percentage(goal_id)
    remaining_amount = savings_service.calculate_remaining_amount(goal_id)
    
    return {
        "goal_id": str(goal_id),
        "progress_percentage": progress_percentage,
        "current_amount": float(goal.current_amount),
        "remaining_amount": float(remaining_amount),
        "target_amount": float(goal.target_amount)
    }


@router.get("/{goal_id}/remaining")
async def get_remaining_amount(
    goal_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna o valor restante que precisa ser economizado.
    
    Args:
        goal_id: ID da meta
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Valor restante
    
    Raises:
        HTTPException: Se a meta não for encontrada ou não pertencer ao usuário
    """
    savings_service = SavingsService(db)
    
    # Verificar se a meta existe e pertence ao usuário
    goal = savings_service.get_savings_goal_by_id(goal_id, current_user.id)
    if not goal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meta de economia não encontrada"
        )
    
    remaining_amount = savings_service.calculate_remaining_amount(goal_id)
    
    return {
        "goal_id": str(goal_id),
        "remaining_amount": float(remaining_amount),
        "current_amount": float(goal.current_amount),
        "target_amount": float(goal.target_amount)
    }

