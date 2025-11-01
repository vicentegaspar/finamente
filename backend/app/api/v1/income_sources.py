"""
Rotas de fontes de renda.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid

from app.database import get_db
from app.schemas.income_source import IncomeSourceCreate, IncomeSourceUpdate, IncomeSourceResponse
from app.services.income_source_service import IncomeSourceService
from app.middleware.auth import get_current_user
from app.models.user import User
from app.models.income_source import IncomeStatus, IncomeSourceType

router = APIRouter()


@router.get("", response_model=List[IncomeSourceResponse])
async def list_income_sources(
    status_filter: Optional[str] = Query(None, description="Filtrar por status"),
    income_type: Optional[str] = Query(None, description="Filtrar por tipo"),
    is_active: Optional[bool] = Query(None, description="Filtrar por ativo/inativo"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Lista todas as fontes de renda do usuário autenticado.
    
    Args:
        status_filter: Status para filtrar (opcional)
        income_type: Tipo de fonte de renda para filtrar (opcional)
        is_active: Filtrar por ativo/inativo (opcional)
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Lista de fontes de renda do usuário
    """
    income_source_service = IncomeSourceService(db)
    
    income_status = None
    if status_filter:
        try:
            income_status = IncomeStatus(status_filter)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Status inválido: {status_filter}"
            )
    
    income_type_enum = None
    if income_type:
        try:
            income_type_enum = IncomeSourceType(income_type)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Tipo de fonte de renda inválido: {income_type}"
            )
    
    sources = income_source_service.get_user_income_sources(
        current_user.id,
        status=income_status,
        income_type=income_type_enum,
        is_active=is_active
    )
    return sources


@router.post("", response_model=IncomeSourceResponse, status_code=status.HTTP_201_CREATED)
async def create_income_source(
    income_source_data: IncomeSourceCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Cria uma nova fonte de renda para o usuário autenticado.
    
    Args:
        income_source_data: Dados da fonte de renda a ser criada
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Fonte de renda criada
    
    Raises:
        HTTPException: Se houver erro de validação
    """
    income_source_service = IncomeSourceService(db)
    try:
        income_source = income_source_service.create_income_source(
            income_source_data,
            current_user.id
        )
        return income_source
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/{income_source_id}", response_model=IncomeSourceResponse)
async def get_income_source(
    income_source_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna detalhes de uma fonte de renda específica.
    
    Valida se a fonte de renda pertence ao usuário autenticado.
    
    Args:
        income_source_id: ID da fonte de renda
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Fonte de renda encontrada
    
    Raises:
        HTTPException: Se a fonte de renda não for encontrada ou não pertencer ao usuário
    """
    income_source_service = IncomeSourceService(db)
    income_source = income_source_service.get_income_source_by_id(
        income_source_id,
        current_user.id
    )
    
    if not income_source:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Fonte de renda não encontrada"
        )
    
    return income_source


@router.put("/{income_source_id}", response_model=IncomeSourceResponse)
async def update_income_source(
    income_source_id: uuid.UUID,
    income_source_data: IncomeSourceUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Atualiza uma fonte de renda.
    
    Valida se a fonte de renda pertence ao usuário autenticado.
    
    Args:
        income_source_id: ID da fonte de renda
        income_source_data: Dados a serem atualizados
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Fonte de renda atualizada
    
    Raises:
        HTTPException: Se a fonte de renda não for encontrada ou não pertencer ao usuário
    """
    income_source_service = IncomeSourceService(db)
    try:
        income_source = income_source_service.update_income_source(
            income_source_id,
            income_source_data,
            current_user.id
        )
        
        if not income_source:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Fonte de renda não encontrada"
            )
        
        return income_source
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.delete("/{income_source_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_income_source(
    income_source_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Deleta uma fonte de renda.
    
    Valida se a fonte de renda pertence ao usuário autenticado.
    
    Args:
        income_source_id: ID da fonte de renda
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Raises:
        HTTPException: Se a fonte de renda não for encontrada ou não pertencer ao usuário
    """
    income_source_service = IncomeSourceService(db)
    deleted = income_source_service.delete_income_source(
        income_source_id,
        current_user.id
    )
    
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Fonte de renda não encontrada"
        )


@router.get("/total/monthly")
async def get_total_monthly_income(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna a renda mensal total do usuário autenticado.
    
    Calcula a soma de todas as fontes de renda ativas.
    
    Args:
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Renda mensal total
    """
    income_source_service = IncomeSourceService(db)
    total = income_source_service.calculate_total_monthly_income(current_user.id)
    
    return {
        "total_monthly_income": float(total),
        "currency": "BRL"  # TODO: Pegar da carteira do usuário
    }


@router.get("/active", response_model=List[IncomeSourceResponse])
async def get_active_income_sources(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna todas as fontes de renda ativas do usuário autenticado.
    
    Args:
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Lista de fontes de renda ativas
    """
    income_source_service = IncomeSourceService(db)
    sources = income_source_service.get_active_income_sources(current_user.id)
    return sources

