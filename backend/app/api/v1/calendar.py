"""
Rotas de calendário financeiro.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional, Dict
from datetime import date
import uuid

from app.database import get_db
from app.schemas.calendar import (
    CalendarEventCreate,
    CalendarEventUpdate,
    CalendarEventResponse,
    CalendarEventFilter,
    CalendarAggregatedResponse,
)
from app.models.calendar import CalendarEventType, CalendarEventStatus
from app.services.calendar_service import CalendarService
from app.middleware.auth import get_current_user
from app.models.user import User

router = APIRouter()


@router.get("", response_model=List[CalendarEventResponse])
async def list_calendar_events(
    start_date: Optional[date] = Query(None, description="Data inicial para filtrar"),
    end_date: Optional[date] = Query(None, description="Data final para filtrar"),
    event_type: Optional[str] = Query(None, description="Filtrar por tipo de evento"),
    status: Optional[str] = Query(None, description="Filtrar por status"),
    is_reminder: Optional[bool] = Query(None, description="Filtrar por se é lembrete"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Lista eventos do calendário do usuário autenticado.
    
    Args:
        start_date: Data inicial para filtrar (opcional)
        end_date: Data final para filtrar (opcional)
        event_type: Tipo de evento para filtrar (opcional)
        status: Status do evento para filtrar (opcional)
        is_reminder: Filtrar por se é lembrete (opcional)
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Lista de eventos do calendário do usuário
    """
    calendar_service = CalendarService(db)
    
    event_type_enum = None
    if event_type:
        try:
            event_type_enum = CalendarEventType(event_type)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Tipo de evento inválido: {event_type}"
            )
    
    status_enum = None
    if status:
        try:
            status_enum = CalendarEventStatus(status)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Status inválido: {status}"
            )
    
    events = calendar_service.get_events_by_date_range(
        user_id=current_user.id,
        start_date=start_date,
        end_date=end_date,
        event_type=event_type_enum,
        status=status_enum,
        is_reminder=is_reminder
    )
    
    return events


@router.get("/aggregated", response_model=Dict[str, List[CalendarEventResponse]])
async def get_aggregated_events(
    start_date: Optional[date] = Query(None, description="Data inicial para filtrar"),
    end_date: Optional[date] = Query(None, description="Data final para filtrar"),
    event_type: Optional[str] = Query(None, description="Filtrar por tipo de evento"),
    status: Optional[str] = Query(None, description="Filtrar por status"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna eventos agregados por data.
    
    Args:
        start_date: Data inicial para filtrar (opcional)
        end_date: Data final para filtrar (opcional)
        event_type: Tipo de evento para filtrar (opcional)
        status: Status do evento para filtrar (opcional)
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Dicionário com eventos agrupados por data (string ISO format)
    """
    calendar_service = CalendarService(db)
    
    event_type_enum = None
    if event_type:
        try:
            event_type_enum = CalendarEventType(event_type)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Tipo de evento inválido: {event_type}"
            )
    
    status_enum = None
    if status:
        try:
            status_enum = CalendarEventStatus(status)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Status inválido: {status}"
            )
    
    aggregated = calendar_service.get_aggregated_events(
        user_id=current_user.id,
        start_date=start_date,
        end_date=end_date,
        event_type=event_type_enum,
        status=status_enum
    )
    
    # Converter dates para strings para serialização JSON
    result = {}
    for event_date, events in aggregated.items():
        result[str(event_date)] = events
    
    return result


@router.get("/upcoming", response_model=List[CalendarEventResponse])
async def get_upcoming_events(
    days: int = Query(7, ge=1, le=30, description="Número de dias para frente"),
    event_type: Optional[str] = Query(None, description="Filtrar por tipo de evento"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna eventos dos próximos N dias.
    
    Args:
        days: Número de dias para frente (padrão: 7)
        event_type: Tipo de evento para filtrar (opcional)
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Lista de eventos próximos
    """
    calendar_service = CalendarService(db)
    
    event_type_enum = None
    if event_type:
        try:
            event_type_enum = CalendarEventType(event_type)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Tipo de evento inválido: {event_type}"
            )
    
    events = calendar_service.get_upcoming_events(
        user_id=current_user.id,
        days=days,
        event_type=event_type_enum
    )
    
    return events


@router.post("", response_model=CalendarEventResponse, status_code=status.HTTP_201_CREATED)
async def create_calendar_event(
    event_data: CalendarEventCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Cria um novo evento customizado no calendário.
    
    Args:
        event_data: Dados do evento a ser criado
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Evento do calendário criado
    """
    calendar_service = CalendarService(db)
    event = calendar_service.create_custom_event(event_data, current_user.id)
    return event


@router.get("/{event_id}", response_model=CalendarEventResponse)
async def get_calendar_event(
    event_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna detalhes de um evento específico.
    
    Valida se o evento pertence ao usuário autenticado.
    
    Args:
        event_id: ID do evento
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Evento encontrado
    
    Raises:
        HTTPException: Se o evento não for encontrado ou não pertencer ao usuário
    """
    calendar_service = CalendarService(db)
    event = calendar_service.get_event_by_id(event_id, current_user.id)
    
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Evento não encontrado"
        )
    
    return event


@router.put("/{event_id}", response_model=CalendarEventResponse)
async def update_calendar_event(
    event_id: uuid.UUID,
    event_data: CalendarEventUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Atualiza um evento do calendário.
    
    Valida se o evento pertence ao usuário autenticado.
    
    Args:
        event_id: ID do evento
        event_data: Dados a serem atualizados
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Evento atualizado
    
    Raises:
        HTTPException: Se o evento não for encontrado ou não pertencer ao usuário
    """
    calendar_service = CalendarService(db)
    event = calendar_service.update_event(event_id, event_data, current_user.id)
    
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Evento não encontrado"
        )
    
    return event


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_calendar_event(
    event_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Deleta um evento do calendário.
    
    Valida se o evento pertence ao usuário autenticado.
    
    Args:
        event_id: ID do evento
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Raises:
        HTTPException: Se o evento não for encontrado ou não pertencer ao usuário
    """
    calendar_service = CalendarService(db)
    deleted = calendar_service.delete_event(event_id, current_user.id)
    
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Evento não encontrado"
        )


@router.post("/sync", status_code=status.HTTP_200_OK)
async def sync_calendar_events(
    start_date: Optional[date] = Query(None, description="Data inicial para sincronização"),
    end_date: Optional[date] = Query(None, description="Data final para sincronização"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Sincroniza eventos do calendário a partir de transações, dívidas, cartões de crédito e wishlist.
    
    Cria eventos automaticamente baseados em:
    - Transações com data de vencimento e recorrência
    - Dívidas com data de vencimento e frequência de pagamento
    - Cartões de crédito com dia de vencimento
    - Itens da wishlist com data alvo
    
    Args:
        start_date: Data inicial para sincronização (opcional, padrão: hoje)
        end_date: Data final para sincronização (opcional, padrão: 1 ano à frente)
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Número de eventos criados/atualizados
    """
    calendar_service = CalendarService(db)
    events_created = calendar_service.sync_events_from_sources(
        user_id=current_user.id,
        start_date=start_date,
        end_date=end_date
    )
    
    return {
        "message": "Eventos sincronizados com sucesso",
        "events_created": events_created
    }

