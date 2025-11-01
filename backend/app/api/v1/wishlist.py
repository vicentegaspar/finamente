"""
Rotas de wishlist.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid

from app.database import get_db
from app.schemas.wishlist import WishlistItemCreate, WishlistItemUpdate, WishlistItemResponse
from app.services.wishlist_service import WishlistService
from app.middleware.auth import get_current_user
from app.models.user import User
from app.models.wishlist import WishlistStatus, WishlistPriority, WishlistCategory

router = APIRouter()


@router.get("", response_model=List[WishlistItemResponse])
async def list_wishlist_items(
    status: Optional[str] = Query(None, description="Filtrar por status"),
    priority: Optional[str] = Query(None, description="Filtrar por prioridade"),
    category: Optional[str] = Query(None, description="Filtrar por categoria"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Lista todos os itens da wishlist do usuário autenticado.
    
    Args:
        status: Status para filtrar (opcional)
        priority: Prioridade para filtrar (opcional)
        category: Categoria para filtrar (opcional)
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Lista de itens da wishlist do usuário
    """
    wishlist_service = WishlistService(db)
    
    wishlist_status = None
    if status:
        try:
            wishlist_status = WishlistStatus(status)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Status inválido: {status}"
            )
    
    wishlist_priority = None
    if priority:
        try:
            wishlist_priority = WishlistPriority(priority)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Prioridade inválida: {priority}"
            )
    
    wishlist_category = None
    if category:
        try:
            wishlist_category = WishlistCategory(category)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Categoria inválida: {category}"
            )
    
    items = wishlist_service.get_user_wishlist_items(
        current_user.id,
        status=wishlist_status,
        priority=wishlist_priority,
        category=wishlist_category
    )
    return items


@router.post("", response_model=WishlistItemResponse, status_code=status.HTTP_201_CREATED)
async def create_wishlist_item(
    item_data: WishlistItemCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Cria um novo item da wishlist para o usuário autenticado.
    
    Args:
        item_data: Dados do item a ser criado
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Item da wishlist criado
    """
    wishlist_service = WishlistService(db)
    item = wishlist_service.create_wishlist_item(item_data, current_user.id)
    return item


@router.get("/{item_id}", response_model=WishlistItemResponse)
async def get_wishlist_item(
    item_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna detalhes de um item da wishlist específico.
    
    Valida se o item pertence ao usuário autenticado.
    
    Args:
        item_id: ID do item
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Item da wishlist encontrado
    
    Raises:
        HTTPException: Se o item não for encontrado ou não pertencer ao usuário
    """
    wishlist_service = WishlistService(db)
    item = wishlist_service.get_wishlist_item_by_id(item_id, current_user.id)
    
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item da wishlist não encontrado"
        )
    
    return item


@router.put("/{item_id}", response_model=WishlistItemResponse)
async def update_wishlist_item(
    item_id: uuid.UUID,
    item_data: WishlistItemUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Atualiza um item da wishlist.
    
    Valida se o item pertence ao usuário autenticado.
    
    Args:
        item_id: ID do item
        item_data: Dados a serem atualizados
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Item da wishlist atualizado
    
    Raises:
        HTTPException: Se o item não for encontrado ou não pertencer ao usuário
    """
    wishlist_service = WishlistService(db)
    item = wishlist_service.update_wishlist_item(item_id, item_data, current_user.id)
    
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item da wishlist não encontrado"
        )
    
    return item


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_wishlist_item(
    item_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Deleta um item da wishlist.
    
    Valida se o item pertence ao usuário autenticado.
    
    Args:
        item_id: ID do item
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Raises:
        HTTPException: Se o item não for encontrado ou não pertencer ao usuário
    """
    wishlist_service = WishlistService(db)
    deleted = wishlist_service.delete_wishlist_item(item_id, current_user.id)
    
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item da wishlist não encontrado"
        )


@router.get("/{item_id}/progress")
async def get_wishlist_progress(
    item_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna o progresso de economia de um item da wishlist.
    
    Args:
        item_id: ID do item
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Progresso de economia (porcentagem e valores)
    
    Raises:
        HTTPException: Se o item não for encontrado ou não pertencer ao usuário
    """
    wishlist_service = WishlistService(db)
    
    # Verificar se o item existe e pertence ao usuário
    item = wishlist_service.get_wishlist_item_by_id(item_id, current_user.id)
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item da wishlist não encontrado"
        )
    
    progress_percentage = wishlist_service.calculate_progress_percentage(item_id)
    remaining_amount = wishlist_service.calculate_remaining_amount(item_id)
    
    return {
        "item_id": str(item_id),
        "progress_percentage": progress_percentage,
        "current_saved_amount": float(item.current_saved_amount),
        "remaining_amount": float(remaining_amount),
        "target_price": float(item.target_price)
    }


@router.get("/{item_id}/remaining")
async def get_remaining_amount(
    item_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retorna o valor restante que precisa ser economizado.
    
    Args:
        item_id: ID do item
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Valor restante
    
    Raises:
        HTTPException: Se o item não for encontrado ou não pertencer ao usuário
    """
    wishlist_service = WishlistService(db)
    
    # Verificar se o item existe e pertence ao usuário
    item = wishlist_service.get_wishlist_item_by_id(item_id, current_user.id)
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item da wishlist não encontrado"
        )
    
    remaining_amount = wishlist_service.calculate_remaining_amount(item_id)
    
    return {
        "item_id": str(item_id),
        "remaining_amount": float(remaining_amount),
        "current_saved_amount": float(item.current_saved_amount),
        "target_price": float(item.target_price)
    }

