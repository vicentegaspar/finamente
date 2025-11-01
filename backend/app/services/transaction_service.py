"""
Serviço de transações financeiras.

Responsável pela lógica de negócio relacionada a transações,
incluindo CRUD completo, filtros avançados e atualização automática de saldo.
"""
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from typing import List, Optional
from datetime import date, datetime
from decimal import Decimal
import uuid

from app.models.transaction import (
    Transaction,
    TransactionType,
    TransactionStatus,
)
from app.models.wallet import Wallet
from app.schemas.transaction import TransactionCreate, TransactionUpdate, TransactionFilter
from app.services.wallet_service import WalletService


class TransactionService:
    """
    Serviço para gerenciamento de transações financeiras.
    
    Responsabilidades:
    - Criar, atualizar e deletar transações
    - Filtrar e buscar transações
    - Atualizar saldo da carteira automaticamente quando status = 'paid'
    """
    
    def __init__(self, db: Session):
        """
        Inicializa o serviço com uma sessão do banco de dados.
        
        Args:
            db: Sessão do SQLAlchemy
        """
        self.db = db
        self.wallet_service = WalletService(db)
    
    def create_transaction(
        self,
        transaction_data: TransactionCreate,
        user_id: uuid.UUID
    ) -> Transaction:
        """
        Cria uma nova transação financeira.
        
        Valida se a carteira pertence ao usuário antes de criar.
        Se a transação for do tipo 'paid', atualiza automaticamente
        o saldo da carteira.
        
        Args:
            transaction_data: Dados da transação a ser criada
            user_id: ID do usuário (para validação)
        
        Returns:
            Objeto Transaction criado
        
        Raises:
            ValueError: Se a carteira não pertencer ao usuário
        """
        # Validação: verificar se carteira pertence ao usuário
        wallet = self.wallet_service.get_wallet_by_id(
            transaction_data.wallet_id,
            user_id
        )
        if not wallet:
            raise ValueError("Carteira não encontrada ou não pertence ao usuário")
        
        # Criar transação
        transaction = Transaction(
            **transaction_data.model_dump()
        )
        
        self.db.add(transaction)
        self.db.commit()
        self.db.refresh(transaction)
        
        # Se transação já estiver paga, atualizar saldo da carteira
        if transaction.status == TransactionStatus.PAID:
            self._update_wallet_balance(transaction.wallet_id, transaction)
        
        return transaction
    
    def get_transaction_by_id(
        self,
        transaction_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> Optional[Transaction]:
        """
        Busca uma transação por ID, verificando se pertence ao usuário.
        
        Args:
            transaction_id: ID da transação
            user_id: ID do usuário
        
        Returns:
            Objeto Transaction se encontrado e pertencer ao usuário, None caso contrário
        """
        transaction = self.db.query(Transaction).filter(
            Transaction.id == transaction_id
        ).first()
        
        if not transaction:
            return None
        
        # Verificar se a carteira pertence ao usuário
        wallet = self.wallet_service.get_wallet_by_id(transaction.wallet_id, user_id)
        if not wallet:
            return None
        
        return transaction
    
    def get_user_transactions(
        self,
        user_id: uuid.UUID,
        filters: Optional[TransactionFilter] = None,
        skip: int = 0,
        limit: int = 100
    ) -> tuple[List[Transaction], int]:
        """
        Lista transações do usuário com filtros opcionais.
        
        Args:
            user_id: ID do usuário
            filters: Filtros opcionais
            skip: Número de registros para pular (paginação)
            limit: Número máximo de registros a retornar
        
        Returns:
            Tuple (lista de transações, total de registros)
        """
        # Buscar carteiras do usuário
        wallets = self.wallet_service.get_user_wallets(user_id)
        wallet_ids = [wallet.id for wallet in wallets]
        
        # Query base
        query = self.db.query(Transaction).filter(
            Transaction.wallet_id.in_(wallet_ids)
        )
        
        # Aplicar filtros
        if filters:
            if filters.wallet_id:
                query = query.filter(Transaction.wallet_id == filters.wallet_id)
            
            if filters.type:
                query = query.filter(Transaction.type == filters.type)
            
            if filters.category_id:
                query = query.filter(Transaction.category_id == filters.category_id)
            
            if filters.status:
                query = query.filter(Transaction.status == filters.status)
            
            if filters.start_date:
                query = query.filter(Transaction.due_date >= filters.start_date)
            
            if filters.end_date:
                query = query.filter(Transaction.due_date <= filters.end_date)
            
            if filters.min_value:
                query = query.filter(Transaction.value >= filters.min_value)
            
            if filters.max_value:
                query = query.filter(Transaction.value <= filters.max_value)
            
            if filters.tags:
                # Filtrar por tags (array contains)
                for tag in filters.tags:
                    query = query.filter(Transaction.tags.contains([tag]))
        
        # Contar total
        total = query.count()
        
        # Aplicar paginação e ordenação
        transactions = query.order_by(
            Transaction.due_date.desc(),
            Transaction.created_at.desc()
        ).offset(skip).limit(limit).all()
        
        return transactions, total
    
    def update_transaction(
        self,
        transaction_id: uuid.UUID,
        transaction_data: TransactionUpdate,
        user_id: uuid.UUID
    ) -> Optional[Transaction]:
        """
        Atualiza uma transação.
        
        Se o status mudar para 'paid', atualiza o saldo da carteira.
        
        Args:
            transaction_id: ID da transação
            transaction_data: Dados a serem atualizados
            user_id: ID do usuário (para validação)
        
        Returns:
            Objeto Transaction atualizado ou None se não encontrado
        """
        transaction = self.get_transaction_by_id(transaction_id, user_id)
        if not transaction:
            return None
        
        old_status = transaction.status
        
        update_data = transaction_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(transaction, field, value)
        
        self.db.commit()
        self.db.refresh(transaction)
        
        # Se status mudou para 'paid', atualizar saldo
        if old_status != TransactionStatus.PAID and transaction.status == TransactionStatus.PAID:
            self._update_wallet_balance(transaction.wallet_id, transaction)
        
        return transaction
    
    def delete_transaction(
        self,
        transaction_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> bool:
        """
        Deleta uma transação.
        
        Se a transação estava paga, ajusta o saldo da carteira.
        
        Args:
            transaction_id: ID da transação
            user_id: ID do usuário (para validação)
        
        Returns:
            True se deletado com sucesso, False caso contrário
        """
        transaction = self.get_transaction_by_id(transaction_id, user_id)
        if not transaction:
            return False
        
        was_paid = transaction.status == TransactionStatus.PAID
        
        self.db.delete(transaction)
        self.db.commit()
        
        # Se estava paga, ajustar saldo (reverter)
        if was_paid:
            self._reverse_wallet_balance(transaction.wallet_id, transaction)
        
        return True
    
    def mark_as_paid(
        self,
        transaction_id: uuid.UUID,
        user_id: uuid.UUID,
        paid_date: Optional[date] = None
    ) -> Optional[Transaction]:
        """
        Marca uma transação como paga.
        
        Atualiza automaticamente o saldo da carteira.
        
        Args:
            transaction_id: ID da transação
            user_id: ID do usuário (para validação)
            paid_date: Data de pagamento (opcional, usa data atual se não fornecido)
        
        Returns:
            Objeto Transaction atualizado ou None se não encontrado
        """
        transaction = self.get_transaction_by_id(transaction_id, user_id)
        if not transaction:
            return None
        
        if transaction.status == TransactionStatus.PAID:
            return transaction  # Já está paga
        
        transaction.status = TransactionStatus.PAID
        transaction.paid_date = paid_date or date.today()
        
        self.db.commit()
        self.db.refresh(transaction)
        
        # Atualizar saldo da carteira
        self._update_wallet_balance(transaction.wallet_id, transaction)
        
        return transaction
    
    def _update_wallet_balance(
        self,
        wallet_id: uuid.UUID,
        transaction: Transaction
    ) -> None:
        """
        Atualiza o saldo da carteira baseado em uma transação.
        
        Este método é privado e é chamado automaticamente quando
        uma transação é marcada como paga.
        
        Args:
            wallet_id: ID da carteira
            transaction: Objeto Transaction que afeta o saldo
        """
        # O saldo é calculado dinamicamente, não precisa atualizar
        # um campo específico. Esta função pode ser usada para
        # logging ou notificações futuras.
        pass
    
    def _reverse_wallet_balance(
        self,
        wallet_id: uuid.UUID,
        transaction: Transaction
    ) -> None:
        """
        Reverte o saldo da carteira quando uma transação paga é deletada.
        
        Args:
            wallet_id: ID da carteira
            transaction: Objeto Transaction que foi deletada
        """
        # Similar ao _update_wallet_balance, usado para logging
        pass

