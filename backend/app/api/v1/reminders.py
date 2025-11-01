"""
Rotas de lembretes (Reminders).
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date
import uuid

from app.database import get_db
from app.schemas.reminder import ReminderCreate, ReminderUpdate, ReminderResponse
from app.services.reminder_service import ReminderService
from app.middleware.auth import get_current_user
from app.models.user import User
from app.models.reminder import ReminderStatus, ReminderType, ReminderPriority

router = APIRouter()


@router.get("", response_model=List[ReminderResponse])
async def list_reminders(
    status_filter: Optional[str] = Query(None, description="Filtrar por status", alias="status"),
    reminder_type: Optional[str] = Query(None, description="Filtrar por tipo"),
    priority: Optional[str] = Query(None, description="Filtrar por prioridade"),
    start_date: Optional[date] = Query(None, description="Data inicial"),
    end_date: Optional[date] = Query(None, description="Data final"),
    is_active: Optional[bool] = Query(None, description="Filtrar por ativo/inativo"),
    is_recurring: Optional[bool] = Query(None, description="Filtrar por recorrente/não recorrente"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Lista todas as lembretes do usuário autenticado.
    
    Args:
        status_filter: Status para filtrar (opcional)
        reminder_type: Tipo de lembrete para filtrar (opcional)
        priority: Prioridade para filtrar (opcional)
        start_date: Data inicial para filtrar (opcional)
        end_date: Data final para filtrar (opcional)
        is_active: Filtrar por ativo/inativo (opcional)
        is_recurring: Filtrar por recorrente/não recorrente (opcional)
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Lista de lembretes do usuário
    """
    reminder_service = ReminderService(db)
    
    reminder_status = None
    if status_filter:
        try:
            reminder_status = ReminderStatus(status_filter)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Status inválido: {status_filter}"
            )
    
    rem_type = None
    if reminder_type:
        try:
            rem_type = ReminderType(reminder_type)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Tipo de lembrete inválido: {reminder_type}"
            )
    
    rem_priority = None
    if priority:
        try:
            rem_priority = ReminderPriority(priority)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Prioridade inválida: {priority}"
            )
    
    reminders = reminder_service.get_user_reminders(
        current_user.id,
        status=reminder_status,
        reminder_type=rem_type,
        priority=rem_priority,
        start_date=start_date,
        end_date=end_date,
        is_active=is_active,
        is_recurring=is_recurring
    )
    return reminders


@router.post("", response_model=ReminderResponse, status_code=status.HTTP_201_CREATED)
async def create_reminder(
    reminder_data: ReminderCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Cria um novo lembrete para o usuário autenticado.
    
    Args:
        reminder_data: Dados do lembrete a ser criado
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Lembrete criado
    
    Raises:
        HTTPException: Se houver erro de validação
    """
    reminder_service = ReminderService(db)
    try:
        reminder = reminder_service.create_reminder(reminder_data, current_user.id)
        return reminder
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/{reminder_id}", response_model=ReminderResponse)
async def get_reminder(
    reminder_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna detalhes de um lembrete específico.
    
    Valida se o lembrete pertence ao usuário autenticado.
    
    Args:
        reminder_id: ID do lembrete
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Lembrete encontrado
    
    Raises:
        HTTPException: Se o lembrete não for encontrado ou não pertencer ao usuário
    """
    reminder_service = ReminderService(db)
    reminder = reminder_service.get_reminder_by_id(reminder_id, current_user.id)
    
    if not reminder:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lembrete não encontrado"
        )
    
    return reminder


@router.put("/{reminder_id}", response_model=ReminderResponse)
async def update_reminder(
    reminder_id: uuid.UUID,
    reminder_data: ReminderUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Atualiza um lembrete.
    
    Valida se o lembrete pertence ao usuário autenticado.
    
    Args:
        reminder_id: ID do lembrete
        reminder_data: Dados a serem atualizados
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Lembrete atualizado
    
    Raises:
        HTTPException: Se o lembrete não for encontrado ou não pertencer ao usuário
    """
    reminder_service = ReminderService(db)
    
    try:
        reminder = reminder_service.update_reminder(
            reminder_id,
            reminder_data,
            current_user.id
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    
    if not reminder:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lembrete não encontrado"
        )
    
    return reminder


@router.delete("/{reminder_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_reminder(
    reminder_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Deleta um lembrete.
    
    Valida se o lembrete pertence ao usuário autenticado.
    
    Args:
        reminder_id: ID do lembrete
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Raises:
        HTTPException: Se o lembrete não for encontrado ou não pertencer ao usuário
    """
    reminder_service = ReminderService(db)
    deleted = reminder_service.delete_reminder(reminder_id, current_user.id)
    
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lembrete não encontrado"
        )


@router.patch("/{reminder_id}/complete", response_model=ReminderResponse)
async def complete_reminder(
    reminder_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Marca um lembrete como completo.
    
    Se for recorrente, cria automaticamente o próximo lembrete.
    
    Args:
        reminder_id: ID do lembrete
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Lembrete atualizado
    
    Raises:
        HTTPException: Se o lembrete não for encontrado ou não pertencer ao usuário
    """
    reminder_service = ReminderService(db)
    reminder = reminder_service.mark_as_completed(reminder_id, current_user.id)
    
    if not reminder:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lembrete não encontrado"
        )
    
    return reminder


@router.patch("/{reminder_id}/dismiss", response_model=ReminderResponse)
async def dismiss_reminder(
    reminder_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Dispensa um lembrete sem completá-lo.
    
    Args:
        reminder_id: ID do lembrete
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Lembrete atualizado
    
    Raises:
        HTTPException: Se o lembrete não for encontrado ou não pertencer ao usuário
    """
    reminder_service = ReminderService(db)
    reminder = reminder_service.dismiss_reminder(reminder_id, current_user.id)
    
    if not reminder:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lembrete não encontrado"
        )
    
    return reminder


@router.get("/upcoming/list")
async def get_upcoming_reminders(
    days: int = Query(7, description="Número de dias à frente", ge=1, le=365),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna lembretes nos próximos N dias.
    
    Args:
        days: Número de dias à frente para buscar (padrão: 7)
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Lista de lembretes próximos
    """
    reminder_service = ReminderService(db)
    reminders = reminder_service.get_upcoming_reminders(current_user.id, days)
    return reminders


@router.get("/overdue/list")
async def get_overdue_reminders(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna todos os lembretes vencidos do usuário.
    
    Args:
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Lista de lembretes vencidos
    """
    reminder_service = ReminderService(db)
    reminders = reminder_service.get_overdue_reminders(current_user.id)
    return reminders

