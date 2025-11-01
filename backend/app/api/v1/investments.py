"""
Rotas de investimentos.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid

from app.database import get_db
from app.schemas.investment import (
    InvestmentCreate,
    InvestmentUpdate,
    InvestmentResponse,
    InvestmentPerformanceResponse
)
from app.services.investment_service import InvestmentService
from app.middleware.auth import get_current_user
from app.models.user import User
from app.models.investment import Investment, InvestmentType, InvestmentStatus
from decimal import Decimal

router = APIRouter()


@router.get("", response_model=List[InvestmentResponse])
async def list_investments(
    investment_type: Optional[str] = Query(None, description="Filtrar por tipo"),
    status_filter: Optional[str] = Query(None, description="Filtrar por status"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Lista todos os investimentos do usuário autenticado.
    
    Args:
        investment_type: Tipo para filtrar (opcional)
        status_filter: Status para filtrar (opcional)
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Lista de investimentos do usuário
    """
    investment_service = InvestmentService(db)
    
    inv_type = None
    if investment_type:
        try:
            inv_type = InvestmentType(investment_type)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Tipo de investimento inválido: {investment_type}"
            )
    
    inv_status = None
    if status_filter:
        try:
            inv_status = InvestmentStatus(status_filter)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Status inválido: {status_filter}"
            )
    
    investments = investment_service.get_user_investments(
        current_user.id,
        investment_type=inv_type,
        status=inv_status
    )
    # Convert investments to response format with computed properties
    result = []
    for inv in investments:
        response_data = InvestmentResponse.model_validate(inv).model_dump()
        response_data.update({
            'total_purchase_value': Decimal(str(inv.total_purchase_value)),
            'current_value': Decimal(str(inv.current_value)),
            'total_return': Decimal(str(inv.total_return)),
            'return_percentage': float(inv.return_percentage)
        })
        result.append(InvestmentResponse(**response_data))
    return result


@router.post("", response_model=InvestmentResponse, status_code=status.HTTP_201_CREATED)
async def create_investment(
    investment_data: InvestmentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Cria um novo investimento para o usuário autenticado.
    
    Args:
        investment_data: Dados do investimento a ser criado
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Investimento criado
    """
    investment_service = InvestmentService(db)
    investment = investment_service.create_investment(investment_data, current_user.id)
    # Build response with computed properties
    response_data = InvestmentResponse.model_validate(investment).model_dump()
    response_data.update({
        'total_purchase_value': Decimal(str(investment.total_purchase_value)),
        'current_value': Decimal(str(investment.current_value)),
        'total_return': Decimal(str(investment.total_return)),
        'return_percentage': float(investment.return_percentage)
    })
    return InvestmentResponse(**response_data)


@router.get("/{investment_id}", response_model=InvestmentResponse)
async def get_investment(
    investment_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna detalhes de um investimento específico.
    
    Valida se o investimento pertence ao usuário autenticado.
    
    Args:
        investment_id: ID do investimento
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Investimento encontrado
    
    Raises:
        HTTPException: Se o investimento não for encontrado ou não pertencer ao usuário
    """
    investment_service = InvestmentService(db)
    investment = investment_service.get_investment_by_id(investment_id, current_user.id)
    
    if not investment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Investimento não encontrado"
        )
    
    # Build response with computed properties
    response_data = InvestmentResponse.model_validate(investment).model_dump()
    response_data.update({
        'total_purchase_value': Decimal(str(investment.total_purchase_value)),
        'current_value': Decimal(str(investment.current_value)),
        'total_return': Decimal(str(investment.total_return)),
        'return_percentage': float(investment.return_percentage)
    })
    return InvestmentResponse(**response_data)


@router.put("/{investment_id}", response_model=InvestmentResponse)
async def update_investment(
    investment_id: uuid.UUID,
    investment_data: InvestmentUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Atualiza um investimento.
    
    Valida se o investimento pertence ao usuário autenticado.
    
    Args:
        investment_id: ID do investimento
        investment_data: Dados a serem atualizados
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Investimento atualizado
    
    Raises:
        HTTPException: Se o investimento não for encontrado ou não pertencer ao usuário
    """
    investment_service = InvestmentService(db)
    investment = investment_service.update_investment(
        investment_id,
        investment_data,
        current_user.id
    )
    
    if not investment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Investimento não encontrado"
        )
    
    # Build response with computed properties
    response_data = InvestmentResponse.model_validate(investment).model_dump()
    response_data.update({
        'total_purchase_value': Decimal(str(investment.total_purchase_value)),
        'current_value': Decimal(str(investment.current_value)),
        'total_return': Decimal(str(investment.total_return)),
        'return_percentage': float(investment.return_percentage)
    })
    return InvestmentResponse(**response_data)


@router.delete("/{investment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_investment(
    investment_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Deleta um investimento.
    
    Valida se o investimento pertence ao usuário autenticado.
    
    Args:
        investment_id: ID do investimento
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Raises:
        HTTPException: Se o investimento não for encontrado ou não pertencer ao usuário
    """
    investment_service = InvestmentService(db)
    deleted = investment_service.delete_investment(investment_id, current_user.id)
    
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Investimento não encontrado"
        )


@router.get("/{investment_id}/performance", response_model=InvestmentPerformanceResponse)
async def get_investment_performance(
    investment_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna métricas de performance de um investimento.
    
    Args:
        investment_id: ID do investimento
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Métricas de performance do investimento
    
    Raises:
        HTTPException: Se o investimento não for encontrado ou não pertencer ao usuário
    """
    investment_service = InvestmentService(db)
    
    # Verificar se o investimento existe e pertence ao usuário
    investment = investment_service.get_investment_by_id(investment_id, current_user.id)
    if not investment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Investimento não encontrado"
        )
    
    total_return = investment_service.calculate_total_return(investment_id)
    return_percentage = investment_service.calculate_return_percentage(investment_id)
    current_value = investment_service.calculate_current_value(investment_id)
    
    from decimal import Decimal
    
    return {
        "investment_id": investment_id,
        "total_purchase_value": Decimal(str(investment.total_purchase_value)),
        "current_value": current_value,
        "total_return": total_return,
        "return_percentage": return_percentage,
        "current_price": investment.current_price,
        "purchase_price": investment.purchase_price,
        "quantity": investment.quantity
    }

