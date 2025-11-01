"""
Serviço de metas de economia.

Responsável pela lógica de negócio relacionada a metas de economia,
incluindo CRUD completo e cálculos de progresso.
"""
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid
from decimal import Decimal

from app.models.savings import SavingsGoal, SavingsStatus, SavingsPriority
from app.schemas.savings import SavingsGoalCreate, SavingsGoalUpdate


class SavingsService:
    """
    Serviço para gerenciamento de metas de economia.
    
    Responsabilidades:
    - Criar, atualizar e deletar metas de economia
    - Calcular progresso e valores restantes
    - Gerenciar metas de economia do usuário
    """
    
    def __init__(self, db: Session):
        """
        Inicializa o serviço com uma sessão do banco de dados.
        
        Args:
            db: Sessão do SQLAlchemy
        """
        self.db = db
    
    def create_savings_goal(
        self,
        savings_goal_data: SavingsGoalCreate,
        user_id: uuid.UUID
    ) -> SavingsGoal:
        """
        Cria uma nova meta de economia para o usuário.
        
        Args:
            savings_goal_data: Dados da meta a ser criada
            user_id: ID do usuário proprietário
        
        Returns:
            Objeto SavingsGoal criado
        """
        savings_goal = SavingsGoal(
            user_id=user_id,
            **savings_goal_data.model_dump()
        )
        
        self.db.add(savings_goal)
        self.db.commit()
        self.db.refresh(savings_goal)
        
        return savings_goal
    
    def get_savings_goal_by_id(
        self,
        savings_goal_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> Optional[SavingsGoal]:
        """
        Busca uma meta de economia por ID, verificando se pertence ao usuário.
        
        Args:
            savings_goal_id: ID da meta
            user_id: ID do usuário
        
        Returns:
            Objeto SavingsGoal se encontrado e pertencer ao usuário, None caso contrário
        """
        return self.db.query(SavingsGoal).filter(
            SavingsGoal.id == savings_goal_id,
            SavingsGoal.user_id == user_id
        ).first()
    
    def get_user_savings_goals(
        self,
        user_id: uuid.UUID,
        status: Optional[SavingsStatus] = None,
        priority: Optional[SavingsPriority] = None
    ) -> List[SavingsGoal]:
        """
        Lista todas as metas de economia de um usuário.
        
        Args:
            user_id: ID do usuário
            status: Filtrar por status (opcional)
            priority: Filtrar por prioridade (opcional)
        
        Returns:
            Lista de metas de economia do usuário
        """
        query = self.db.query(SavingsGoal).filter(SavingsGoal.user_id == user_id)
        
        if status is not None:
            query = query.filter(SavingsGoal.status == status)
        
        if priority is not None:
            query = query.filter(SavingsGoal.priority == priority)
        
        return query.all()
    
    def update_savings_goal(
        self,
        savings_goal_id: uuid.UUID,
        savings_goal_data: SavingsGoalUpdate,
        user_id: uuid.UUID
    ) -> Optional[SavingsGoal]:
        """
        Atualiza uma meta de economia.
        
        Args:
            savings_goal_id: ID da meta
            savings_goal_data: Dados a serem atualizados
            user_id: ID do usuário (para validação)
        
        Returns:
            Objeto SavingsGoal atualizado ou None se não encontrado
        
        Raises:
            ValueError: Se a meta não pertencer ao usuário
        """
        savings_goal = self.get_savings_goal_by_id(savings_goal_id, user_id)
        if not savings_goal:
            return None
        
        update_data = savings_goal_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(savings_goal, field, value)
        
        self.db.commit()
        self.db.refresh(savings_goal)
        
        return savings_goal
    
    def delete_savings_goal(
        self,
        savings_goal_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> bool:
        """
        Deleta uma meta de economia.
        
        Args:
            savings_goal_id: ID da meta
            user_id: ID do usuário (para validação)
        
        Returns:
            True se deletado com sucesso, False caso contrário
        """
        savings_goal = self.get_savings_goal_by_id(savings_goal_id, user_id)
        if not savings_goal:
            return False
        
        self.db.delete(savings_goal)
        self.db.commit()
        
        return True
    
    def calculate_progress_percentage(self, savings_goal_id: uuid.UUID) -> float:
        """
        Calcula o percentual de progresso da meta.
        
        Progresso = (valor atual / valor alvo) * 100
        
        Args:
            savings_goal_id: ID da meta
        
        Returns:
            Percentual de progresso (0-100)
        """
        savings_goal = self.db.query(SavingsGoal).filter(
            SavingsGoal.id == savings_goal_id
        ).first()
        
        if not savings_goal or savings_goal.target_amount == Decimal("0.00"):
            return 0.0
        
        progress = (savings_goal.current_amount / savings_goal.target_amount) * 100
        return min(float(progress), 100.0)
    
    def calculate_remaining_amount(self, savings_goal_id: uuid.UUID) -> Decimal:
        """
        Calcula o valor restante que precisa ser economizado.
        
        Valor restante = valor alvo - valor atual
        
        Args:
            savings_goal_id: ID da meta
        
        Returns:
            Valor restante a ser economizado
        """
        savings_goal = self.db.query(SavingsGoal).filter(
            SavingsGoal.id == savings_goal_id
        ).first()
        
        if not savings_goal:
            return Decimal("0.00")
        
        remaining = savings_goal.target_amount - savings_goal.current_amount
        return max(remaining, Decimal("0.00"))

