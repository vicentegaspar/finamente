"""
Serviço de relatórios financeiros.

Responsável pelos cálculos e agregações para o dashboard,
incluindo receitas, despesas, saldos, evolução temporal e distribuições.
"""
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from typing import List, Dict, Optional
from datetime import date, datetime, timedelta
from decimal import Decimal
import uuid

from app.models.transaction import Transaction, TransactionType, TransactionStatus
from app.models.wallet import Wallet
from app.models.category import Category
from app.services.wallet_service import WalletService


class ReportService:
    """
    Serviço para geração de relatórios e cálculos do dashboard.
    
    Responsabilidades:
    - Calcular receitas e despesas totais
    - Gerar evolução temporal
    - Distribuição por categoria
    - Próximos vencimentos
    - Itens vencidos
    """
    
    def __init__(self, db: Session):
        """
        Inicializa o serviço com uma sessão do banco de dados.
        
        Args:
            db: Sessão do SQLAlchemy
        """
        self.db = db
        self.wallet_service = WalletService(db)
    
    def get_summary(
        self,
        user_id: uuid.UUID,
        wallet_id: Optional[uuid.UUID] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> Dict:
        """
        Calcula resumo geral do dashboard.
        
        Args:
            user_id: ID do usuário
            wallet_id: ID da carteira (opcional, filtra por carteira)
            start_date: Data inicial (opcional)
            end_date: Data final (opcional)
        
        Returns:
            Dicionário com receitas, despesas, saldo e saldo das carteiras
        """
        # Buscar carteiras do usuário
        if wallet_id:
            wallet = self.wallet_service.get_wallet_by_id(wallet_id, user_id)
            wallets = [wallet] if wallet else []
        else:
            wallets = self.wallet_service.get_user_wallets(user_id)
        
        wallet_ids = [wallet.id for wallet in wallets]
        
        # Query base para transações pagas
        query = self.db.query(Transaction).filter(
            Transaction.wallet_id.in_(wallet_ids),
            Transaction.status == TransactionStatus.PAID
        )
        
        # Filtrar por período se fornecido
        if start_date:
            query = query.filter(Transaction.paid_date >= start_date)
        if end_date:
            query = query.filter(Transaction.paid_date <= end_date)
        
        # Calcular receitas e despesas
        incomes = query.filter(Transaction.type == TransactionType.INCOME).all()
        expenses = query.filter(Transaction.type == TransactionType.EXPENSE).all()
        
        total_income = sum(t.value for t in incomes) if incomes else Decimal("0.00")
        total_expense = sum(t.value for t in expenses) if expenses else Decimal("0.00")
        balance = total_income - total_expense
        
        # Calcular saldo das carteiras
        wallets_balance = {}
        for wallet in wallets:
            wallets_balance[str(wallet.id)] = {
                "name": wallet.name,
                "balance": self.wallet_service.calculate_balance(wallet.id)
            }
        
        return {
            "total_income": total_income,
            "total_expense": total_expense,
            "balance": balance,
            "wallets_balance": wallets_balance,
            "period": {
                "start_date": start_date.isoformat() if start_date else None,
                "end_date": end_date.isoformat() if end_date else None,
            }
        }
    
    def get_evolution(
        self,
        user_id: uuid.UUID,
        wallet_id: Optional[uuid.UUID] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        group_by: str = "month"
    ) -> List[Dict]:
        """
        Calcula evolução temporal de receitas e despesas.
        
        Args:
            user_id: ID do usuário
            wallet_id: ID da carteira (opcional)
            start_date: Data inicial
            end_date: Data final
            group_by: Agrupar por 'day', 'week', 'month' ou 'year'
        
        Returns:
            Lista de dicionários com evolução temporal
        """
        # Buscar carteiras
        if wallet_id:
            wallet = self.wallet_service.get_wallet_by_id(wallet_id, user_id)
            wallet_ids = [wallet.id] if wallet else []
        else:
            wallets = self.wallet_service.get_user_wallets(user_id)
            wallet_ids = [wallet.id for wallet in wallets]
        
        if not wallet_ids:
            return []
        
        query = self.db.query(Transaction).filter(
            Transaction.wallet_id.in_(wallet_ids),
            Transaction.status == TransactionStatus.PAID
        )
        
        if start_date:
            query = query.filter(Transaction.paid_date >= start_date)
        if end_date:
            query = query.filter(Transaction.paid_date <= end_date)
        
        # Agrupar por período
        if group_by == "day":
            date_format = func.date_trunc("day", Transaction.paid_date)
        elif group_by == "week":
            date_format = func.date_trunc("week", Transaction.paid_date)
        elif group_by == "month":
            date_format = func.date_trunc("month", Transaction.paid_date)
        elif group_by == "year":
            date_format = func.date_trunc("year", Transaction.paid_date)
        else:
            date_format = func.date_trunc("month", Transaction.paid_date)
        
        # Agregar receitas e despesas por período
        income_query = query.filter(Transaction.type == TransactionType.INCOME)
        expense_query = query.filter(Transaction.type == TransactionType.EXPENSE)
        
        income_results = income_query.with_entities(
            date_format.label("period"),
            func.sum(Transaction.value).label("total")
        ).group_by("period").all()
        
        expense_results = expense_query.with_entities(
            date_format.label("period"),
            func.sum(Transaction.value).label("total")
        ).group_by("period").all()
        
        # Combinar resultados
        evolution = {}
        for period, total in income_results:
            period_str = str(period)
            if period_str not in evolution:
                evolution[period_str] = {"period": period_str, "income": Decimal("0.00"), "expense": Decimal("0.00")}
            evolution[period_str]["income"] = total or Decimal("0.00")
        
        for period, total in expense_results:
            period_str = str(period)
            if period_str not in evolution:
                evolution[period_str] = {"period": period_str, "income": Decimal("0.00"), "expense": Decimal("0.00")}
            evolution[period_str]["expense"] = total or Decimal("0.00")
        
        return sorted(list(evolution.values()), key=lambda x: x["period"])
    
    def get_category_distribution(
        self,
        user_id: uuid.UUID,
        wallet_id: Optional[uuid.UUID] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        transaction_type: Optional[TransactionType] = None
    ) -> List[Dict]:
        """
        Calcula distribuição de transações por categoria.
        
        Args:
            user_id: ID do usuário
            wallet_id: ID da carteira (opcional)
            start_date: Data inicial (opcional)
            end_date: Data final (opcional)
            transaction_type: Filtrar por tipo (income/expense)
        
        Returns:
            Lista de dicionários com distribuição por categoria
        """
        # Buscar carteiras
        if wallet_id:
            wallet = self.wallet_service.get_wallet_by_id(wallet_id, user_id)
            wallet_ids = [wallet.id] if wallet else []
        else:
            wallets = self.wallet_service.get_user_wallets(user_id)
            wallet_ids = [wallet.id for wallet in wallets]
        
        if not wallet_ids:
            return []
        
        query = self.db.query(
            Category.name,
            Category.id,
            func.sum(Transaction.value).label("total")
        ).join(
            Transaction, Transaction.category_id == Category.id
        ).filter(
            Transaction.wallet_id.in_(wallet_ids),
            Transaction.status == TransactionStatus.PAID
        )
        
        if start_date:
            query = query.filter(Transaction.paid_date >= start_date)
        if end_date:
            query = query.filter(Transaction.paid_date <= end_date)
        if transaction_type:
            query = query.filter(Transaction.type == transaction_type)
        
        results = query.group_by(Category.id, Category.name).all()
        
        return [
            {
                "category_id": str(category_id),
                "category_name": name,
                "total": total or Decimal("0.00")
            }
            for name, category_id, total in results
        ]
    
    def get_upcoming_due(
        self,
        user_id: uuid.UUID,
        wallet_id: Optional[uuid.UUID] = None,
        days: int = 7
    ) -> List[Dict]:
        """
        Lista transações com vencimento nos próximos N dias.
        
        Args:
            user_id: ID do usuário
            wallet_id: ID da carteira (opcional)
            days: Número de dias para frente
        
        Returns:
            Lista de transações com vencimento próximo
        """
        # Buscar carteiras
        if wallet_id:
            wallet = self.wallet_service.get_wallet_by_id(wallet_id, user_id)
            wallet_ids = [wallet.id] if wallet else []
        else:
            wallets = self.wallet_service.get_user_wallets(user_id)
            wallet_ids = [wallet.id for wallet in wallets]
        
        if not wallet_ids:
            return []
        
        today = date.today()
        end_date = today + timedelta(days=days)
        
        transactions = self.db.query(Transaction).filter(
            Transaction.wallet_id.in_(wallet_ids),
            Transaction.status == TransactionStatus.PENDING,
            Transaction.due_date >= today,
            Transaction.due_date <= end_date
        ).order_by(Transaction.due_date).all()
        
        return [
            {
                "id": str(t.id),
                "description": t.description,
                "value": t.value,
                "due_date": t.due_date.isoformat(),
                "type": t.type.value,
                "wallet_name": t.wallet.name
            }
            for t in transactions
        ]
    
    def get_overdue(
        self,
        user_id: uuid.UUID,
        wallet_id: Optional[uuid.UUID] = None
    ) -> List[Dict]:
        """
        Lista transações vencidas (não pagas).
        
        Args:
            user_id: ID do usuário
            wallet_id: ID da carteira (opcional)
        
        Returns:
            Lista de transações vencidas
        """
        # Buscar carteiras
        if wallet_id:
            wallet = self.wallet_service.get_wallet_by_id(wallet_id, user_id)
            wallet_ids = [wallet.id] if wallet else []
        else:
            wallets = self.wallet_service.get_user_wallets(user_id)
            wallet_ids = [wallet.id for wallet in wallets]
        
        if not wallet_ids:
            return []
        
        today = date.today()
        
        transactions = self.db.query(Transaction).filter(
            Transaction.wallet_id.in_(wallet_ids),
            Transaction.status == TransactionStatus.PENDING,
            Transaction.due_date < today
        ).order_by(Transaction.due_date).all()
        
        return [
            {
                "id": str(t.id),
                "description": t.description,
                "value": t.value,
                "due_date": t.due_date.isoformat(),
                "type": t.type.value,
                "wallet_name": t.wallet.name,
                "days_overdue": (today - t.due_date).days
            }
            for t in transactions
        ]

