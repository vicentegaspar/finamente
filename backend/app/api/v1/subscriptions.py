"""
Rotas de assinaturas (Subscriptions).
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid

from app.database import get_db
from app.schemas.subscription import SubscriptionCreate, SubscriptionUpdate, SubscriptionResponse
from app.services.subscription_service import SubscriptionService
from app.middleware.auth import get_current_user
from app.models.user import User
from app.models.subscription import SubscriptionStatus, SubscriptionType, BillingFrequency

router = APIRouter()


@router.get("", response_model=List[SubscriptionResponse])
async def list_subscriptions(
    status_filter: Optional[str] = Query(None, description="Filtrar por status", alias="status"),
    subscription_type: Optional[str] = Query(None, description="Filtrar por tipo"),
    billing_frequency: Optional[str] = Query(None, description="Filtrar por frequência de cobrança"),
    wallet_id: Optional[uuid.UUID] = Query(None, description="Filtrar por carteira"),
    is_active: Optional[bool] = Query(None, description="Filtrar por ativo/inativo"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Lista todas as assinaturas do usuário autenticado.
    
    Args:
        status_filter: Status para filtrar (opcional)
        subscription_type: Tipo de assinatura para filtrar (opcional)
        billing_frequency: Frequência de cobrança para filtrar (opcional)
        wallet_id: Filtrar por carteira (opcional)
        is_active: Filtrar por ativo/inativo (opcional)
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Lista de assinaturas do usuário
    """
    subscription_service = SubscriptionService(db)
    
    sub_status = None
    if status_filter:
        try:
            sub_status = SubscriptionStatus(status_filter)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Status inválido: {status_filter}"
            )
    
    sub_type = None
    if subscription_type:
        try:
            sub_type = SubscriptionType(subscription_type)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Tipo de assinatura inválido: {subscription_type}"
            )
    
    billing_freq = None
    if billing_frequency:
        try:
            billing_freq = BillingFrequency(billing_frequency)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Frequência de cobrança inválida: {billing_frequency}"
            )
    
    subscriptions = subscription_service.get_user_subscriptions(
        current_user.id,
        status=sub_status,
        subscription_type=sub_type,
        billing_frequency=billing_freq,
        wallet_id=wallet_id,
        is_active=is_active
    )
    return subscriptions


@router.post("", response_model=SubscriptionResponse, status_code=status.HTTP_201_CREATED)
async def create_subscription(
    subscription_data: SubscriptionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Cria uma nova assinatura para o usuário autenticado.
    
    Args:
        subscription_data: Dados da assinatura a ser criada
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Assinatura criada
    
    Raises:
        HTTPException: Se houver erro de validação
    """
    subscription_service = SubscriptionService(db)
    try:
        subscription = subscription_service.create_subscription(subscription_data, current_user.id)
        return subscription
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/{subscription_id}", response_model=SubscriptionResponse)
async def get_subscription(
    subscription_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna detalhes de uma assinatura específica.
    
    Valida se a assinatura pertence ao usuário autenticado.
    
    Args:
        subscription_id: ID da assinatura
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Assinatura encontrada
    
    Raises:
        HTTPException: Se a assinatura não for encontrada ou não pertencer ao usuário
    """
    subscription_service = SubscriptionService(db)
    subscription = subscription_service.get_subscription_by_id(subscription_id, current_user.id)
    
    if not subscription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assinatura não encontrada"
        )
    
    return subscription


@router.put("/{subscription_id}", response_model=SubscriptionResponse)
async def update_subscription(
    subscription_id: uuid.UUID,
    subscription_data: SubscriptionUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Atualiza uma assinatura.
    
    Valida se a assinatura pertence ao usuário autenticado.
    
    Args:
        subscription_id: ID da assinatura
        subscription_data: Dados a serem atualizados
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Assinatura atualizada
    
    Raises:
        HTTPException: Se a assinatura não for encontrada ou não pertencer ao usuário
    """
    subscription_service = SubscriptionService(db)
    
    try:
        subscription = subscription_service.update_subscription(
            subscription_id,
            subscription_data,
            current_user.id
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    
    if not subscription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assinatura não encontrada"
        )
    
    return subscription


@router.delete("/{subscription_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_subscription(
    subscription_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Deleta uma assinatura.
    
    Valida se a assinatura pertence ao usuário autenticado.
    
    Args:
        subscription_id: ID da assinatura
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Raises:
        HTTPException: Se a assinatura não for encontrada ou não pertencer ao usuário
    """
    subscription_service = SubscriptionService(db)
    deleted = subscription_service.delete_subscription(subscription_id, current_user.id)
    
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assinatura não encontrada"
        )


@router.get("/upcoming/billings")
async def get_upcoming_billings(
    days: int = Query(30, description="Número de dias à frente", ge=1, le=365),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna assinaturas com cobrança nos próximos N dias.
    
    Args:
        days: Número de dias à frente para buscar (padrão: 30)
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Lista de assinaturas com cobranças próximas
    """
    subscription_service = SubscriptionService(db)
    subscriptions = subscription_service.get_upcoming_billings(current_user.id, days)
    return subscriptions


@router.get("/total-cost")
async def get_total_cost(
    period: str = Query("monthly", description="Período: monthly ou annual"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna o custo total mensal ou anual de todas as assinaturas ativas.
    
    Args:
        period: "monthly" ou "annual" (padrão: "monthly")
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Custo total no período especificado
    
    Raises:
        HTTPException: Se o período for inválido
    """
    if period not in ["monthly", "annual"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Período deve ser 'monthly' ou 'annual'"
        )
    
    subscription_service = SubscriptionService(db)
    total_cost = subscription_service.get_active_total_cost(current_user.id, period)
    
    return {
        "user_id": str(current_user.id),
        "period": period,
        "total_cost": float(total_cost),
        "currency": "BRL"  # Pode ser configurável no futuro
    }

