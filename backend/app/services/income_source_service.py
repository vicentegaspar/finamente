"""
Serviço de fontes de renda.

Responsável pela lógica de negócio relacionada a fontes de renda,
incluindo CRUD completo e cálculos de renda total.
"""
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid
from decimal import Decimal
from datetime import date

from app.models.income_source import IncomeSource, IncomeStatus, IncomeSourceType, IncomePaymentFrequency
from app.schemas.income_source import IncomeSourceCreate, IncomeSourceUpdate


class IncomeSourceService:
    """
    Serviço para gerenciamento de fontes de renda.
    
    Responsabilidades:
    - Criar, atualizar e deletar fontes de renda
    - Calcular renda total mensal
    - Gerenciar fontes de renda do usuário
    """
    
    def __init__(self, db: Session):
        """
        Inicializa o serviço com uma sessão do banco de dados.
        
        Args:
            db: Sessão do SQLAlchemy
        """
        self.db = db
    
    def create_income_source(
        self,
        income_source_data: IncomeSourceCreate,
        user_id: uuid.UUID
    ) -> IncomeSource:
        """
        Cria uma nova fonte de renda para o usuário.
        
        Args:
            income_source_data: Dados da fonte de renda a ser criada
            user_id: ID do usuário proprietário
        
        Returns:
            Objeto IncomeSource criado
        """
        income_source = IncomeSource(
            user_id=user_id,
            **income_source_data.model_dump()
        )
        
        self.db.add(income_source)
        self.db.commit()
        self.db.refresh(income_source)
        
        return income_source
    
    def get_income_source_by_id(
        self,
        income_source_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> Optional[IncomeSource]:
        """
        Busca uma fonte de renda por ID, verificando se pertence ao usuário.
        
        Args:
            income_source_id: ID da fonte de renda
            user_id: ID do usuário
        
        Returns:
            Objeto IncomeSource se encontrado e pertencer ao usuário, None caso contrário
        """
        return self.db.query(IncomeSource).filter(
            IncomeSource.id == income_source_id,
            IncomeSource.user_id == user_id
        ).first()
    
    def get_user_income_sources(
        self,
        user_id: uuid.UUID,
        status: Optional[IncomeStatus] = None,
        income_type: Optional[IncomeSourceType] = None,
        is_active: Optional[bool] = None
    ) -> List[IncomeSource]:
        """
        Lista todas as fontes de renda de um usuário.
        
        Args:
            user_id: ID do usuário
            status: Filtrar por status (opcional)
            income_type: Filtrar por tipo (opcional)
            is_active: Filtrar por ativo/inativo (opcional)
        
        Returns:
            Lista de fontes de renda do usuário
        """
        query = self.db.query(IncomeSource).filter(IncomeSource.user_id == user_id)
        
        if status is not None:
            query = query.filter(IncomeSource.status == status)
        
        if income_type is not None:
            query = query.filter(IncomeSource.income_type == income_type)
        
        if is_active is not None:
            query = query.filter(IncomeSource.is_active == is_active)
        
        return query.all()
    
    def update_income_source(
        self,
        income_source_id: uuid.UUID,
        income_source_data: IncomeSourceUpdate,
        user_id: uuid.UUID
    ) -> Optional[IncomeSource]:
        """
        Atualiza uma fonte de renda.
        
        Args:
            income_source_id: ID da fonte de renda
            income_source_data: Dados a serem atualizados
            user_id: ID do usuário (para validação)
        
        Returns:
            Objeto IncomeSource atualizado ou None se não encontrado
        
        Raises:
            ValueError: Se a fonte de renda não pertencer ao usuário
        """
        income_source = self.get_income_source_by_id(income_source_id, user_id)
        if not income_source:
            return None
        
        update_data = income_source_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(income_source, field, value)
        
        self.db.commit()
        self.db.refresh(income_source)
        
        return income_source
    
    def delete_income_source(
        self,
        income_source_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> bool:
        """
        Deleta uma fonte de renda.
        
        Args:
            income_source_id: ID da fonte de renda
            user_id: ID do usuário (para validação)
        
        Returns:
            True se deletado com sucesso, False caso contrário
        """
        income_source = self.get_income_source_by_id(income_source_id, user_id)
        if not income_source:
            return False
        
        self.db.delete(income_source)
        self.db.commit()
        
        return True
    
    def calculate_total_monthly_income(self, user_id: uuid.UUID) -> Decimal:
        """
        Calcula a renda mensal total do usuário.
        
        Soma o valor mensal esperado de todas as fontes de renda ativas.
        
        Args:
            user_id: ID do usuário
        
        Returns:
            Renda mensal total
        """
        active_sources = self.get_active_income_sources(user_id)
        total = sum(
            source.expected_monthly_amount
            for source in active_sources
        )
        return Decimal(str(total)) if total > 0 else Decimal("0.00")
    
    def get_active_income_sources(self, user_id: uuid.UUID) -> List[IncomeSource]:
        """
        Retorna todas as fontes de renda ativas do usuário.
        
        Uma fonte de renda é considerada ativa se:
        - is_active == True
        - status == ACTIVE
        - start_date <= today
        - end_date is None or end_date >= today
        
        Args:
            user_id: ID do usuário
        
        Returns:
            Lista de fontes de renda ativas
        """
        today = date.today()
        
        sources = self.db.query(IncomeSource).filter(
            IncomeSource.user_id == user_id,
            IncomeSource.is_active == True,
            IncomeSource.status == IncomeStatus.ACTIVE,
            IncomeSource.start_date <= today
        ).all()
        
        # Filtrar por end_date se existir
        active_sources = [
            source for source in sources
            if source.end_date is None or source.end_date >= today
        ]
        
        return active_sources
    
    def update_last_payment_date(
        self,
        income_source_id: uuid.UUID,
        payment_date: date,
        user_id: uuid.UUID
    ) -> Optional[IncomeSource]:
        """
        Atualiza a data do último pagamento de uma fonte de renda.
        
        Args:
            income_source_id: ID da fonte de renda
            payment_date: Data do pagamento
            user_id: ID do usuário (para validação)
        
        Returns:
            Objeto IncomeSource atualizado ou None se não encontrado
        """
        income_source = self.get_income_source_by_id(income_source_id, user_id)
        if not income_source:
            return None
        
        income_source.last_payment_date = payment_date
        self.db.commit()
        self.db.refresh(income_source)
        
        return income_source

