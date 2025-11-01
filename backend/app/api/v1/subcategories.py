"""
Rotas de subcategorias.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid

from app.database import get_db
from app.schemas.subcategory import SubcategoryCreate, SubcategoryUpdate, SubcategoryResponse
from app.services.subcategory_service import SubcategoryService
from app.models.category import CategoryType

router = APIRouter()


@router.get("", response_model=List[SubcategoryResponse])
async def list_subcategories(
    parent_id: Optional[str] = Query(None, description="Filtrar por categoria pai"),
    type_filter: Optional[CategoryType] = Query(None, description="Filtrar por tipo"),
    db: Session = Depends(get_db)
):
    """
    Lista todas as subcategorias.
    
    Args:
        parent_id: Filtrar por ID da categoria pai (opcional)
        type_filter: Filtrar por tipo de categoria (opcional)
        db: Sessão do banco de dados
    
    Returns:
        Lista de subcategorias
    """
    subcategory_service = SubcategoryService(db)
    
    parent_uuid = None
    if parent_id:
        try:
            parent_uuid = uuid.UUID(parent_id)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="ID da categoria pai inválido"
            )
    
    subcategories = subcategory_service.get_all_subcategories(
        parent_id=parent_uuid,
        type_filter=type_filter
    )
    return subcategories


@router.post("", response_model=SubcategoryResponse, status_code=status.HTTP_201_CREATED)
async def create_subcategory(
    subcategory_data: SubcategoryCreate,
    db: Session = Depends(get_db)
):
    """
    Cria uma nova subcategoria.
    
    Args:
        subcategory_data: Dados da subcategoria a ser criada
        db: Sessão do banco de dados
    
    Returns:
        Subcategoria criada
    
    Raises:
        HTTPException: Se a categoria pai não for válida
    """
    subcategory_service = SubcategoryService(db)
    
    try:
        subcategory = subcategory_service.create_subcategory(subcategory_data)
        return subcategory
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/{subcategory_id}", response_model=SubcategoryResponse)
async def get_subcategory(
    subcategory_id: str,
    db: Session = Depends(get_db)
):
    """
    Retorna detalhes de uma subcategoria específica.
    
    Args:
        subcategory_id: ID da subcategoria
        db: Sessão do banco de dados
    
    Returns:
        Subcategoria encontrada
    
    Raises:
        HTTPException: Se a subcategoria não for encontrada
    """
    subcategory_service = SubcategoryService(db)
    try:
        subcategory_uuid = uuid.UUID(subcategory_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="ID de subcategoria inválido"
        )
    
    subcategory = subcategory_service.get_subcategory_by_id(subcategory_uuid)
    
    if not subcategory:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subcategoria não encontrada"
        )
    
    return subcategory


@router.put("/{subcategory_id}", response_model=SubcategoryResponse)
async def update_subcategory(
    subcategory_id: str,
    subcategory_data: SubcategoryUpdate,
    db: Session = Depends(get_db)
):
    """
    Atualiza uma subcategoria.
    
    Args:
        subcategory_id: ID da subcategoria
        subcategory_data: Dados a serem atualizados
        db: Sessão do banco de dados
    
    Returns:
        Subcategoria atualizada
    
    Raises:
        HTTPException: Se a subcategoria não for encontrada ou se a categoria pai não for válida
    """
    subcategory_service = SubcategoryService(db)
    try:
        subcategory_uuid = uuid.UUID(subcategory_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="ID de subcategoria inválido"
        )
    
    try:
        subcategory = subcategory_service.update_subcategory(subcategory_uuid, subcategory_data)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    
    if not subcategory:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subcategoria não encontrada"
        )
    
    return subcategory


@router.delete("/{subcategory_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_subcategory(
    subcategory_id: str,
    db: Session = Depends(get_db)
):
    """
    Deleta uma subcategoria.
    
    Args:
        subcategory_id: ID da subcategoria
        db: Sessão do banco de dados
    
    Raises:
        HTTPException: Se a subcategoria não for encontrada
    """
    subcategory_service = SubcategoryService(db)
    try:
        subcategory_uuid = uuid.UUID(subcategory_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="ID de subcategoria inválido"
        )
    
    deleted = subcategory_service.delete_subcategory(subcategory_uuid)
    
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subcategoria não encontrada"
        )


@router.get("/parent/{parent_id}", response_model=List[SubcategoryResponse])
async def get_subcategories_by_parent(
    parent_id: str,
    db: Session = Depends(get_db)
):
    """
    Lista todas as subcategorias de uma categoria pai.
    
    Args:
        parent_id: ID da categoria pai
        db: Sessão do banco de dados
    
    Returns:
        Lista de subcategorias da categoria pai
    
    Raises:
        HTTPException: Se o ID da categoria pai for inválido
    """
    subcategory_service = SubcategoryService(db)
    try:
        parent_uuid = uuid.UUID(parent_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="ID da categoria pai inválido"
        )
    
    subcategories = subcategory_service.get_subcategories_by_parent(parent_uuid)
    return subcategories

