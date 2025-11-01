"""
Serviço de categorias.

Responsável pela lógica de negócio relacionada a categorias,
incluindo CRUD completo e hierarquia de subcategorias.
"""
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid

from app.models.category import Category, CategoryType
from app.schemas.category import CategoryCreate, CategoryUpdate


class CategoryService:
    """
    Serviço para gerenciamento de categorias.
    
    Responsabilidades:
    - Criar, atualizar e deletar categorias
    - Gerenciar hierarquia de subcategorias
    """
    
    def __init__(self, db: Session):
        """
        Inicializa o serviço com uma sessão do banco de dados.
        
        Args:
            db: Sessão do SQLAlchemy
        """
        self.db = db
    
    def create_category(self, category_data: CategoryCreate) -> Category:
        """
        Cria uma nova categoria.
        
        Args:
            category_data: Dados da categoria a ser criada
        
        Returns:
            Objeto Category criado
        """
        category = Category(**category_data.model_dump())
        
        self.db.add(category)
        self.db.commit()
        self.db.refresh(category)
        
        return category
    
    def get_category_by_id(self, category_id: uuid.UUID) -> Optional[Category]:
        """
        Busca uma categoria por ID.
        
        Args:
            category_id: ID da categoria
        
        Returns:
            Objeto Category ou None se não encontrado
        """
        return self.db.query(Category).filter(Category.id == category_id).first()
    
    def get_all_categories(
        self,
        type_filter: Optional[CategoryType] = None,
        include_subcategories: bool = True
    ) -> List[Category]:
        """
        Lista todas as categorias.
        
        Args:
            type_filter: Filtrar por tipo de categoria (opcional)
            include_subcategories: Se True, inclui subcategorias no resultado
        
        Returns:
            Lista de categorias
        """
        query = self.db.query(Category)
        
        if type_filter:
            query = query.filter(Category.type == type_filter)
        
        if not include_subcategories:
            query = query.filter(Category.parent_id.is_(None))
        
        return query.all()
    
    def get_category_subcategories(self, category_id: uuid.UUID) -> List[Category]:
        """
        Lista todas as subcategorias de uma categoria.
        
        Args:
            category_id: ID da categoria pai
        
        Returns:
            Lista de subcategorias
        """
        return self.db.query(Category).filter(
            Category.parent_id == category_id
        ).all()
    
    def update_category(
        self,
        category_id: uuid.UUID,
        category_data: CategoryUpdate
    ) -> Optional[Category]:
        """
        Atualiza uma categoria.
        
        Args:
            category_id: ID da categoria
            category_data: Dados a serem atualizados
        
        Returns:
            Objeto Category atualizado ou None se não encontrado
        """
        category = self.get_category_by_id(category_id)
        if not category:
            return None
        
        update_data = category_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(category, field, value)
        
        self.db.commit()
        self.db.refresh(category)
        
        return category
    
    def delete_category(self, category_id: uuid.UUID) -> bool:
        """
        Deleta uma categoria.
        
        Categorias com subcategorias podem ser deletadas (cascade).
        
        Args:
            category_id: ID da categoria
        
        Returns:
            True se deletado com sucesso, False caso contrário
        """
        category = self.get_category_by_id(category_id)
        if not category:
            return False
        
        self.db.delete(category)
        self.db.commit()
        
        return True

