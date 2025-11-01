"""
Serviço de empréstimos.

Responsável pela lógica de negócio relacionada a empréstimos,
incluindo CRUD completo e cálculos relacionados.
"""
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid
from decimal import Decimal

from app.models.loan import Loan, LoanStatus, LoanDirection
from app.schemas.loan import LoanCreate, LoanUpdate


class LoanService:
    """
    Serviço para gerenciamento de empréstimos.
    
    Responsabilidades:
    - Criar, atualizar e deletar empréstimos
    - Calcular valores restantes e próximos pagamentos
    - Gerenciar empréstimos do usuário
    """
    
    def __init__(self, db: Session):
        """
        Inicializa o serviço com uma sessão do banco de dados.
        
        Args:
            db: Sessão do SQLAlchemy
        """
        self.db = db
    
    def create_loan(
        self,
        loan_data: LoanCreate,
        user_id: uuid.UUID
    ) -> Loan:
        """
        Cria um novo empréstimo para o usuário.
        
        Args:
            loan_data: Dados do empréstimo a ser criado
            user_id: ID do usuário proprietário
        
        Returns:
            Objeto Loan criado
        """
        loan = Loan(
            user_id=user_id,
            **loan_data.model_dump()
        )
        
        self.db.add(loan)
        self.db.commit()
        self.db.refresh(loan)
        
        return loan
    
    def get_loan_by_id(
        self,
        loan_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> Optional[Loan]:
        """
        Busca um empréstimo por ID, verificando se pertence ao usuário.
        
        Args:
            loan_id: ID do empréstimo
            user_id: ID do usuário
        
        Returns:
            Objeto Loan se encontrado e pertencer ao usuário, None caso contrário
        """
        return self.db.query(Loan).filter(
            Loan.id == loan_id,
            Loan.user_id == user_id
        ).first()
    
    def get_user_loans(
        self,
        user_id: uuid.UUID,
        direction: Optional[LoanDirection] = None,
        status: Optional[LoanStatus] = None,
        is_active: Optional[bool] = None
    ) -> List[Loan]:
        """
        Lista todos os empréstimos de um usuário.
        
        Args:
            user_id: ID do usuário
            direction: Filtrar por direção (opcional)
            status: Filtrar por status (opcional)
            is_active: Filtrar por ativo/inativo (opcional)
        
        Returns:
            Lista de empréstimos do usuário
        """
        query = self.db.query(Loan).filter(Loan.user_id == user_id)
        
        if direction is not None:
            query = query.filter(Loan.direction == direction)
        
        if status is not None:
            query = query.filter(Loan.status == status)
        
        if is_active is not None:
            query = query.filter(Loan.is_active == is_active)
        
        return query.all()
    
    def update_loan(
        self,
        loan_id: uuid.UUID,
        loan_data: LoanUpdate,
        user_id: uuid.UUID
    ) -> Optional[Loan]:
        """
        Atualiza um empréstimo.
        
        Args:
            loan_id: ID do empréstimo
            loan_data: Dados a serem atualizados
            user_id: ID do usuário (para validação)
        
        Returns:
            Objeto Loan atualizado ou None se não encontrado
        
        Raises:
            ValueError: Se o empréstimo não pertencer ao usuário
        """
        loan = self.get_loan_by_id(loan_id, user_id)
        if not loan:
            return None
        
        update_data = loan_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(loan, field, value)
        
        # Atualizar status automaticamente baseado no saldo
        if loan.current_balance <= Decimal("0.00"):
            loan.status = LoanStatus.PAID
        
        self.db.commit()
        self.db.refresh(loan)
        
        return loan
    
    def delete_loan(
        self,
        loan_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> bool:
        """
        Deleta um empréstimo.
        
        Args:
            loan_id: ID do empréstimo
            user_id: ID do usuário (para validação)
        
        Returns:
            True se deletado com sucesso, False caso contrário
        """
        loan = self.get_loan_by_id(loan_id, user_id)
        if not loan:
            return False
        
        self.db.delete(loan)
        self.db.commit()
        
        return True
    
    def calculate_remaining_amount(self, loan_id: uuid.UUID) -> Decimal:
        """
        Calcula o valor restante do empréstimo.
        
        Valor restante = Saldo atual (já representa o que falta pagar/receber)
        
        Args:
            loan_id: ID do empréstimo
        
        Returns:
            Valor restante
        """
        loan = self.db.query(Loan).filter(
            Loan.id == loan_id
        ).first()
        
        if not loan:
            return Decimal("0.00")
        
        return loan.current_balance
    
    def calculate_total_paid(self, loan_id: uuid.UUID) -> Decimal:
        """
        Calcula o total já pago/recebido do empréstimo.
        
        Total pago/recebido = Valor total - Saldo atual
        
        Args:
            loan_id: ID do empréstimo
        
        Returns:
            Total pago/recebido
        """
        loan = self.db.query(Loan).filter(
            Loan.id == loan_id
        ).first()
        
        if not loan:
            return Decimal("0.00")
        
        total_paid = loan.total_amount - loan.current_balance
        return max(total_paid, Decimal("0.00"))
    
    def calculate_progress_percentage(self, loan_id: uuid.UUID) -> float:
        """
        Calcula a porcentagem de progresso no pagamento do empréstimo.
        
        Progresso = (Total pago/recebido / Valor total) * 100
        
        Args:
            loan_id: ID do empréstimo
        
        Returns:
            Porcentagem de progresso (0-100)
        """
        loan = self.db.query(Loan).filter(
            Loan.id == loan_id
        ).first()
        
        if not loan or loan.total_amount == Decimal("0.00"):
            return 0.0
        
        total_paid = self.calculate_total_paid(loan_id)
        progress = (total_paid / loan.total_amount) * 100
        
        return min(progress, 100.0)

