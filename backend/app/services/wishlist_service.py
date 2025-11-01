"""
Serviço de wishlist.

Responsável pela lógica de negócio relacionada a itens da wishlist,
incluindo CRUD completo e cálculos de progresso de economia.
"""
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid
from decimal import Decimal

from app.models.wishlist import WishlistItem, WishlistStatus, WishlistPriority, WishlistCategory
from app.schemas.wishlist import WishlistItemCreate, WishlistItemUpdate


class WishlistService:
    """
    Serviço para gerenciamento de itens da wishlist.
    
    Responsabilidades:
    - Criar, atualizar e deletar itens da wishlist
    - Calcular progresso de economia e valores restantes
    - Gerenciar itens da wishlist do usuário
    """
    
    def __init__(self, db: Session):
        """
        Inicializa o serviço com uma sessão do banco de dados.
        
        Args:
            db: Sessão do SQLAlchemy
        """
        self.db = db
    
    def create_wishlist_item(
        self,
        wishlist_item_data: WishlistItemCreate,
        user_id: uuid.UUID
    ) -> WishlistItem:
        """
        Cria um novo item da wishlist para o usuário.
        
        Args:
            wishlist_item_data: Dados do item a ser criado
            user_id: ID do usuário proprietário
        
        Returns:
            Objeto WishlistItem criado
        """
        wishlist_item = WishlistItem(
            user_id=user_id,
            **wishlist_item_data.model_dump()
        )
        
        self.db.add(wishlist_item)
        self.db.commit()
        self.db.refresh(wishlist_item)
        
        return wishlist_item
    
    def get_wishlist_item_by_id(
        self,
        wishlist_item_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> Optional[WishlistItem]:
        """
        Busca um item da wishlist por ID, verificando se pertence ao usuário.
        
        Args:
            wishlist_item_id: ID do item
            user_id: ID do usuário
        
        Returns:
            Objeto WishlistItem se encontrado e pertencer ao usuário, None caso contrário
        """
        return self.db.query(WishlistItem).filter(
            WishlistItem.id == wishlist_item_id,
            WishlistItem.user_id == user_id
        ).first()
    
    def get_user_wishlist_items(
        self,
        user_id: uuid.UUID,
        status: Optional[WishlistStatus] = None,
        priority: Optional[WishlistPriority] = None,
        category: Optional[WishlistCategory] = None
    ) -> List[WishlistItem]:
        """
        Lista todos os itens da wishlist de um usuário.
        
        Args:
            user_id: ID do usuário
            status: Filtrar por status (opcional)
            priority: Filtrar por prioridade (opcional)
            category: Filtrar por categoria (opcional)
        
        Returns:
            Lista de itens da wishlist do usuário
        """
        query = self.db.query(WishlistItem).filter(WishlistItem.user_id == user_id)
        
        if status is not None:
            query = query.filter(WishlistItem.status == status)
        
        if priority is not None:
            query = query.filter(WishlistItem.priority == priority)
        
        if category is not None:
            query = query.filter(WishlistItem.category == category)
        
        return query.all()
    
    def update_wishlist_item(
        self,
        wishlist_item_id: uuid.UUID,
        wishlist_item_data: WishlistItemUpdate,
        user_id: uuid.UUID
    ) -> Optional[WishlistItem]:
        """
        Atualiza um item da wishlist.
        
        Args:
            wishlist_item_id: ID do item
            wishlist_item_data: Dados a serem atualizados
            user_id: ID do usuário (para validação)
        
        Returns:
            Objeto WishlistItem atualizado ou None se não encontrado
        
        Raises:
            ValueError: Se o item não pertencer ao usuário
        """
        wishlist_item = self.get_wishlist_item_by_id(wishlist_item_id, user_id)
        if not wishlist_item:
            return None
        
        update_data = wishlist_item_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(wishlist_item, field, value)
        
        self.db.commit()
        self.db.refresh(wishlist_item)
        
        return wishlist_item
    
    def delete_wishlist_item(
        self,
        wishlist_item_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> bool:
        """
        Deleta um item da wishlist.
        
        Args:
            wishlist_item_id: ID do item
            user_id: ID do usuário (para validação)
        
        Returns:
            True se deletado com sucesso, False caso contrário
        """
        wishlist_item = self.get_wishlist_item_by_id(wishlist_item_id, user_id)
        if not wishlist_item:
            return False
        
        self.db.delete(wishlist_item)
        self.db.commit()
        
        return True
    
    def calculate_progress_percentage(self, wishlist_item_id: uuid.UUID) -> float:
        """
        Calcula o percentual de progresso de economia do item.
        
        Progresso = (valor salvo / preço alvo) * 100
        
        Args:
            wishlist_item_id: ID do item
        
        Returns:
            Percentual de progresso (0-100)
        """
        wishlist_item = self.db.query(WishlistItem).filter(
            WishlistItem.id == wishlist_item_id
        ).first()
        
        if not wishlist_item or wishlist_item.target_price == Decimal("0.00"):
            return 0.0
        
        progress = (wishlist_item.current_saved_amount / wishlist_item.target_price) * 100
        return min(float(progress), 100.0)
    
    def calculate_remaining_amount(self, wishlist_item_id: uuid.UUID) -> Decimal:
        """
        Calcula o valor restante que precisa ser economizado.
        
        Valor restante = preço alvo - valor salvo
        
        Args:
            wishlist_item_id: ID do item
        
        Returns:
            Valor restante a ser economizado
        """
        wishlist_item = self.db.query(WishlistItem).filter(
            WishlistItem.id == wishlist_item_id
        ).first()
        
        if not wishlist_item:
            return Decimal("0.00")
        
        remaining = wishlist_item.target_price - wishlist_item.current_saved_amount
        return max(remaining, Decimal("0.00"))

