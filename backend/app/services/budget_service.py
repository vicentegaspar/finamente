"""
Serviço de orçamentos (Budgets).

Responsável pela lógica de negócio relacionada a orçamentos,
incluindo CRUD completo e cálculos de valores gastos.
"""
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from typing import List, Optional
from datetime import date, timedelta
from decimal import Decimal
import uuid

from app.models.budget import Budget, BudgetPeriod, BudgetStatus
from app.models.transaction import Transaction, TransactionType, TransactionStatus
from app.schemas.budget import BudgetCreate, BudgetUpdate


class BudgetService:
    """
    Serviço para gerenciamento de orçamentos.
    
    Responsabilidades:
    - Criar, atualizar e deletar orçamentos
    - Calcular valores gastos baseado em transações
    - Verificar se orçamento foi excedido
    - Atualizar status automaticamente
    """
    
    def __init__(self, db: Session):
        """
        Inicializa o serviço com uma sessão do banco de dados.
        
        Args:
            db: Sessão do SQLAlchemy
        """
        self.db = db
    
    def create_budget(
        self,
        budget_data: BudgetCreate,
        user_id: uuid.UUID
    ) -> Budget:
        """
        Cria um novo orçamento para o usuário.
        
        Args:
            budget_data: Dados do orçamento a ser criado
            user_id: ID do usuário proprietário
        
        Returns:
            Objeto Budget criado
        """
        budget = Budget(
            user_id=user_id,
            **budget_data.model_dump()
        )
        
        self.db.add(budget)
        self.db.commit()
        self.db.refresh(budget)
        
        return budget
    
    def get_budget_by_id(
        self,
        budget_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> Optional[Budget]:
        """
        Busca um orçamento por ID, verificando se pertence ao usuário.
        
        Args:
            budget_id: ID do orçamento
            user_id: ID do usuário
        
        Returns:
            Objeto Budget se encontrado e pertencer ao usuário, None caso contrário
        """
        return self.db.query(Budget).filter(
            Budget.id == budget_id,
            Budget.user_id == user_id
        ).first()
    
    def get_user_budgets(
        self,
        user_id: uuid.UUID,
        period: Optional[BudgetPeriod] = None,
        status: Optional[BudgetStatus] = None,
        category_id: Optional[uuid.UUID] = None,
        wallet_id: Optional[uuid.UUID] = None,
        is_active: Optional[bool] = None,
        include_expired: bool = False
    ) -> List[Budget]:
        """
        Lista todos os orçamentos de um usuário.
        
        Args:
            user_id: ID do usuário
            period: Filtrar por período (opcional)
            status: Filtrar por status (opcional)
            category_id: Filtrar por categoria (opcional)
            wallet_id: Filtrar por carteira (opcional)
            is_active: Filtrar por ativo/inativo (opcional)
            include_expired: Se True, inclui orçamentos expirados
        
        Returns:
            Lista de orçamentos do usuário
        """
        query = self.db.query(Budget).filter(Budget.user_id == user_id)
        
        if period is not None:
            query = query.filter(Budget.period == period)
        
        if status is not None:
            query = query.filter(Budget.status == status)
        
        if category_id is not None:
            query = query.filter(Budget.category_id == category_id)
        
        if wallet_id is not None:
            query = query.filter(Budget.wallet_id == wallet_id)
        
        if is_active is not None:
            query = query.filter(Budget.is_active == is_active)
        
        if not include_expired:
            today = date.today()
            query = query.filter(
                or_(
                    Budget.end_date >= today,
                    Budget.is_active == True
                )
            )
        
        return query.order_by(Budget.start_date.desc()).all()
    
    def update_budget(
        self,
        budget_id: uuid.UUID,
        budget_data: BudgetUpdate,
        user_id: uuid.UUID
    ) -> Optional[Budget]:
        """
        Atualiza um orçamento.
        
        Args:
            budget_id: ID do orçamento
            budget_data: Dados a serem atualizados
            user_id: ID do usuário (para validação)
        
        Returns:
            Objeto Budget atualizado ou None se não encontrado
        """
        budget = self.get_budget_by_id(budget_id, user_id)
        if not budget:
            return None
        
        update_data = budget_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(budget, field, value)
        
        # Atualizar status baseado em valores gastos
        self._update_budget_status(budget)
        
        self.db.commit()
        self.db.refresh(budget)
        
        return budget
    
    def delete_budget(
        self,
        budget_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> bool:
        """
        Deleta um orçamento.
        
        Args:
            budget_id: ID do orçamento
            user_id: ID do usuário (para validação)
        
        Returns:
            True se deletado com sucesso, False caso contrário
        """
        budget = self.get_budget_by_id(budget_id, user_id)
        if not budget:
            return False
        
        self.db.delete(budget)
        self.db.commit()
        
        return True
    
    def calculate_spent_amount(
        self,
        budget_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> Decimal:
        """
        Calcula o valor gasto no período do orçamento.
        
        Busca todas as transações de despesas (expenses) pagas dentro
        do período do orçamento e na mesma categoria.
        
        Args:
            budget_id: ID do orçamento
            user_id: ID do usuário (para validação)
        
        Returns:
            Valor total gasto
        """
        budget = self.get_budget_by_id(budget_id, user_id)
        if not budget:
            return Decimal("0.00")
        
        # Buscar transações de despesas pagas no período
        query = self.db.query(func.coalesce(func.sum(Transaction.amount), Decimal("0.00"))).filter(
            Transaction.user_id == user_id,
            Transaction.type == TransactionType.EXPENSE,
            Transaction.status == TransactionStatus.PAID,
            Transaction.transaction_date >= budget.start_date,
            Transaction.transaction_date <= budget.end_date
        )
        
        # Se houver categoria definida, filtrar por categoria
        if budget.category_id:
            query = query.filter(Transaction.category_id == budget.category_id)
        
        # Se houver carteira definida, filtrar por carteira
        if budget.wallet_id:
            query = query.filter(Transaction.wallet_id == budget.wallet_id)
        
        spent = query.scalar() or Decimal("0.00")
        return spent
    
    def get_budget_with_spent(
        self,
        budget_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> Optional[dict]:
        """
        Retorna um orçamento com valores gastos calculados.
        
        Args:
            budget_id: ID do orçamento
            user_id: ID do usuário
        
        Returns:
            Dicionário com orçamento e valores calculados, ou None se não encontrado
        """
        budget = self.get_budget_by_id(budget_id, user_id)
        if not budget:
            return None
        
        spent_amount = self.calculate_spent_amount(budget_id, user_id)
        remaining_amount = budget.calculate_remaining_amount(float(spent_amount))
        percentage_used = budget.calculate_percentage_used(float(spent_amount))
        is_exceeded = float(spent_amount) > float(budget.amount)
        should_alert = budget.should_alert(float(spent_amount))
        
        return {
            "budget": budget,
            "spent_amount": spent_amount,
            "remaining_amount": Decimal(str(remaining_amount)),
            "percentage_used": percentage_used,
            "is_exceeded": is_exceeded,
            "should_alert": should_alert
        }
    
    def _update_budget_status(self, budget: Budget):
        """
        Atualiza o status do orçamento baseado em valores gastos.
        
        Args:
            budget: Objeto Budget a ser atualizado
        """
        spent = self.calculate_spent_amount(budget.id, budget.user_id)
        
        # Verificar se está no período
        today = date.today()
        if today > budget.end_date:
            budget.status = BudgetStatus.COMPLETED
        elif float(spent) > float(budget.amount):
            budget.status = BudgetStatus.EXCEEDED
        elif budget.status != BudgetStatus.ACTIVE:
            # Se estava marcado como exceeded mas não está mais
            if budget.status == BudgetStatus.EXCEEDED:
                budget.status = BudgetStatus.ACTIVE
    
    def get_active_budgets(
        self,
        user_id: uuid.UUID,
        category_id: Optional[uuid.UUID] = None
    ) -> List[Budget]:
        """
        Busca todos os orçamentos ativos do usuário.
        
        Args:
            user_id: ID do usuário
            category_id: Filtrar por categoria (opcional)
        
        Returns:
            Lista de orçamentos ativos
        """
        today = date.today()
        query = self.db.query(Budget).filter(
            Budget.user_id == user_id,
            Budget.is_active == True,
            Budget.status == BudgetStatus.ACTIVE,
            Budget.start_date <= today,
            Budget.end_date >= today
        )
        
        if category_id:
            query = query.filter(Budget.category_id == category_id)
        
        return query.order_by(Budget.end_date.asc()).all()
    
    def get_exceeded_budgets(
        self,
        user_id: uuid.UUID
    ) -> List[Budget]:
        """
        Busca todos os orçamentos excedidos do usuário.
        
        Args:
            user_id: ID do usuário
        
        Returns:
            Lista de orçamentos excedidos
        """
        return self.db.query(Budget).filter(
            Budget.user_id == user_id,
            Budget.status == BudgetStatus.EXCEEDED,
            Budget.is_active == True
        ).order_by(Budget.end_date.asc()).all()
    
    def get_budgets_summary(
        self,
        user_id: uuid.UUID
    ) -> dict:
        """
        Retorna um resumo de todos os orçamentos do usuário.
        
        Args:
            user_id: ID do usuário
        
        Returns:
            Dicionário com resumo dos orçamentos
        """
        budgets = self.get_user_budgets(user_id, include_expired=False)
        
        total_budgets = len(budgets)
        active_budgets = len([b for b in budgets if b.status == BudgetStatus.ACTIVE])
        exceeded_budgets = len([b for b in budgets if b.status == BudgetStatus.EXCEEDED])
        
        total_budgeted = sum(Decimal(str(b.amount)) for b in budgets)
        total_spent = sum(self.calculate_spent_amount(b.id, user_id) for b in budgets)
        total_remaining = total_budgeted - total_spent
        
        budgets_with_spent = []
        for budget in budgets:
            budget_data = self.get_budget_with_spent(budget.id, user_id)
            if budget_data:
                budgets_with_spent.append(budget_data)
        
        return {
            "total_budgets": total_budgets,
            "active_budgets": active_budgets,
            "exceeded_budgets": exceeded_budgets,
            "total_budgeted": total_budgeted,
            "total_spent": total_spent,
            "total_remaining": total_remaining,
            "budgets": budgets_with_spent
        }

