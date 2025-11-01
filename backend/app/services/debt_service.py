"""
Serviço de dívidas.

Responsável pela lógica de negócio relacionada a dívidas,
incluindo CRUD completo e cálculos relacionados.
"""
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid
from decimal import Decimal

from app.models.debt import Debt, DebtStatus
from app.schemas.debt import DebtCreate, DebtUpdate


class DebtService:
    """
    Serviço para gerenciamento de dívidas.
    
    Responsabilidades:
    - Criar, atualizar e deletar dívidas
    - Calcular valores restantes e próximos pagamentos
    - Gerenciar dívidas do usuário
    """
    
    def __init__(self, db: Session):
        """
        Inicializa o serviço com uma sessão do banco de dados.
        
        Args:
            db: Sessão do SQLAlchemy
        """
        self.db = db
    
    def create_debt(
        self,
        debt_data: DebtCreate,
        user_id: uuid.UUID
    ) -> Debt:
        """
        Cria uma nova dívida para o usuário.
        
        Args:
            debt_data: Dados da dívida a ser criada
            user_id: ID do usuário proprietário
        
        Returns:
            Objeto Debt criado
        """
        debt = Debt(
            user_id=user_id,
            **debt_data.model_dump()
        )
        
        self.db.add(debt)
        self.db.commit()
        self.db.refresh(debt)
        
        return debt
    
    def get_debt_by_id(
        self,
        debt_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> Optional[Debt]:
        """
        Busca uma dívida por ID, verificando se pertence ao usuário.
        
        Args:
            debt_id: ID da dívida
            user_id: ID do usuário
        
        Returns:
            Objeto Debt se encontrado e pertencer ao usuário, None caso contrário
        """
        return self.db.query(Debt).filter(
            Debt.id == debt_id,
            Debt.user_id == user_id
        ).first()
    
    def get_user_debts(
        self,
        user_id: uuid.UUID,
        status: Optional[DebtStatus] = None,
        is_active: Optional[bool] = None
    ) -> List[Debt]:
        """
        Lista todas as dívidas de um usuário.
        
        Args:
            user_id: ID do usuário
            status: Filtrar por status (opcional)
            is_active: Filtrar por ativo/inativo (opcional)
        
        Returns:
            Lista de dívidas do usuário
        """
        query = self.db.query(Debt).filter(Debt.user_id == user_id)
        
        if status is not None:
            query = query.filter(Debt.status == status)
        
        if is_active is not None:
            query = query.filter(Debt.is_active == is_active)
        
        return query.all()
    
    def update_debt(
        self,
        debt_id: uuid.UUID,
        debt_data: DebtUpdate,
        user_id: uuid.UUID
    ) -> Optional[Debt]:
        """
        Atualiza uma dívida.
        
        Args:
            debt_id: ID da dívida
            debt_data: Dados a serem atualizados
            user_id: ID do usuário (para validação)
        
        Returns:
            Objeto Debt atualizado ou None se não encontrado
        
        Raises:
            ValueError: Se a dívida não pertencer ao usuário
        """
        debt = self.get_debt_by_id(debt_id, user_id)
        if not debt:
            return None
        
        update_data = debt_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(debt, field, value)
        
        # Atualizar status automaticamente baseado no saldo
        if debt.current_balance <= Decimal("0.00"):
            debt.status = DebtStatus.PAID
        
        self.db.commit()
        self.db.refresh(debt)
        
        return debt
    
    def delete_debt(
        self,
        debt_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> bool:
        """
        Deleta uma dívida.
        
        Args:
            debt_id: ID da dívida
            user_id: ID do usuário (para validação)
        
        Returns:
            True se deletado com sucesso, False caso contrário
        """
        debt = self.get_debt_by_id(debt_id, user_id)
        if not debt:
            return False
        
        self.db.delete(debt)
        self.db.commit()
        
        return True
    
    def calculate_remaining_amount(self, debt_id: uuid.UUID) -> Decimal:
        """
        Calcula o valor restante da dívida.
        
        Valor restante = Saldo atual (já representa o que falta pagar)
        
        Args:
            debt_id: ID da dívida
        
        Returns:
            Valor restante
        """
        debt = self.db.query(Debt).filter(
            Debt.id == debt_id
        ).first()
        
        if not debt:
            return Decimal("0.00")
        
        return debt.current_balance
    
    def calculate_total_paid(self, debt_id: uuid.UUID) -> Decimal:
        """
        Calcula o total já pago da dívida.
        
        Total pago = Valor total - Saldo atual
        
        Args:
            debt_id: ID da dívida
        
        Returns:
            Total pago
        """
        debt = self.db.query(Debt).filter(
            Debt.id == debt_id
        ).first()
        
        if not debt:
            return Decimal("0.00")
        
        total_paid = debt.total_amount - debt.current_balance
        return max(total_paid, Decimal("0.00"))
    
    def calculate_progress_percentage(self, debt_id: uuid.UUID) -> float:
        """
        Calcula a porcentagem de progresso no pagamento da dívida.
        
        Progresso = (Total pago / Valor total) * 100
        
        Args:
            debt_id: ID da dívida
        
        Returns:
            Porcentagem de progresso (0-100)
        """
        debt = self.db.query(Debt).filter(
            Debt.id == debt_id
        ).first()
        
        if not debt or debt.total_amount == Decimal("0.00"):
            return 0.0
        
        total_paid = self.calculate_total_paid(debt_id)
        progress = (total_paid / debt.total_amount) * 100
        
        return min(progress, 100.0)

