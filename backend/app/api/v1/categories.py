"""
Rotas de categorias.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid

from app.database import get_db
from app.schemas.category import CategoryCreate, CategoryUpdate, CategoryResponse
from app.services.category_service import CategoryService
from app.models.category import CategoryType

router = APIRouter()


@router.get("", response_model=List[CategoryResponse])
async def list_categories(
    type_filter: Optional[CategoryType] = Query(None, description="Filtrar por tipo"),
    include_subcategories: bool = Query(True, description="Incluir subcategorias"),
    db: Session = Depends(get_db)
):
    """
    Lista todas as categorias.
    
    Args:
        type_filter: Filtrar por tipo de categoria (opcional)
        include_subcategories: Se True, inclui subcategorias
        db: Sessão do banco de dados
    
    Returns:
        Lista de categorias
    """
    category_service = CategoryService(db)
    categories = category_service.get_all_categories(
        type_filter=type_filter,
        include_subcategories=include_subcategories
    )
    return categories


@router.post("", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
async def create_category(
    category_data: CategoryCreate,
    db: Session = Depends(get_db)
):
    """
    Cria uma nova categoria.
    
    Args:
        category_data: Dados da categoria a ser criada
        db: Sessão do banco de dados
    
    Returns:
        Categoria criada
    """
    category_service = CategoryService(db)
    category = category_service.create_category(category_data)
    return category


@router.get("/{category_id}", response_model=CategoryResponse)
async def get_category(
    category_id: str,
    db: Session = Depends(get_db)
):
    """
    Retorna detalhes de uma categoria específica.
    
    Args:
        category_id: ID da categoria
        db: Sessão do banco de dados
    
    Returns:
        Categoria encontrada
    
    Raises:
        HTTPException: Se a categoria não for encontrada
    """
    category_service = CategoryService(db)
    try:
        category_uuid = uuid.UUID(category_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="ID de categoria inválido"
        )
    
    category = category_service.get_category_by_id(category_uuid)
    
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Categoria não encontrada"
        )
    
    return category


@router.put("/{category_id}", response_model=CategoryResponse)
async def update_category(
    category_id: str,
    category_data: CategoryUpdate,
    db: Session = Depends(get_db)
):
    """
    Atualiza uma categoria.
    
    Args:
        category_id: ID da categoria
        category_data: Dados a serem atualizados
        db: Sessão do banco de dados
    
    Returns:
        Categoria atualizada
    
    Raises:
        HTTPException: Se a categoria não for encontrada
    """
    category_service = CategoryService(db)
    try:
        category_uuid = uuid.UUID(category_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="ID de categoria inválido"
        )
    
    category = category_service.update_category(category_uuid, category_data)
    
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Categoria não encontrada"
        )
    
    return category


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_category(
    category_id: str,
    db: Session = Depends(get_db)
):
    """
    Deleta uma categoria.
    
    Args:
        category_id: ID da categoria
        db: Sessão do banco de dados
    
    Raises:
        HTTPException: Se a categoria não for encontrada
    """
    category_service = CategoryService(db)
    try:
        category_uuid = uuid.UUID(category_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="ID de categoria inválido"
        )
    
    deleted = category_service.delete_category(category_uuid)
    
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Categoria não encontrada"
        )

