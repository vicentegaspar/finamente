"""
Serviço de contas a pagar (Bills).

Responsável pela lógica de negócio relacionada a contas,
incluindo CRUD completo e cálculos relacionados.
"""
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from typing import List, Optional
import uuid
from decimal import Decimal
from datetime import date, timedelta

from app.models.bill import Bill, BillStatus, BillType
from app.schemas.bill import BillCreate, BillUpdate, BillPayRequest


class BillService:
    """
    Serviço para gerenciamento de contas a pagar.
    
    Responsabilidades:
    - Criar, atualizar e deletar contas
    - Marcar contas como pagas
    - Buscar contas vencidas e próximas
    - Calcular valores restantes
    """
    
    def __init__(self, db: Session):
        """
        Inicializa o serviço com uma sessão do banco de dados.
        
        Args:
            db: Sessão do SQLAlchemy
        """
        self.db = db
    
    def create_bill(
        self,
        bill_data: BillCreate,
        user_id: uuid.UUID
    ) -> Bill:
        """
        Cria uma nova conta para o usuário.
        
        Args:
            bill_data: Dados da conta a ser criada
            user_id: ID do usuário proprietário
        
        Returns:
            Objeto Bill criado
        """
        bill = Bill(
            user_id=user_id,
            **bill_data.model_dump()
        )
        
        # Se for recorrente, calcular próxima data de vencimento
        if bill.is_recurring and bill.recurrence_frequency:
            bill._calculate_next_due_date()
        
        # Verificar se está vencida
        if bill.due_date < date.today() and bill.status == BillStatus.PENDING:
            bill.status = BillStatus.OVERDUE
        
        self.db.add(bill)
        self.db.commit()
        self.db.refresh(bill)
        
        return bill
    
    def get_bill_by_id(
        self,
        bill_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> Optional[Bill]:
        """
        Busca uma conta por ID, verificando se pertence ao usuário.
        
        Args:
            bill_id: ID da conta
            user_id: ID do usuário
        
        Returns:
            Objeto Bill se encontrado e pertencer ao usuário, None caso contrário
        """
        return self.db.query(Bill).filter(
            Bill.id == bill_id,
            Bill.user_id == user_id
        ).first()
    
    def get_user_bills(
        self,
        user_id: uuid.UUID,
        status: Optional[BillStatus] = None,
        bill_type: Optional[BillType] = None,
        wallet_id: Optional[uuid.UUID] = None,
        overdue: Optional[bool] = None,
        is_active: Optional[bool] = None
    ) -> List[Bill]:
        """
        Lista todas as contas de um usuário.
        
        Args:
            user_id: ID do usuário
            status: Filtrar por status (opcional)
            bill_type: Filtrar por tipo (opcional)
            wallet_id: Filtrar por carteira (opcional)
            overdue: Filtrar por vencidas (opcional)
            is_active: Filtrar por ativo/inativo (opcional)
        
        Returns:
            Lista de contas do usuário
        """
        query = self.db.query(Bill).filter(Bill.user_id == user_id)
        
        if status is not None:
            query = query.filter(Bill.status == status)
        
        if bill_type is not None:
            query = query.filter(Bill.bill_type == bill_type)
        
        if wallet_id is not None:
            query = query.filter(Bill.wallet_id == wallet_id)
        
        if overdue is not None:
            if overdue:
                # Contas vencidas: status pending ou overdue e due_date < hoje
                today = date.today()
                query = query.filter(
                    and_(
                        Bill.due_date < today,
                        or_(
                            Bill.status == BillStatus.PENDING,
                            Bill.status == BillStatus.OVERDUE
                        )
                    )
                )
        
        if is_active is not None:
            query = query.filter(Bill.is_active == is_active)
        
        return query.order_by(Bill.due_date.asc()).all()
    
    def update_bill(
        self,
        bill_id: uuid.UUID,
        bill_data: BillUpdate,
        user_id: uuid.UUID
    ) -> Optional[Bill]:
        """
        Atualiza uma conta.
        
        Args:
            bill_id: ID da conta
            bill_data: Dados a serem atualizados
            user_id: ID do usuário (para validação)
        
        Returns:
            Objeto Bill atualizado ou None se não encontrado
        """
        bill = self.get_bill_by_id(bill_id, user_id)
        if not bill:
            return None
        
        update_data = bill_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(bill, field, value)
        
        # Atualizar status automaticamente baseado em valores e datas
        if bill.paid_amount >= bill.amount:
            bill.status = BillStatus.PAID
            if not bill.paid_date:
                bill.paid_date = date.today()
        elif bill.due_date < date.today() and bill.status == BillStatus.PENDING:
            bill.status = BillStatus.OVERDUE
        
        # Se virou recorrente, calcular próxima data
        if bill.is_recurring and bill.recurrence_frequency and not bill.next_due_date:
            bill._calculate_next_due_date()
        
        self.db.commit()
        self.db.refresh(bill)
        
        return bill
    
    def delete_bill(
        self,
        bill_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> bool:
        """
        Deleta uma conta.
        
        Args:
            bill_id: ID da conta
            user_id: ID do usuário (para validação)
        
        Returns:
            True se deletado com sucesso, False caso contrário
        """
        bill = self.get_bill_by_id(bill_id, user_id)
        if not bill:
            return False
        
        self.db.delete(bill)
        self.db.commit()
        
        return True
    
    def mark_as_paid(
        self,
        bill_id: uuid.UUID,
        pay_request: BillPayRequest,
        user_id: uuid.UUID,
        create_transaction: bool = False
    ) -> Optional[Bill]:
        """
        Marca uma conta como paga.
        
        Args:
            bill_id: ID da conta
            pay_request: Dados do pagamento
            user_id: ID do usuário (para validação)
            create_transaction: Se True, cria uma transação automaticamente
        
        Returns:
            Objeto Bill atualizado ou None se não encontrado
        """
        bill = self.get_bill_by_id(bill_id, user_id)
        if not bill:
            return None
        
        paid_amount = pay_request.paid_amount if pay_request.paid_amount is not None else bill.amount
        paid_date = pay_request.paid_date if pay_request.paid_date is not None else date.today()
        
        bill.mark_as_paid(float(paid_amount), paid_date)
        
        # Se for recorrente, criar próxima conta
        if bill.is_recurring and bill.recurrence_frequency:
            # Criar nova conta recorrente para o próximo período
            next_bill = Bill(
                user_id=bill.user_id,
                wallet_id=bill.wallet_id,
                category_id=bill.category_id,
                name=bill.name,
                description=bill.description,
                bill_type=bill.bill_type,
                amount=bill.amount,
                paid_amount=Decimal("0.00"),
                due_date=bill.next_due_date,
                reminder_date=bill.reminder_date,
                is_recurring=bill.is_recurring,
                recurrence_frequency=bill.recurrence_frequency,
                status=BillStatus.PENDING,
                is_active=bill.is_active
            )
            next_bill._calculate_next_due_date()
            self.db.add(next_bill)
        
        # TODO: Criar transação se create_transaction for True
        # Isso seria implementado integrando com TransactionService
        
        self.db.commit()
        self.db.refresh(bill)
        
        return bill
    
    def get_overdue_bills(
        self,
        user_id: uuid.UUID
    ) -> List[Bill]:
        """
        Busca todas as contas vencidas do usuário.
        
        Args:
            user_id: ID do usuário
        
        Returns:
            Lista de contas vencidas
        """
        today = date.today()
        return self.db.query(Bill).filter(
            Bill.user_id == user_id,
            Bill.due_date < today,
            or_(
                Bill.status == BillStatus.PENDING,
                Bill.status == BillStatus.OVERDUE
            ),
            Bill.is_active == True
        ).order_by(Bill.due_date.asc()).all()
    
    def get_upcoming_bills(
        self,
        user_id: uuid.UUID,
        days: int = 7
    ) -> List[Bill]:
        """
        Busca contas com vencimento nos próximos N dias.
        
        Args:
            user_id: ID do usuário
            days: Número de dias à frente para buscar (padrão: 7)
        
        Returns:
            Lista de contas próximas
        """
        today = date.today()
        end_date = today + timedelta(days=days)
        
        return self.db.query(Bill).filter(
            Bill.user_id == user_id,
            Bill.due_date >= today,
            Bill.due_date <= end_date,
            or_(
                Bill.status == BillStatus.PENDING,
                Bill.status == BillStatus.OVERDUE
            ),
            Bill.is_active == True
        ).order_by(Bill.due_date.asc()).all()
    
    def calculate_remaining_amount(self, bill_id: uuid.UUID) -> Decimal:
        """
        Calcula o valor restante da conta.
        
        Args:
            bill_id: ID da conta
        
        Returns:
            Valor restante
        """
        bill = self.db.query(Bill).filter(
            Bill.id == bill_id
        ).first()
        
        if not bill:
            return Decimal("0.00")
        
        return bill.remaining_amount

