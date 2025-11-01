"""
Serviço de investimentos.

Responsável pela lógica de negócio relacionada a investimentos,
incluindo CRUD completo e cálculos de performance.
"""
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid
from decimal import Decimal

from app.models.investment import Investment, InvestmentType, InvestmentStatus
from app.schemas.investment import InvestmentCreate, InvestmentUpdate


class InvestmentService:
    """
    Serviço para gerenciamento de investimentos.
    
    Responsabilidades:
    - Criar, atualizar e deletar investimentos
    - Calcular valores atuais e performance
    - Gerenciar investimentos do usuário
    """
    
    def __init__(self, db: Session):
        """
        Inicializa o serviço com uma sessão do banco de dados.
        
        Args:
            db: Sessão do SQLAlchemy
        """
        self.db = db
    
    def create_investment(
        self,
        investment_data: InvestmentCreate,
        user_id: uuid.UUID
    ) -> Investment:
        """
        Cria um novo investimento para o usuário.
        
        Args:
            investment_data: Dados do investimento a ser criado
            user_id: ID do usuário proprietário
        
        Returns:
            Objeto Investment criado
        """
        investment = Investment(
            user_id=user_id,
            **investment_data.model_dump()
        )
        
        self.db.add(investment)
        self.db.commit()
        self.db.refresh(investment)
        
        return investment
    
    def get_investment_by_id(
        self,
        investment_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> Optional[Investment]:
        """
        Busca um investimento por ID, verificando se pertence ao usuário.
        
        Args:
            investment_id: ID do investimento
            user_id: ID do usuário
        
        Returns:
            Objeto Investment se encontrado e pertencer ao usuário, None caso contrário
        """
        return self.db.query(Investment).filter(
            Investment.id == investment_id,
            Investment.user_id == user_id
        ).first()
    
    def get_user_investments(
        self,
        user_id: uuid.UUID,
        investment_type: Optional[InvestmentType] = None,
        status: Optional[InvestmentStatus] = None
    ) -> List[Investment]:
        """
        Lista todos os investimentos de um usuário.
        
        Args:
            user_id: ID do usuário
            investment_type: Filtrar por tipo (opcional)
            status: Filtrar por status (opcional)
        
        Returns:
            Lista de investimentos do usuário
        """
        query = self.db.query(Investment).filter(Investment.user_id == user_id)
        
        if investment_type is not None:
            query = query.filter(Investment.investment_type == investment_type)
        
        if status is not None:
            query = query.filter(Investment.status == status)
        
        return query.all()
    
    def update_investment(
        self,
        investment_id: uuid.UUID,
        investment_data: InvestmentUpdate,
        user_id: uuid.UUID
    ) -> Optional[Investment]:
        """
        Atualiza um investimento.
        
        Args:
            investment_id: ID do investimento
            investment_data: Dados a serem atualizados
            user_id: ID do usuário (para validação)
        
        Returns:
            Objeto Investment atualizado ou None se não encontrado
        
        Raises:
            ValueError: Se o investimento não pertencer ao usuário
        """
        investment = self.get_investment_by_id(investment_id, user_id)
        if not investment:
            return None
        
        update_data = investment_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(investment, field, value)
        
        self.db.commit()
        self.db.refresh(investment)
        
        return investment
    
    def delete_investment(
        self,
        investment_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> bool:
        """
        Deleta um investimento.
        
        Args:
            investment_id: ID do investimento
            user_id: ID do usuário (para validação)
        
        Returns:
            True se deletado com sucesso, False caso contrário
        """
        investment = self.get_investment_by_id(investment_id, user_id)
        if not investment:
            return False
        
        self.db.delete(investment)
        self.db.commit()
        
        return True
    
    def calculate_total_return(self, investment_id: uuid.UUID) -> Decimal:
        """
        Calcula o retorno total do investimento.
        
        Retorno = (preço atual * quantidade) - (preço de compra * quantidade)
        
        Args:
            investment_id: ID do investimento
        
        Returns:
            Retorno total do investimento
        """
        investment = self.db.query(Investment).filter(
            Investment.id == investment_id
        ).first()
        
        if not investment:
            return Decimal("0.00")
        
        return Decimal(str(investment.total_return))
    
    def calculate_return_percentage(self, investment_id: uuid.UUID) -> float:
        """
        Calcula o percentual de retorno do investimento.
        
        Percentual = ((valor atual - valor de compra) / valor de compra) * 100
        
        Args:
            investment_id: ID do investimento
        
        Returns:
            Percentual de retorno (pode ser negativo)
        """
        investment = self.db.query(Investment).filter(
            Investment.id == investment_id
        ).first()
        
        if not investment:
            return 0.0
        
        return float(investment.return_percentage)
    
    def calculate_current_value(self, investment_id: uuid.UUID) -> Decimal:
        """
        Calcula o valor atual do investimento.
        
        Valor atual = preço atual * quantidade
        
        Args:
            investment_id: ID do investimento
        
        Returns:
            Valor atual do investimento
        """
        investment = self.db.query(Investment).filter(
            Investment.id == investment_id
        ).first()
        
        if not investment:
            return Decimal("0.00")
        
        return Decimal(str(investment.current_value))

