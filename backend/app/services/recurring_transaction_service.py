"""
Serviço de transações recorrentes.

Responsável pela lógica de negócio relacionada a transações recorrentes,
incluindo CRUD completo, geração automática de transações e gerenciamento
de status (pausar/resumir).
"""
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from typing import List, Optional, Tuple
import uuid
from datetime import date, timedelta
from decimal import Decimal
from dateutil.relativedelta import relativedelta

from app.models.recurring_transaction import RecurringTransaction, RecurringStatus
from app.models.transaction import Transaction, TransactionStatus
from app.schemas.recurring_transaction import (
    RecurringTransactionCreate,
    RecurringTransactionUpdate,
    RecurringTransactionOccurrence
)
from app.services.wallet_service import WalletService


class RecurringTransactionService:
    """
    Serviço para gerenciamento de transações recorrentes.
    
    Responsabilidades:
    - Criar, atualizar e deletar transações recorrentes
    - Gerar transações automaticamente a partir de templates
    - Obter ocorrências futuras
    - Gerenciar status (pausar/resumir)
    """
    
    def __init__(self, db: Session):
        """
        Inicializa o serviço com uma sessão do banco de dados.
        
        Args:
            db: Sessão do SQLAlchemy
        """
        self.db = db
        self.wallet_service = WalletService(db)
    
    def create_recurring_transaction(
        self,
        recurring_data: RecurringTransactionCreate,
        user_id: uuid.UUID
    ) -> RecurringTransaction:
        """
        Cria uma nova transação recorrente.
        
        Valida se a carteira pertence ao usuário antes de criar.
        Calcula automaticamente a próxima data de vencimento.
        
        Args:
            recurring_data: Dados da transação recorrente a ser criada
            user_id: ID do usuário (para validação)
        
        Returns:
            Objeto RecurringTransaction criado
        
        Raises:
            ValueError: Se a carteira não pertencer ao usuário
        """
        # Validação: verificar se carteira pertence ao usuário
        wallet = self.wallet_service.get_wallet_by_id(
            recurring_data.wallet_id,
            user_id
        )
        if not wallet:
            raise ValueError("Carteira não encontrada ou não pertence ao usuário")
        
        # Criar transação recorrente
        recurring = RecurringTransaction(
            user_id=user_id,
            status=RecurringStatus.ACTIVE,
            **recurring_data.model_dump()
        )
        
        # Calcular próxima data de vencimento
        recurring.next_due_date = recurring.calculate_next_due_date()
        
        self.db.add(recurring)
        self.db.commit()
        self.db.refresh(recurring)
        
        return recurring
    
    def get_recurring_transaction_by_id(
        self,
        recurring_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> Optional[RecurringTransaction]:
        """
        Busca uma transação recorrente por ID, verificando se pertence ao usuário.
        
        Args:
            recurring_id: ID da transação recorrente
            user_id: ID do usuário
        
        Returns:
            Objeto RecurringTransaction se encontrado e pertencer ao usuário, None caso contrário
        """
        return self.db.query(RecurringTransaction).filter(
            RecurringTransaction.id == recurring_id,
            RecurringTransaction.user_id == user_id
        ).first()
    
    def get_user_recurring_transactions(
        self,
        user_id: uuid.UUID,
        status: Optional[RecurringStatus] = None,
        wallet_id: Optional[uuid.UUID] = None
    ) -> List[RecurringTransaction]:
        """
        Lista todas as transações recorrentes de um usuário.
        
        Args:
            user_id: ID do usuário
            status: Filtrar por status (opcional)
            wallet_id: Filtrar por carteira (opcional)
        
        Returns:
            Lista de transações recorrentes do usuário
        """
        query = self.db.query(RecurringTransaction).filter(
            RecurringTransaction.user_id == user_id
        )
        
        if status is not None:
            query = query.filter(RecurringTransaction.status == status)
        
        if wallet_id is not None:
            query = query.filter(RecurringTransaction.wallet_id == wallet_id)
        
        return query.order_by(
            RecurringTransaction.next_due_date.asc(),
            RecurringTransaction.created_at.desc()
        ).all()
    
    def update_recurring_transaction(
        self,
        recurring_id: uuid.UUID,
        recurring_data: RecurringTransactionUpdate,
        user_id: uuid.UUID
    ) -> Optional[RecurringTransaction]:
        """
        Atualiza uma transação recorrente.
        
        Recalcula a próxima data de vencimento se necessário.
        
        Args:
            recurring_id: ID da transação recorrente
            recurring_data: Dados a serem atualizados
            user_id: ID do usuário (para validação)
        
        Returns:
            Objeto RecurringTransaction atualizado ou None se não encontrado
        """
        recurring = self.get_recurring_transaction_by_id(recurring_id, user_id)
        if not recurring:
            return None
        
        update_data = recurring_data.model_dump(exclude_unset=True)
        
        # Validar carteira se for atualizada
        if 'wallet_id' in update_data:
            wallet = self.wallet_service.get_wallet_by_id(
                update_data['wallet_id'],
                user_id
            )
            if not wallet:
                raise ValueError("Carteira não encontrada ou não pertence ao usuário")
        
        # Atualizar campos
        for field, value in update_data.items():
            setattr(recurring, field, value)
        
        # Recalcular próxima data se campos relevantes foram atualizados
        if any(field in update_data for field in ['frequency', 'start_date', 'end_date', 
                                                   'day_of_month', 'day_of_week', 'status']):
            recurring.next_due_date = recurring.calculate_next_due_date()
        
        self.db.commit()
        self.db.refresh(recurring)
        
        return recurring
    
    def delete_recurring_transaction(
        self,
        recurring_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> bool:
        """
        Deleta (cancela) uma transação recorrente.
        
        Em vez de deletar fisicamente, marca como CANCELLED.
        As transações já geradas não são afetadas.
        
        Args:
            recurring_id: ID da transação recorrente
            user_id: ID do usuário (para validação)
        
        Returns:
            True se deletado com sucesso, False caso contrário
        """
        recurring = self.get_recurring_transaction_by_id(recurring_id, user_id)
        if not recurring:
            return False
        
        recurring.status = RecurringStatus.CANCELLED
        recurring.next_due_date = None
        
        self.db.commit()
        
        return True
    
    def pause_recurring_transaction(
        self,
        recurring_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> Optional[RecurringTransaction]:
        """
        Pausa uma transação recorrente.
        
        Args:
            recurring_id: ID da transação recorrente
            user_id: ID do usuário (para validação)
        
        Returns:
            Objeto RecurringTransaction atualizado ou None se não encontrado
        """
        recurring = self.get_recurring_transaction_by_id(recurring_id, user_id)
        if not recurring:
            return None
        
        if recurring.status == RecurringStatus.ACTIVE:
            recurring.status = RecurringStatus.PAUSED
        
        self.db.commit()
        self.db.refresh(recurring)
        
        return recurring
    
    def resume_recurring_transaction(
        self,
        recurring_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> Optional[RecurringTransaction]:
        """
        Resume uma transação recorrente pausada.
        
        Recalcula a próxima data de vencimento.
        
        Args:
            recurring_id: ID da transação recorrente
            user_id: ID do usuário (para validação)
        
        Returns:
            Objeto RecurringTransaction atualizado ou None se não encontrado
        """
        recurring = self.get_recurring_transaction_by_id(recurring_id, user_id)
        if not recurring:
            return None
        
        if recurring.status == RecurringStatus.PAUSED:
            recurring.status = RecurringStatus.ACTIVE
            recurring.next_due_date = recurring.calculate_next_due_date()
        
        self.db.commit()
        self.db.refresh(recurring)
        
        return recurring
    
    def get_upcoming_occurrences(
        self,
        recurring_id: uuid.UUID,
        user_id: uuid.UUID,
        limit: int = 10,
        end_date: Optional[date] = None
    ) -> List[RecurringTransactionOccurrence]:
        """
        Retorna lista de próximas ocorrências de uma transação recorrente.
        
        Args:
            recurring_id: ID da transação recorrente
            user_id: ID do usuário (para validação)
            limit: Número máximo de ocorrências a retornar
            end_date: Data limite para buscar ocorrências (opcional)
        
        Returns:
            Lista de ocorrências futuras
        """
        recurring = self.get_recurring_transaction_by_id(recurring_id, user_id)
        if not recurring:
            return []
        
        if recurring.status != RecurringStatus.ACTIVE:
            return []
        
        occurrences = []
        current_date = date.today()
        reference_date = recurring.last_generated_date or recurring.start_date
        
        if reference_date < current_date:
            reference_date = current_date
        
        # Determinar data limite
        max_date = end_date
        if max_date is None:
            max_date = current_date + relativedelta(months=6)  # 6 meses por padrão
        
        if recurring.end_date and recurring.end_date < max_date:
            max_date = recurring.end_date
        
        generated_dates = set(
            self.db.query(Transaction.due_date)
            .filter(
                Transaction.recurring_transaction_id == recurring_id
            )
            .distinct()
            .all()
        )
        generated_dates = {d[0] for d in generated_dates if d[0]}
        
        next_date = recurring.calculate_next_due_date(reference_date)
        count = 0
        
        while next_date and count < limit and next_date <= max_date:
            will_be_generated = next_date not in generated_dates
            
            occurrences.append(
                RecurringTransactionOccurrence(
                    due_date=next_date,
                    value=recurring.value,
                    description=recurring.description,
                    will_be_generated=will_be_generated
                )
            )
            
            count += 1
            # Calcular próxima data
            next_date = recurring.calculate_next_due_date(next_date + timedelta(days=1))
        
        return occurrences
    
    def generate_transactions(
        self,
        recurring_id: uuid.UUID,
        user_id: uuid.UUID,
        months_ahead: int = 3,
        force: bool = False
    ) -> Tuple[int, List[Transaction]]:
        """
        Gera transações a partir de uma transação recorrente.
        
        Args:
            recurring_id: ID da transação recorrente
            user_id: ID do usuário (para validação)
            months_ahead: Número de meses à frente para gerar transações
            force: Se True, regenera transações já existentes
        
        Returns:
            Tuple (número de transações geradas, lista de transações geradas)
        """
        recurring = self.get_recurring_transaction_by_id(recurring_id, user_id)
        if not recurring:
            return (0, [])
        
        if recurring.status != RecurringStatus.ACTIVE:
            return (0, [])
        
        generated_count = 0
        generated_transactions = []
        
        current_date = date.today()
        reference_date = recurring.last_generated_date or recurring.start_date
        
        if reference_date < current_date:
            reference_date = current_date
        
        end_date = current_date + relativedelta(months=months_ahead)
        if recurring.end_date and recurring.end_date < end_date:
            end_date = recurring.end_date
        
        # Buscar transações já geradas para evitar duplicatas
        existing_transactions = {
            (t.due_date, t.wallet_id): t.id
            for t in self.db.query(Transaction)
            .filter(Transaction.recurring_transaction_id == recurring_id)
            .all()
        }
        
        next_date = recurring.calculate_next_due_date(reference_date)
        last_generated = recurring.last_generated_date
        
        while next_date and next_date <= end_date:
            # Verificar se já existe
            key = (next_date, recurring.wallet_id)
            if key in existing_transactions:
                if not force:
                    # Pular se já existe e não forçar
                    next_date = recurring.calculate_next_due_date(next_date + timedelta(days=1))
                    continue
                else:
                    # Deletar transação existente para regenerar
                    existing_id = existing_transactions[key]
                    existing = self.db.query(Transaction).filter(Transaction.id == existing_id).first()
                    if existing:
                        self.db.delete(existing)
            
            # Criar nova transação
            transaction = Transaction(
                wallet_id=recurring.wallet_id,
                category_id=recurring.category_id,
                subcategory_id=recurring.subcategory_id,
                type=recurring.type,
                classification=recurring.classification,
                value=recurring.value,
                description=recurring.description,
                notes=recurring.notes,
                due_date=next_date,
                status=TransactionStatus.PENDING,
                is_recurring=True,
                recurrence_frequency=recurring.frequency,
                recurring_transaction_id=recurring.id
            )
            
            self.db.add(transaction)
            generated_transactions.append(transaction)
            generated_count += 1
            
            if not last_generated or next_date > last_generated:
                last_generated = next_date
            
            # Calcular próxima data
            next_date = recurring.calculate_next_due_date(next_date + timedelta(days=1))
        
        # Atualizar last_generated_date e next_due_date
        if last_generated:
            recurring.last_generated_date = last_generated
            recurring.next_due_date = recurring.calculate_next_due_date(
                last_generated + timedelta(days=1)
            )
        
        self.db.commit()
        
        # Refresh das transações geradas
        for transaction in generated_transactions:
            self.db.refresh(transaction)
        
        return (generated_count, generated_transactions)

