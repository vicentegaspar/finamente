"""
Serviço de cartões de crédito.

Responsável pela lógica de negócio relacionada a cartões de crédito,
incluindo CRUD completo e cálculo de crédito disponível.
"""
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid
from decimal import Decimal

from app.models.credit_card import CreditCard
from app.schemas.credit_card import CreditCardCreate, CreditCardUpdate


class CreditCardService:
    """
    Serviço para gerenciamento de cartões de crédito.
    
    Responsabilidades:
    - Criar, atualizar e deletar cartões de crédito
    - Calcular crédito disponível (limite - saldo)
    - Gerenciar cartões do usuário
    """
    
    def __init__(self, db: Session):
        """
        Inicializa o serviço com uma sessão do banco de dados.
        
        Args:
            db: Sessão do SQLAlchemy
        """
        self.db = db
    
    def create_credit_card(
        self,
        credit_card_data: CreditCardCreate,
        user_id: uuid.UUID
    ) -> CreditCard:
        """
        Cria um novo cartão de crédito para o usuário.
        
        Args:
            credit_card_data: Dados do cartão a ser criado
            user_id: ID do usuário proprietário
        
        Returns:
            Objeto CreditCard criado
        """
        credit_card = CreditCard(
            user_id=user_id,
            **credit_card_data.model_dump()
        )
        
        self.db.add(credit_card)
        self.db.commit()
        self.db.refresh(credit_card)
        
        return credit_card
    
    def get_credit_card_by_id(
        self,
        credit_card_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> Optional[CreditCard]:
        """
        Busca um cartão de crédito por ID, verificando se pertence ao usuário.
        
        Args:
            credit_card_id: ID do cartão
            user_id: ID do usuário
        
        Returns:
            Objeto CreditCard se encontrado e pertencer ao usuário, None caso contrário
        """
        return self.db.query(CreditCard).filter(
            CreditCard.id == credit_card_id,
            CreditCard.user_id == user_id
        ).first()
    
    def get_user_credit_cards(self, user_id: uuid.UUID) -> List[CreditCard]:
        """
        Lista todos os cartões de crédito de um usuário.
        
        Args:
            user_id: ID do usuário
        
        Returns:
            Lista de cartões de crédito do usuário
        """
        return self.db.query(CreditCard).filter(
            CreditCard.user_id == user_id
        ).all()
    
    def update_credit_card(
        self,
        credit_card_id: uuid.UUID,
        credit_card_data: CreditCardUpdate,
        user_id: uuid.UUID
    ) -> Optional[CreditCard]:
        """
        Atualiza um cartão de crédito.
        
        Args:
            credit_card_id: ID do cartão
            credit_card_data: Dados a serem atualizados
            user_id: ID do usuário (para validação)
        
        Returns:
            Objeto CreditCard atualizado ou None se não encontrado
        
        Raises:
            ValueError: Se o cartão não pertencer ao usuário
        """
        credit_card = self.get_credit_card_by_id(credit_card_id, user_id)
        if not credit_card:
            return None
        
        update_data = credit_card_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(credit_card, field, value)
        
        self.db.commit()
        self.db.refresh(credit_card)
        
        return credit_card
    
    def delete_credit_card(
        self,
        credit_card_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> bool:
        """
        Deleta um cartão de crédito.
        
        Args:
            credit_card_id: ID do cartão
            user_id: ID do usuário (para validação)
        
        Returns:
            True se deletado com sucesso, False caso contrário
        """
        credit_card = self.get_credit_card_by_id(credit_card_id, user_id)
        if not credit_card:
            return False
        
        self.db.delete(credit_card)
        self.db.commit()
        
        return True
    
    def calculate_available_credit(self, credit_card_id: uuid.UUID) -> Decimal:
        """
        Calcula o crédito disponível do cartão.
        
        Crédito disponível = Limite de crédito - Saldo atual
        
        Args:
            credit_card_id: ID do cartão
        
        Returns:
            Crédito disponível (limite - saldo)
        """
        credit_card = self.db.query(CreditCard).filter(
            CreditCard.id == credit_card_id
        ).first()
        
        if not credit_card:
            return Decimal("0.00")
        
        available_credit = credit_card.credit_limit - credit_card.current_balance
        return max(available_credit, Decimal("0.00"))

