"""
Serviço de subcategorias.

Responsável pela lógica de negócio relacionada a subcategorias,
incluindo CRUD completo e validação de categoria pai.
"""
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
import uuid

from app.models.category import Category, CategoryType
from app.schemas.subcategory import SubcategoryCreate, SubcategoryUpdate


class SubcategoryService:
    """
    Serviço para gerenciamento de subcategorias.
    
    Responsabilidades:
    - Criar, atualizar e deletar subcategorias
    - Validar categoria pai antes de criar/atualizar
    - Garantir que subcategorias sempre tenham parent_id
    """
    
    def __init__(self, db: Session):
        """
        Inicializa o serviço com uma sessão do banco de dados.
        
        Args:
            db: Sessão do SQLAlchemy
        """
        self.db = db
    
    def _validate_parent_category(self, parent_id: uuid.UUID) -> bool:
        """
        Valida se a categoria pai existe e não é uma subcategoria.
        
        Args:
            parent_id: ID da categoria pai
        
        Returns:
            True se válida, False caso contrário
        """
        parent = self.db.query(Category).filter(Category.id == parent_id).first()
        if not parent:
            return False
        # Parent não pode ser uma subcategoria (não pode ter parent_id)
        if parent.parent_id is not None:
            return False
        return True
    
    def create_subcategory(self, subcategory_data: SubcategoryCreate) -> Category:
        """
        Cria uma nova subcategoria.
        
        Args:
            subcategory_data: Dados da subcategoria a ser criada
        
        Returns:
            Objeto Category criado
        
        Raises:
            ValueError: Se a categoria pai não for válida
        """
        # Validar categoria pai
        if not self._validate_parent_category(subcategory_data.parent_id):
            raise ValueError("Categoria pai inválida ou não existe")
        
        subcategory = Category(**subcategory_data.model_dump())
        
        self.db.add(subcategory)
        self.db.commit()
        self.db.refresh(subcategory)
        
        # Carregar relacionamento com parent
        self.db.refresh(subcategory, ['parent'])
        
        return subcategory
    
    def get_subcategory_by_id(self, subcategory_id: uuid.UUID) -> Optional[Category]:
        """
        Busca uma subcategoria por ID.
        
        Args:
            subcategory_id: ID da subcategoria
        
        Returns:
            Objeto Category (subcategoria) ou None se não encontrado ou não for subcategoria
        """
        subcategory = self.db.query(Category).options(
            joinedload(Category.parent)
        ).filter(
            Category.id == subcategory_id,
            Category.parent_id.isnot(None)  # Só retorna se for subcategoria
        ).first()
        
        return subcategory
    
    def get_all_subcategories(
        self,
        parent_id: Optional[uuid.UUID] = None,
        type_filter: Optional[CategoryType] = None
    ) -> List[Category]:
        """
        Lista todas as subcategorias.
        
        Args:
            parent_id: Filtrar por categoria pai (opcional)
            type_filter: Filtrar por tipo de categoria (opcional)
        
        Returns:
            Lista de subcategorias
        """
        query = self.db.query(Category).options(
            joinedload(Category.parent)
        ).filter(
            Category.parent_id.isnot(None)  # Só subcategorias
        )
        
        if parent_id:
            query = query.filter(Category.parent_id == parent_id)
        
        if type_filter:
            query = query.filter(Category.type == type_filter)
        
        return query.all()
    
    def get_subcategories_by_parent(self, parent_id: uuid.UUID) -> List[Category]:
        """
        Lista todas as subcategorias de uma categoria pai.
        
        Args:
            parent_id: ID da categoria pai
        
        Returns:
            Lista de subcategorias
        """
        return self.db.query(Category).options(
            joinedload(Category.parent)
        ).filter(
            Category.parent_id == parent_id
        ).all()
    
    def update_subcategory(
        self,
        subcategory_id: uuid.UUID,
        subcategory_data: SubcategoryUpdate
    ) -> Optional[Category]:
        """
        Atualiza uma subcategoria.
        
        Args:
            subcategory_id: ID da subcategoria
            subcategory_data: Dados a serem atualizados
        
        Returns:
            Objeto Category atualizado ou None se não encontrado
        
        Raises:
            ValueError: Se a categoria pai não for válida
        """
        subcategory = self.get_subcategory_by_id(subcategory_id)
        if not subcategory:
            return None
        
        update_data = subcategory_data.model_dump(exclude_unset=True)
        
        # Validar parent_id se estiver sendo atualizado
        if 'parent_id' in update_data:
            new_parent_id = update_data['parent_id']
            if new_parent_id and not self._validate_parent_category(new_parent_id):
                raise ValueError("Categoria pai inválida ou não existe")
        
        # Garantir que parent_id não seja removido (sempre deve existir)
        if 'parent_id' in update_data and update_data['parent_id'] is None:
            raise ValueError("Subcategoria deve ter uma categoria pai")
        
        for field, value in update_data.items():
            setattr(subcategory, field, value)
        
        self.db.commit()
        self.db.refresh(subcategory)
        
        # Carregar relacionamento com parent
        self.db.refresh(subcategory, ['parent'])
        
        return subcategory
    
    def delete_subcategory(self, subcategory_id: uuid.UUID) -> bool:
        """
        Deleta uma subcategoria.
        
        Args:
            subcategory_id: ID da subcategoria
        
        Returns:
            True se deletado com sucesso, False caso contrário
        """
        subcategory = self.get_subcategory_by_id(subcategory_id)
        if not subcategory:
            return False
        
        self.db.delete(subcategory)
        self.db.commit()
        
        return True

