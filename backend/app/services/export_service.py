"""
Serviço de exportação de dados financeiros.

Responsável pela geração de arquivos PDF, XLSX, CSV e Google Sheets
com dados financeiros formatados como extratos bancários.
"""
from sqlalchemy.orm import Session
from typing import Dict, List, Optional, Set
from datetime import date, datetime, timedelta
from decimal import Decimal
import uuid
import io
import tempfile
import os
import json

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image
from reportlab.pdfgen import canvas
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
import pandas as pd
import xlsxwriter

from app.services.report_service import ReportService
from app.services.transaction_service import TransactionService
from app.services.wallet_service import WalletService
from app.services.debt_service import DebtService
from app.services.credit_card_service import CreditCardService
from app.services.investment_service import InvestmentService
from app.services.savings_service import SavingsService
from app.services.budget_service import BudgetService
from app.services.bill_service import BillService
from app.services.loan_service import LoanService
from app.services.subscription_service import SubscriptionService
from app.services.income_source_service import IncomeSourceService
from app.services.recurring_transaction_service import RecurringTransactionService
from app.services.wishlist_service import WishlistService
from app.services.calendar_service import CalendarService
from app.services.reminder_service import ReminderService
from app.models.transaction import Transaction, TransactionType, TransactionStatus
from app.models.user import User
from app.models.debt import Debt, DebtStatus, DebtType
from app.models.credit_card import CreditCard, CreditCardBrand
from app.models.investment import Investment, InvestmentType, InvestmentStatus
from app.models.savings import SavingsGoal, SavingsStatus, SavingsPriority
from app.models.budget import Budget, BudgetPeriod, BudgetStatus
from app.models.bill import Bill, BillStatus, BillType
from app.models.loan import Loan, LoanStatus, LoanType, LoanDirection
from app.models.subscription import Subscription, SubscriptionStatus, SubscriptionType, BillingFrequency
from app.models.income_source import IncomeSource, IncomeStatus, IncomeSourceType, IncomePaymentFrequency
from app.models.recurring_transaction import RecurringTransaction, RecurringStatus, RecurrenceFrequency
from app.models.wishlist import WishlistItem, WishlistStatus, WishlistPriority
from app.models.calendar import CalendarEvent, CalendarEventType, CalendarEventStatus
from app.models.reminder import Reminder, ReminderStatus, ReminderType, ReminderPriority


class ExportService:
    """
    Serviço para exportação de dados financeiros.
    
    Responsabilidades:
    - Gerar PDFs com extratos bancários estilizados
    - Gerar arquivos XLSX com múltiplas planilhas
    - Gerar arquivos CSV
    - Incluir gráficos e tabelas personalizadas
    """
    
    def __init__(self, db: Session):
        """
        Inicializa o serviço com uma sessão do banco de dados.
        
        Args:
            db: Sessão do SQLAlchemy
        """
        self.db = db
        self.report_service = ReportService(db)
        self.transaction_service = TransactionService(db)
        self.wallet_service = WalletService(db)
        self.debt_service = DebtService(db)
        self.credit_card_service = CreditCardService(db)
        self.investment_service = InvestmentService(db)
        self.savings_service = SavingsService(db)
        self.budget_service = BudgetService(db)
        self.bill_service = BillService(db)
        self.loan_service = LoanService(db)
        self.subscription_service = SubscriptionService(db)
        self.income_source_service = IncomeSourceService(db)
        self.recurring_transaction_service = RecurringTransactionService(db)
        self.wishlist_service = WishlistService(db)
        self.calendar_service = CalendarService(db)
        self.reminder_service = ReminderService(db)
    
    def prepare_export_data(
        self,
        user_id: uuid.UUID,
        wallet_id: Optional[uuid.UUID] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        transaction_type: Optional[TransactionType] = None,
        chart_selections: Optional[Set[str]] = None,
        section_selections: Optional[Set[str]] = None,
        section_filters: Optional[Dict[str, Dict]] = None
    ) -> Dict:
        """
        Prepara dados para exportação baseado nos filtros fornecidos.
        
        Args:
            user_id: ID do usuário
            wallet_id: ID da carteira (opcional)
            start_date: Data inicial (opcional)
            end_date: Data final (opcional)
            transaction_type: Tipo de transação (opcional)
            chart_selections: Conjunto de gráficos a incluir (opcional)
            section_selections: Conjunto de seções a incluir (opcional)
            section_filters: Dicionário de filtros por seção (opcional)
        
        Returns:
            Dicionário com dados agregados para exportação
        """
        chart_selections = chart_selections or set()
        section_filters = section_filters or {}
        
        # Backward compatibility: se não fornecido section_selections, usar padrão
        if section_selections is None:
            section_selections = {"summary", "transactions", "charts"}
        else:
            section_selections = set(section_selections)
        
        result_data = {}
        
        # Obter informações do usuário (sempre necessário)
        user = self.db.query(User).filter(User.id == user_id).first()
        result_data["user"] = {
            "username": user.username if user else "",
            "email": user.email if user else ""
        }
        
        # Obter informações das carteiras (sempre necessário)
        if wallet_id:
            wallet = self.wallet_service.get_wallet_by_id(wallet_id, user_id)
            wallets_info = [{"id": str(wallet.id), "name": wallet.name, "balance": self.wallet_service.calculate_balance(wallet_id)}] if wallet else []
        else:
            wallets = self.wallet_service.get_user_wallets(user_id)
            wallets_info = [
                {"id": str(w.id), "name": w.name, "balance": self.wallet_service.calculate_balance(w.id)}
                for w in wallets
            ]
        result_data["wallets"] = wallets_info
        
        # Obter resumo (se solicitado)
        if "summary" in section_selections:
            summary = self.report_service.get_summary(
                user_id,
                wallet_id=wallet_id,
                start_date=start_date,
                end_date=end_date
            )
            result_data["summary"] = summary
        
        # Obter transações (se solicitado)
        if "transactions" in section_selections:
            transactions = self._fetch_transactions(
                user_id,
                wallet_id,
                start_date,
                end_date,
                transaction_type,
                section_filters.get("transactions", {})
            )
            result_data["transactions"] = transactions
        else:
            result_data["transactions"] = []
        
        # Obter dados para gráficos (se solicitado)
        if "charts" in section_selections:
            charts_data = {}
            
            if "top_income_categories" in chart_selections:
                income_dist = self.report_service.get_category_distribution(
                    user_id,
                    wallet_id=wallet_id,
                    start_date=start_date,
                    end_date=end_date,
                    transaction_type=TransactionType.INCOME
                )
                charts_data["top_income_categories"] = sorted(
                    income_dist,
                    key=lambda x: x["total"],
                    reverse=True
                )[:10]
            
            if "top_expense_categories" in chart_selections:
                expense_dist = self.report_service.get_category_distribution(
                    user_id,
                    wallet_id=wallet_id,
                    start_date=start_date,
                    end_date=end_date,
                    transaction_type=TransactionType.EXPENSE
                )
                charts_data["top_expense_categories"] = sorted(
                    expense_dist,
                    key=lambda x: x["total"],
                    reverse=True
                )[:10]
            
            if "top_debt_categories" in chart_selections:
                debts = self.debt_service.get_user_debts(user_id)
                # Agrupar dívidas por tipo
                debt_by_type = {}
                for debt in debts:
                    debt_type = debt.debt_type.value if hasattr(debt, 'debt_type') and debt.debt_type else 'other'
                    if debt_type not in debt_by_type:
                        debt_by_type[debt_type] = Decimal("0.00")
                    total_amount = debt.total_amount if hasattr(debt, 'total_amount') else debt.current_balance
                    debt_by_type[debt_type] += total_amount
                charts_data["top_debt_categories"] = [
                    {"category_name": k, "total": v}
                    for k, v in sorted(debt_by_type.items(), key=lambda x: x[1], reverse=True)[:10]
                ]
            
            if "transaction_evolution" in chart_selections:
                evolution = self.report_service.get_evolution(
                    user_id,
                    wallet_id=wallet_id,
                    start_date=start_date,
                    end_date=end_date,
                    group_by="month"
                )
                charts_data["transaction_evolution"] = evolution
            
            if "category_distribution_pie" in chart_selections:
                distribution = self.report_service.get_category_distribution(
                    user_id,
                    wallet_id=wallet_id,
                    start_date=start_date,
                    end_date=end_date,
                    transaction_type=transaction_type
                )
                charts_data["category_distribution_pie"] = distribution
            
            if "balance_evolution" in chart_selections:
                evolution = self.report_service.get_evolution(
                    user_id,
                    wallet_id=wallet_id,
                    start_date=start_date,
                    end_date=end_date,
                    group_by="month"
                )
                # Calcular saldo acumulado
                balance_data = []
                running_balance = Decimal("0.00")
                for period in evolution:
                    running_balance += period.get("income", Decimal("0.00")) - period.get("expense", Decimal("0.00"))
                    balance_data.append({
                        "period": period["period"],
                        "balance": running_balance
                    })
                charts_data["balance_evolution"] = balance_data
            
            result_data["charts_data"] = charts_data
        else:
            result_data["charts_data"] = {}
        
        # Obter dados para todas as outras seções com filtros avançados
        if "debts" in section_selections:
            result_data["debts"] = self._fetch_debts(user_id, section_filters.get("debts", {}))
        else:
            result_data["debts"] = []
        
        if "credit_cards" in section_selections:
            result_data["credit_cards"] = self._fetch_credit_cards(user_id, section_filters.get("credit_cards", {}))
        else:
            result_data["credit_cards"] = []
        
        if "investments" in section_selections:
            result_data["investments"] = self._fetch_investments(user_id, section_filters.get("investments", {}))
        else:
            result_data["investments"] = []
        
        if "savings" in section_selections:
            result_data["savings"] = self._fetch_savings(user_id, section_filters.get("savings", {}))
        else:
            result_data["savings"] = []
        
        if "budgets" in section_selections:
            result_data["budgets"] = self._fetch_budgets(user_id, section_filters.get("budgets", {}))
        else:
            result_data["budgets"] = []
        
        if "bills" in section_selections:
            result_data["bills"] = self._fetch_bills(user_id, section_filters.get("bills", {}))
        else:
            result_data["bills"] = []
        
        if "loans" in section_selections:
            result_data["loans"] = self._fetch_loans(user_id, section_filters.get("loans", {}))
        else:
            result_data["loans"] = []
        
        if "subscriptions" in section_selections:
            result_data["subscriptions"] = self._fetch_subscriptions(user_id, section_filters.get("subscriptions", {}))
        else:
            result_data["subscriptions"] = []
        
        if "income_sources" in section_selections:
            result_data["income_sources"] = self._fetch_income_sources(user_id, section_filters.get("income_sources", {}))
        else:
            result_data["income_sources"] = []
        
        if "recurring_transactions" in section_selections:
            result_data["recurring_transactions"] = self._fetch_recurring_transactions(user_id, section_filters.get("recurring_transactions", {}))
        else:
            result_data["recurring_transactions"] = []
        
        if "wishlist" in section_selections:
            result_data["wishlist"] = self._fetch_wishlist(user_id, section_filters.get("wishlist", {}))
        else:
            result_data["wishlist"] = []
        
        if "calendar_events" in section_selections:
            result_data["calendar_events"] = self._fetch_calendar_events(user_id, section_filters.get("calendar_events", {}))
        else:
            result_data["calendar_events"] = []
        
        if "reminders" in section_selections:
            result_data["reminders"] = self._fetch_reminders(user_id, section_filters.get("reminders", {}))
        else:
            result_data["reminders"] = []
        
        # Adicionar informações de filtros aplicados
        result_data["filters"] = {
            "wallet_id": str(wallet_id) if wallet_id else None,
            "start_date": start_date.isoformat() if start_date else None,
            "end_date": end_date.isoformat() if end_date else None,
            "transaction_type": transaction_type.value if transaction_type else None,
            "section_selections": list(section_selections)
        }
        
        return result_data
    
    def _fetch_transactions(
        self,
        user_id: uuid.UUID,
        wallet_id: Optional[uuid.UUID],
        start_date: Optional[date],
        end_date: Optional[date],
        transaction_type: Optional[TransactionType],
        filters: Dict
    ) -> List[Dict]:
        """Fetch transactions with advanced filtering."""
        from app.schemas.transaction import TransactionFilter, TransactionTypeEnum
        
        # Apply filters from section_filters
        filter_wallet_id = filters.get("wallet_id")
        if filter_wallet_id:
            wallet_id = uuid.UUID(filter_wallet_id)
        
        filter_start_date = filters.get("start_date")
        if filter_start_date:
            start_date = datetime.fromisoformat(filter_start_date).date() if isinstance(filter_start_date, str) else filter_start_date
        
        filter_end_date = filters.get("end_date")
        if filter_end_date:
            end_date = datetime.fromisoformat(filter_end_date).date() if isinstance(filter_end_date, str) else filter_end_date
        
        filter_type = filters.get("type")
        if filter_type:
            if isinstance(filter_type, str):
                transaction_type = TransactionType.INCOME if filter_type == "income" else TransactionType.EXPENSE
            elif isinstance(filter_type, list) and len(filter_type) == 1:
                transaction_type = TransactionType.INCOME if filter_type[0] == "income" else TransactionType.EXPENSE
        
        trans_filters = TransactionFilter(
            wallet_id=wallet_id,
            type=TransactionTypeEnum(transaction_type.value) if transaction_type else None,
            start_date=start_date,
            end_date=end_date
        )
        
        # Apply additional filters
        if filters.get("status"):
            status_list = filters["status"] if isinstance(filters["status"], list) else [filters["status"]]
            trans_filters.status = [TransactionStatus(s) for s in status_list if s]
        
        transaction_objects, _ = self.transaction_service.get_user_transactions(
            user_id,
            filters=trans_filters,
            skip=0,
            limit=10000
        )
        
        # Apply post-query filters
        transactions = []
        for trans in transaction_objects:
            # Filter by category if provided
            if filters.get("category") and trans.category:
                if trans.category.name not in filters.get("category", []):
                    continue
            
            # Filter by amount range if provided
            if filters.get("min_amount") and float(trans.value) < float(filters["min_amount"]):
                continue
            if filters.get("max_amount") and float(trans.value) > float(filters["max_amount"]):
                continue
            
            # Filter by description search if provided
            if filters.get("description_search"):
                search_term = filters["description_search"].lower()
                if search_term not in (trans.description or "").lower():
                    continue
            
            trans_dict = {
                "id": str(trans.id),
                "wallet_id": str(trans.wallet_id),
                "type": trans.type.value,
                "value": trans.value,
                "due_date": trans.due_date.isoformat() if trans.due_date else None,
                "paid_date": trans.paid_date.isoformat() if trans.paid_date else None,
                "description": trans.description,
                "status": trans.status.value if trans.status else None,
                "category_name": trans.category.name if trans.category else "",
            }
            transactions.append(trans_dict)
        
        return transactions
    
    def _fetch_debts(self, user_id: uuid.UUID, filters: Dict) -> List[Dict]:
        """Fetch debts with advanced filtering."""
        status_list = filters.get("status", [])
        if status_list and isinstance(status_list, str):
            status_list = [status_list]
        debt_status = None
        if status_list:
            try:
                debt_status = DebtStatus(status_list[0])
            except (ValueError, KeyError):
                pass
        
        debt_type_list = filters.get("debt_type", [])
        if debt_type_list and isinstance(debt_type_list, str):
            debt_type_list = [debt_type_list]
        
        debts = self.debt_service.get_user_debts(user_id, status=debt_status)
        
        result = []
        for debt in debts:
            # Apply filters
            if debt_type_list and debt.debt_type.value not in debt_type_list:
                continue
            
            if filters.get("creditor_search"):
                search_term = filters["creditor_search"].lower()
                if search_term not in (debt.creditor_name or "").lower():
                    continue
            
            if filters.get("min_balance") and float(debt.current_balance) < float(filters["min_balance"]):
                continue
            if filters.get("max_balance") and float(debt.current_balance) > float(filters["max_balance"]):
                continue
            
            if filters.get("min_interest_rate") and (debt.interest_rate is None or float(debt.interest_rate) < float(filters["min_interest_rate"])):
                continue
            if filters.get("max_interest_rate") and (debt.interest_rate is None or float(debt.interest_rate) > float(filters["max_interest_rate"])):
                continue
            
            result.append({
                "id": str(debt.id),
                "name": debt.name,
                "creditor_name": debt.creditor_name,
                "debt_type": debt.debt_type.value,
                "total_amount": float(debt.total_amount),
                "current_balance": float(debt.current_balance),
                "interest_rate": float(debt.interest_rate) if debt.interest_rate else None,
                "minimum_payment": float(debt.minimum_payment) if debt.minimum_payment else None,
                "due_date": debt.due_date.isoformat() if debt.due_date else None,
                "payment_frequency": debt.payment_frequency.value if debt.payment_frequency else None,
                "status": debt.status.value,
            })
        
        return result
    
    def _fetch_credit_cards(self, user_id: uuid.UUID, filters: Dict) -> List[Dict]:
        """Fetch credit cards with advanced filtering."""
        cards = self.credit_card_service.get_user_credit_cards(user_id)
        
        result = []
        for card in cards:
            # Apply filters
            status_list = filters.get("status", [])
            if status_list and isinstance(status_list, str):
                status_list = [status_list]
            if status_list and card.status.value not in status_list:
                continue
            
            brand_list = filters.get("brand", [])
            if brand_list and isinstance(brand_list, str):
                brand_list = [brand_list]
            if brand_list and card.brand.value not in brand_list:
                continue
            
            wallet_list = filters.get("wallet_id", [])
            if wallet_list and isinstance(wallet_list, str):
                wallet_list = [wallet_list]
            if wallet_list and str(card.wallet_id) not in wallet_list:
                continue
            
            balance = float(card.balance) if card.balance else 0.0
            limit = float(card.limit) if card.limit else 0.0
            
            if filters.get("min_balance") and balance < float(filters["min_balance"]):
                continue
            if filters.get("max_balance") and balance > float(filters["max_balance"]):
                continue
            if filters.get("min_limit") and limit < float(filters["min_limit"]):
                continue
            if filters.get("max_limit") and limit > float(filters["max_limit"]):
                continue
            
            utilization = (balance / limit * 100) if limit > 0 else 0
            if filters.get("utilization_min") and utilization < float(filters["utilization_min"]):
                continue
            if filters.get("utilization_max") and utilization > float(filters["utilization_max"]):
                continue
            
            result.append({
                "id": str(card.id),
                "name": card.name,
                "brand": card.brand.value,
                "balance": balance,
                "limit": limit,
                "available_credit": limit - balance,
                "utilization": utilization,
                "payment_due_date": card.payment_due_date.isoformat() if card.payment_due_date else None,
                "status": card.status.value,
            })
        
        return result
    
    def _fetch_investments(self, user_id: uuid.UUID, filters: Dict) -> List[Dict]:
        """Fetch investments with advanced filtering."""
        status_list = filters.get("status", [])
        if status_list and isinstance(status_list, str):
            status_list = [status_list]
        inv_status = None
        if status_list:
            try:
                inv_status = InvestmentStatus(status_list[0])
            except (ValueError, KeyError):
                pass
        
        inv_type_list = filters.get("investment_type", [])
        if inv_type_list and isinstance(inv_type_list, str):
            inv_type_list = [inv_type_list]
        inv_type = None
        if inv_type_list:
            try:
                inv_type = InvestmentType(inv_type_list[0])
            except (ValueError, KeyError):
                pass
        
        investments = self.investment_service.get_user_investments(
            user_id,
            investment_type=inv_type,
            status=inv_status
        )
        
        result = []
        for inv in investments:
            # Apply additional filters
            if filters.get("broker_search"):
                search_term = filters["broker_search"].lower()
                if not inv.broker_platform or search_term not in inv.broker_platform.lower():
                    continue
            
            currency_list = filters.get("currency", [])
            if currency_list and isinstance(currency_list, str):
                currency_list = [currency_list]
            if currency_list and inv.currency not in currency_list:
                continue
            
            current_value = float(inv.current_price * inv.quantity) if inv.current_price else float(inv.purchase_price * inv.quantity)
            if filters.get("min_value") and current_value < float(filters["min_value"]):
                continue
            if filters.get("max_value") and current_value > float(filters["max_value"]):
                continue
            
            result.append({
                "id": str(inv.id),
                "name": inv.name,
                "symbol": inv.symbol,
                "investment_type": inv.investment_type.value,
                "purchase_date": inv.purchase_date.isoformat(),
                "purchase_price": float(inv.purchase_price),
                "quantity": float(inv.quantity),
                "current_price": float(inv.current_price) if inv.current_price else float(inv.purchase_price),
                "total_value": current_value,
                "profit_loss": current_value - float(inv.purchase_price * inv.quantity),
                "roi": ((current_value - float(inv.purchase_price * inv.quantity)) / float(inv.purchase_price * inv.quantity) * 100) if inv.purchase_price * inv.quantity > 0 else 0,
                "dividend_yield": float(inv.dividend_yield) if inv.dividend_yield else None,
                "broker_platform": inv.broker_platform,
                "currency": inv.currency,
                "status": inv.status.value,
            })
        
        return result
    
    def _fetch_savings(self, user_id: uuid.UUID, filters: Dict) -> List[Dict]:
        """Fetch savings goals with advanced filtering."""
        status_list = filters.get("status", [])
        if status_list and isinstance(status_list, str):
            status_list = [status_list]
        savings_status = None
        if status_list:
            try:
                savings_status = SavingsStatus(status_list[0])
            except (ValueError, KeyError):
                pass
        
        priority_list = filters.get("priority", [])
        if priority_list and isinstance(priority_list, str):
            priority_list = [priority_list]
        savings_priority = None
        if priority_list:
            try:
                savings_priority = SavingsPriority(priority_list[0])
            except (ValueError, KeyError):
                pass
        
        savings = self.savings_service.get_user_savings_goals(
            user_id,
            status=savings_status,
            priority=savings_priority
        )
        
        result = []
        for saving in savings:
            # Apply additional filters
            wallet_list = filters.get("wallet_id", [])
            if wallet_list and isinstance(wallet_list, str):
                wallet_list = [wallet_list]
            if wallet_list and saving.wallet_id and str(saving.wallet_id) not in wallet_list:
                continue
            
            if filters.get("min_target_amount") and float(saving.target_amount) < float(filters["min_target_amount"]):
                continue
            if filters.get("max_target_amount") and float(saving.target_amount) > float(filters["max_target_amount"]):
                continue
            
            current_amount = float(saving.current_amount) if saving.current_amount else 0.0
            if filters.get("min_current_amount") and current_amount < float(filters["min_current_amount"]):
                continue
            if filters.get("max_current_amount") and current_amount > float(filters["max_current_amount"]):
                continue
            
            progress = (current_amount / float(saving.target_amount) * 100) if saving.target_amount > 0 else 0
            if filters.get("progress_min") and progress < float(filters["progress_min"]):
                continue
            if filters.get("progress_max") and progress > float(filters["progress_max"]):
                continue
            
            result.append({
                "id": str(saving.id),
                "name": saving.name,
                "target_amount": float(saving.target_amount),
                "current_amount": current_amount,
                "progress": progress,
                "target_date": saving.target_date.isoformat() if saving.target_date else None,
                "priority": saving.priority.value if saving.priority else None,
                "status": saving.status.value,
            })
        
        return result
    
    def _fetch_budgets(self, user_id: uuid.UUID, filters: Dict) -> List[Dict]:
        """Fetch budgets with advanced filtering."""
        period_list = filters.get("period", [])
        if period_list and isinstance(period_list, str):
            period_list = [period_list]
        budget_period = None
        if period_list:
            try:
                budget_period = BudgetPeriod(period_list[0])
            except (ValueError, KeyError):
                pass
        
        status_list = filters.get("status", [])
        if status_list and isinstance(status_list, str):
            status_list = [status_list]
        budget_status = None
        if status_list:
            try:
                budget_status = BudgetStatus(status_list[0])
            except (ValueError, KeyError):
                pass
        
        budgets = self.budget_service.get_user_budgets(
            user_id,
            period=budget_period,
            status=budget_status
        )
        
        result = []
        for budget in budgets:
            # Apply additional filters
            category_list = filters.get("category", [])
            if category_list and isinstance(category_list, str):
                category_list = [category_list]
            if category_list and budget.category_id and str(budget.category_id) not in category_list:
                continue
            
            if filters.get("min_amount") and float(budget.amount) < float(filters["min_amount"]):
                continue
            if filters.get("max_amount") and float(budget.amount) > float(filters["max_amount"]):
                continue
            
            spent = float(budget.spent) if budget.spent else 0.0
            if filters.get("spent_min") and spent < float(filters["spent_min"]):
                continue
            if filters.get("spent_max") and spent > float(filters["spent_max"]):
                continue
            
            result.append({
                "id": str(budget.id),
                "period": budget.period.value,
                "category_id": str(budget.category_id) if budget.category_id else None,
                "amount": float(budget.amount),
                "spent": spent,
                "remaining": float(budget.amount) - spent,
                "percentage_used": (spent / float(budget.amount) * 100) if budget.amount > 0 else 0,
                "status": budget.status.value,
            })
        
        return result
    
    def _fetch_bills(self, user_id: uuid.UUID, filters: Dict) -> List[Dict]:
        """Fetch bills with advanced filtering."""
        status_list = filters.get("status", [])
        if status_list and isinstance(status_list, str):
            status_list = [status_list]
        bill_status = None
        if status_list:
            try:
                bill_status = BillStatus(status_list[0])
            except (ValueError, KeyError):
                pass
        
        bill_type_list = filters.get("bill_type", [])
        if bill_type_list and isinstance(bill_type_list, str):
            bill_type_list = [bill_type_list]
        
        bills = self.bill_service.get_user_bills(user_id, status=bill_status)
        
        result = []
        for bill in bills:
            # Apply additional filters
            if bill_type_list and bill.bill_type.value not in bill_type_list:
                continue
            
            if filters.get("min_amount") and float(bill.amount) < float(filters["min_amount"]):
                continue
            if filters.get("max_amount") and float(bill.amount) > float(filters["max_amount"]):
                continue
            
            result.append({
                "id": str(bill.id),
                "name": bill.name,
                "bill_type": bill.bill_type.value,
                "amount": float(bill.amount),
                "due_date": bill.due_date.isoformat() if bill.due_date else None,
                "paid_date": bill.paid_date.isoformat() if bill.paid_date else None,
                "status": bill.status.value,
            })
        
        return result
    
    def _fetch_loans(self, user_id: uuid.UUID, filters: Dict) -> List[Dict]:
        """Fetch loans with advanced filtering."""
        status_list = filters.get("status", [])
        if status_list and isinstance(status_list, str):
            status_list = [status_list]
        loan_status = None
        if status_list:
            try:
                loan_status = LoanStatus(status_list[0])
            except (ValueError, KeyError):
                pass
        
        loan_type_list = filters.get("loan_type", [])
        if loan_type_list and isinstance(loan_type_list, str):
            loan_type_list = [loan_type_list]
        
        loans = self.loan_service.get_user_loans(user_id, status=loan_status)
        
        result = []
        for loan in loans:
            # Apply additional filters
            if loan_type_list and loan.loan_type.value not in loan_type_list:
                continue
            
            loan_direction = filters.get("loan_direction")
            if loan_direction and loan.direction.value != loan_direction:
                continue
            
            if filters.get("min_amount") and float(loan.amount) < float(filters["min_amount"]):
                continue
            if filters.get("max_amount") and float(loan.amount) > float(filters["max_amount"]):
                continue
            
            if filters.get("min_interest_rate") and (loan.interest_rate is None or float(loan.interest_rate) < float(filters["min_interest_rate"])):
                continue
            if filters.get("max_interest_rate") and (loan.interest_rate is None or float(loan.interest_rate) > float(filters["max_interest_rate"])):
                continue
            
            result.append({
                "id": str(loan.id),
                "name": loan.name,
                "loan_type": loan.loan_type.value,
                "direction": loan.direction.value,
                "amount": float(loan.amount),
                "interest_rate": float(loan.interest_rate) if loan.interest_rate else None,
                "start_date": loan.start_date.isoformat() if loan.start_date else None,
                "end_date": loan.end_date.isoformat() if loan.end_date else None,
                "monthly_payment": float(loan.monthly_payment) if loan.monthly_payment else None,
                "remaining_balance": float(loan.remaining_balance) if loan.remaining_balance else None,
                "status": loan.status.value,
            })
        
        return result
    
    def _fetch_subscriptions(self, user_id: uuid.UUID, filters: Dict) -> List[Dict]:
        """Fetch subscriptions with advanced filtering."""
        status_list = filters.get("status", [])
        if status_list and isinstance(status_list, str):
            status_list = [status_list]
        sub_status = None
        if status_list:
            try:
                sub_status = SubscriptionStatus(status_list[0])
            except (ValueError, KeyError):
                pass
        
        subscriptions = self.subscription_service.get_user_subscriptions(user_id, status=sub_status)
        
        result = []
        for sub in subscriptions:
            # Apply additional filters
            sub_type_list = filters.get("subscription_type", [])
            if sub_type_list and isinstance(sub_type_list, str):
                sub_type_list = [sub_type_list]
            if sub_type_list and sub.subscription_type.value not in sub_type_list:
                continue
            
            billing_freq_list = filters.get("billing_frequency", [])
            if billing_freq_list and isinstance(billing_freq_list, str):
                billing_freq_list = [billing_freq_list]
            if billing_freq_list and sub.billing_frequency.value not in billing_freq_list:
                continue
            
            if filters.get("min_cost") and float(sub.cost) < float(filters["min_cost"]):
                continue
            if filters.get("max_cost") and float(sub.cost) > float(filters["max_cost"]):
                continue
            
            result.append({
                "id": str(sub.id),
                "name": sub.name,
                "subscription_type": sub.subscription_type.value,
                "cost": float(sub.cost),
                "billing_frequency": sub.billing_frequency.value,
                "next_billing_date": sub.next_billing_date.isoformat() if sub.next_billing_date else None,
                "renewal_date": sub.renewal_date.isoformat() if sub.renewal_date else None,
                "status": sub.status.value,
            })
        
        return result
    
    def _fetch_income_sources(self, user_id: uuid.UUID, filters: Dict) -> List[Dict]:
        """Fetch income sources with advanced filtering."""
        status_list = filters.get("status", [])
        if status_list and isinstance(status_list, str):
            status_list = [status_list]
        income_status = None
        if status_list:
            try:
                income_status = IncomeStatus(status_list[0])
            except (ValueError, KeyError):
                pass
        
        income_sources = self.income_source_service.get_user_income_sources(
            user_id,
            status=income_status
        )
        
        result = []
        for source in income_sources:
            # Apply additional filters
            source_type_list = filters.get("income_source_type", [])
            if source_type_list and isinstance(source_type_list, str):
                source_type_list = [source_type_list]
            if source_type_list and source.income_source_type.value not in source_type_list:
                continue
            
            payment_freq_list = filters.get("payment_frequency", [])
            if payment_freq_list and isinstance(payment_freq_list, str):
                payment_freq_list = [payment_freq_list]
            if payment_freq_list and source.payment_frequency and source.payment_frequency.value not in payment_freq_list:
                continue
            
            if filters.get("min_amount") and float(source.amount) < float(filters["min_amount"]):
                continue
            if filters.get("max_amount") and float(source.amount) > float(filters["max_amount"]):
                continue
            
            result.append({
                "id": str(source.id),
                "name": source.name,
                "income_source_type": source.income_source_type.value,
                "amount": float(source.amount),
                "payment_frequency": source.payment_frequency.value if source.payment_frequency else None,
                "next_payment_date": source.next_payment_date.isoformat() if source.next_payment_date else None,
                "start_date": source.start_date.isoformat() if source.start_date else None,
                "status": source.status.value,
            })
        
        return result
    
    def _fetch_recurring_transactions(self, user_id: uuid.UUID, filters: Dict) -> List[Dict]:
        """Fetch recurring transactions with advanced filtering."""
        status_list = filters.get("status", [])
        if status_list and isinstance(status_list, str):
            status_list = [status_list]
        rec_status = None
        if status_list:
            try:
                rec_status = RecurringStatus(status_list[0])
            except (ValueError, KeyError):
                pass
        
        recurring_transactions = self.recurring_transaction_service.get_user_recurring_transactions(
            user_id,
            status=rec_status
        )
        
        result = []
        for rec in recurring_transactions:
            # Apply additional filters
            freq_list = filters.get("frequency", [])
            if freq_list and isinstance(freq_list, str):
                freq_list = [freq_list]
            if freq_list and rec.frequency.value not in freq_list:
                continue
            
            trans_type = filters.get("transaction_type")
            if trans_type and rec.transaction_type.value != trans_type:
                continue
            
            if filters.get("min_amount") and float(rec.amount) < float(filters["min_amount"]):
                continue
            if filters.get("max_amount") and float(rec.amount) > float(filters["max_amount"]):
                continue
            
            result.append({
                "id": str(rec.id),
                "description": rec.description,
                "transaction_type": rec.transaction_type.value,
                "amount": float(rec.amount),
                "frequency": rec.frequency.value,
                "next_occurrence": rec.next_occurrence.isoformat() if rec.next_occurrence else None,
                "category_id": str(rec.category_id) if rec.category_id else None,
                "wallet_id": str(rec.wallet_id) if rec.wallet_id else None,
                "status": rec.status.value,
            })
        
        return result
    
    def _fetch_wishlist(self, user_id: uuid.UUID, filters: Dict) -> List[Dict]:
        """Fetch wishlist items with advanced filtering."""
        status_list = filters.get("status", [])
        if status_list and isinstance(status_list, str):
            status_list = [status_list]
        wishlist_status = None
        if status_list:
            try:
                wishlist_status = WishlistStatus(status_list[0])
            except (ValueError, KeyError):
                pass
        
        priority_list = filters.get("priority", [])
        if priority_list and isinstance(priority_list, str):
            priority_list = [priority_list]
        wishlist_priority = None
        if priority_list:
            try:
                wishlist_priority = WishlistPriority(priority_list[0])
            except (ValueError, KeyError):
                pass
        
        wishlist_items = self.wishlist_service.get_user_wishlist_items(
            user_id,
            status=wishlist_status,
            priority=wishlist_priority
        )
        
        result = []
        for item in wishlist_items:
            # Apply additional filters
            if filters.get("min_price") and float(item.price) < float(filters["min_price"]):
                continue
            if filters.get("max_price") and float(item.price) > float(filters["max_price"]):
                continue
            
            result.append({
                "id": str(item.id),
                "name": item.name,
                "price": float(item.price),
                "priority": item.priority.value if item.priority else None,
                "target_date": item.target_date.isoformat() if item.target_date else None,
                "purchase_date": item.purchase_date.isoformat() if item.purchase_date else None,
                "status": item.status.value,
            })
        
        return result
    
    def _fetch_calendar_events(self, user_id: uuid.UUID, filters: Dict) -> List[Dict]:
        """Fetch calendar events with advanced filtering."""
        events = self.calendar_service.get_user_calendar_events(user_id)
        
        result = []
        for event in events:
            # Apply filters
            event_type_list = filters.get("event_type", [])
            if event_type_list and isinstance(event_type_list, str):
                event_type_list = [event_type_list]
            if event_type_list and event.event_type.value not in event_type_list:
                continue
            
            status_list = filters.get("status", [])
            if status_list and isinstance(status_list, str):
                status_list = [status_list]
            if status_list and event.status.value not in status_list:
                continue
            
            priority_list = filters.get("priority", [])
            if priority_list and isinstance(priority_list, str):
                priority_list = [priority_list]
            if priority_list and event.priority and event.priority.value not in priority_list:
                continue
            
            # Date range filter
            if filters.get("start_date") and event.event_date:
                filter_start = datetime.fromisoformat(filters["start_date"]).date() if isinstance(filters["start_date"], str) else filters["start_date"]
                if event.event_date < filter_start:
                    continue
            
            if filters.get("end_date") and event.event_date:
                filter_end = datetime.fromisoformat(filters["end_date"]).date() if isinstance(filters["end_date"], str) else filters["end_date"]
                if event.event_date > filter_end:
                    continue
            
            result.append({
                "id": str(event.id),
                "name": event.name,
                "event_type": event.event_type.value,
                "event_date": event.event_date.isoformat() if event.event_date else None,
                "event_time": event.event_time.isoformat() if event.event_time else None,
                "status": event.status.value,
                "priority": event.priority.value if event.priority else None,
            })
        
        return result
    
    def _fetch_reminders(self, user_id: uuid.UUID, filters: Dict) -> List[Dict]:
        """Fetch reminders with advanced filtering."""
        reminders = self.reminder_service.get_user_reminders(user_id)
        
        result = []
        for reminder in reminders:
            # Apply filters
            reminder_type_list = filters.get("reminder_type", [])
            if reminder_type_list and isinstance(reminder_type_list, str):
                reminder_type_list = [reminder_type_list]
            if reminder_type_list and reminder.reminder_type.value not in reminder_type_list:
                continue
            
            status_list = filters.get("status", [])
            if status_list and isinstance(status_list, str):
                status_list = [status_list]
            if status_list and reminder.status.value not in status_list:
                continue
            
            priority_list = filters.get("priority", [])
            if priority_list and isinstance(priority_list, str):
                priority_list = [priority_list]
            if priority_list and reminder.priority.value not in priority_list:
                continue
            
            freq_list = filters.get("frequency", [])
            if freq_list and isinstance(freq_list, str):
                freq_list = [freq_list]
            if freq_list and reminder.frequency and reminder.frequency.value not in freq_list:
                continue
            
            # Date range filter
            if filters.get("start_date") and reminder.due_date:
                filter_start = datetime.fromisoformat(filters["start_date"]).date() if isinstance(filters["start_date"], str) else filters["start_date"]
                if reminder.due_date < filter_start:
                    continue
            
            if filters.get("end_date") and reminder.due_date:
                filter_end = datetime.fromisoformat(filters["end_date"]).date() if isinstance(filters["end_date"], str) else filters["end_date"]
                if reminder.due_date > filter_end:
                    continue
            
            result.append({
                "id": str(reminder.id),
                "name": reminder.name,
                "reminder_type": reminder.reminder_type.value,
                "due_date": reminder.due_date.isoformat() if reminder.due_date else None,
                "status": reminder.status.value,
                "priority": reminder.priority.value,
                "frequency": reminder.frequency.value if reminder.frequency else None,
            })
        
        return result
    
    def generate_pdf(
        self,
        user_id: uuid.UUID,
        wallet_id: Optional[uuid.UUID] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        transaction_type: Optional[TransactionType] = None,
        chart_selections: Optional[Set[str]] = None,
        section_selections: Optional[Set[str]] = None,
        section_filters: Optional[Dict[str, Dict]] = None
    ) -> io.BytesIO:
        """
        Gera um PDF com extrato bancário estilizado.
        
        Args:
            user_id: ID do usuário
            wallet_id: ID da carteira (opcional)
            start_date: Data inicial (opcional)
            end_date: Data final (opcional)
            transaction_type: Tipo de transação (opcional)
            chart_selections: Gráficos a incluir (opcional)
            section_selections: Seções a incluir (opcional)
            section_filters: Filtros avançados por seção (opcional)
        
        Returns:
            BytesIO com o conteúdo do PDF
        """
        # Preparar dados
        data = self.prepare_export_data(
            user_id,
            wallet_id=wallet_id,
            start_date=start_date,
            end_date=end_date,
            transaction_type=transaction_type,
            chart_selections=chart_selections,
            section_selections=section_selections,
            section_filters=section_filters
        )
        
        # Criar buffer para o PDF
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        story = []
        
        # Professional bank-style color palette (2024-2025 trends)
        primary_blue = colors.HexColor('#1e40af')  # Deep professional blue
        secondary_blue = colors.HexColor('#3b82f6')  # Lighter blue for accents
        success_green = colors.HexColor('#10b981')  # Success green
        danger_red = colors.HexColor('#ef4444')  # Error red
        warning_yellow = colors.HexColor('#f59e0b')  # Warning orange
        neutral_gray = colors.HexColor('#6b7280')  # Neutral gray
        dark_gray = colors.HexColor('#374151')  # Dark gray for text
        light_gray = colors.HexColor('#9ca3af')  # Light gray for borders
        bg_light_blue = colors.HexColor('#eff6ff')  # Very light blue background
        bg_light_gray = colors.HexColor('#f9fafb')  # Light gray background
        bg_white = colors.white  # White
        accent_purple = colors.HexColor('#8b5cf6')  # Purple for investments
        accent_teal = colors.HexColor('#14b8a6')  # Teal for savings
        
        # Estilos profissionais
        styles = getSampleStyleSheet()
        normal_style = styles['Normal']
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=22,
            textColor=primary_blue,
            spaceAfter=20,
            alignment=1,  # Center
            fontName='Helvetica-Bold'
        )
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=16,
            textColor=primary_blue,
            spaceAfter=12,
            spaceBefore=20,
            fontName='Helvetica-Bold'
        )
        section_header_style = ParagraphStyle(
            'SectionHeader',
            parent=heading_style,
            fontSize=14,
            textColor=bg_white,
            backColor=primary_blue,
            spaceAfter=10,
            spaceBefore=15,
            leftIndent=15,
            rightIndent=15,
            leading=18
        )
        
        # Summary card style for key metrics
        summary_card_style = ParagraphStyle(
            'SummaryCard',
            parent=normal_style,
            fontSize=10,
            textColor=dark_gray,
            spaceAfter=5,
            backColor=bg_light_blue,
            leftIndent=10,
            rightIndent=10
        )
        
        # Professional header with enhanced branding (2024-2025 bank statement style)
        header_data = [
            ["FINAMENTE", "Relatório Financeiro Completo"],
            ["Sistema de Gestão Financeira", datetime.now().strftime('%d/%m/%Y às %H:%M:%S')]
        ]
        
        header_table = Table(header_data, colWidths=[4*inch, 2*inch])
        header_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, 0), primary_blue),
            ('TEXTCOLOR', (0, 0), (0, 0), bg_white),
            ('FONTNAME', (0, 0), (0, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (0, 0), 24),
            ('FONTSIZE', (1, 0), (1, 0), 12),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 15),
            ('TOPPADDING', (0, 0), (-1, 0), 15),
            ('LEFTPADDING', (0, 0), (-1, -1), 15),
            ('RIGHTPADDING', (0, 0), (-1, -1), 15),
            ('TEXTCOLOR', (1, 0), (1, 0), neutral_gray),
            ('FONTSIZE', (0, 1), (1, 1), 9),
            ('TEXTCOLOR', (0, 1), (1, 1), neutral_gray),
            ('BOTTOMPADDING', (0, 1), (-1, 1), 10),
            ('TOPPADDING', (0, 1), (-1, 1), 5),
        ]))
        story.append(header_table)
        story.append(Spacer(1, 0.15*inch))
        
        # User information box (professional card style)
        user_info_data = [
            ["INFORMAÇÕES DO CLIENTE", "DETALHES DO RELATÓRIO"],
            ["Usuário:", data["user"]["username"], "Período:", f"{data['filters']['start_date'] or 'Início'} a {data['filters']['end_date'] or 'Hoje'}"],
            ["Email:", data["user"]["email"], "Data de Geração:", datetime.now().strftime('%d/%m/%Y %H:%M:%S')],
        ]
        
        if data["filters"]["wallet_id"]:
            wallet_name = next((w["name"] for w in data["wallets"] if w["id"] == str(data["filters"]["wallet_id"])), "Todas as carteiras")
            user_info_data.append(["Carteira:", wallet_name, "Tipo de Relatório:", "Exportação Completa"])
        
        # Section selections (for conditional rendering)
        # Use the same logic as prepare_export_data to ensure consistency
        if section_selections is None:
            sections_selected = {"summary", "transactions", "charts"}
        else:
            sections_selected = set(section_selections)
        
        # Add section count
        sections_count = len(sections_selected)
        user_info_data.append(["Seções Incluídas:", f"{sections_count} seções", "Status:", "Concluído"])
        
        # Calculate table width to fit within page margins (A4 = 8.27 inch, margins = 0.75 each side = 6.77 inch available)
        available_width = A4[0] - 2 * 0.75 * inch  # Account for margins
        # Use proportional widths that fit within available space
        user_info_table = Table(user_info_data, colWidths=[1.5*inch, 2.0*inch, 1.5*inch, 1.77*inch])
        user_info_table.setStyle(TableStyle([
            # Header row
            ('BACKGROUND', (0, 0), (-1, 0), primary_blue),
            ('TEXTCOLOR', (0, 0), (-1, 0), bg_white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            # Label columns
            ('BACKGROUND', (0, 1), (0, -1), bg_light_blue),
            ('BACKGROUND', (2, 1), (2, -1), bg_light_blue),
            ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (2, 1), (2, -1), 'Helvetica-Bold'),
            # Data rows
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, light_gray),
            ('TEXTCOLOR', (0, 1), (-1, -1), dark_gray),
        ]))
        story.append(user_info_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Resumo Financeiro (conditional) - Enhanced with cards
        # Always show summary if data exists, even if not explicitly selected (for better user experience)
        if ("summary" in sections_selected or section_selections is None) and "summary" in data and data.get("summary"):
            story.append(Paragraph("RESUMO FINANCEIRO", section_header_style))
            story.append(Spacer(1, 0.15*inch))
            
            # Enhanced summary with net worth calculation
            total_assets = sum(float(w.get("balance", 0)) for w in data.get("wallets", []))
            total_debts = sum(float(d.get("current_balance", 0)) for d in data.get("debts", []))
            total_investments = sum(float(inv.get("total_value", 0)) for inv in data.get("investments", []))
            net_worth = total_assets + total_investments - total_debts
            
            # Key metrics cards (2x2 grid)
            metrics_cards = [
                [["Receitas Totais", f"R$ {float(data['summary']['total_income']):,.2f}", success_green],
                 ["Despesas Totais", f"R$ {float(data['summary']['total_expense']):,.2f}", danger_red]],
                [["Saldo Disponível", f"R$ {float(data['summary']['balance']):,.2f}", primary_blue],
                 ["Patrimônio Líquido", f"R$ {net_worth:,.2f}", success_green if net_worth >= 0 else danger_red]]
            ]
            
            for card_row in metrics_cards:
                row_tables = []
                for card in card_row:
                    card_table = Table([[card[0]], [card[1]]], colWidths=[2.9*inch])
                    card_table.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (-1, 0), card[2]),
                        ('TEXTCOLOR', (0, 0), (-1, 0), bg_white),
                        ('BACKGROUND', (0, 1), (-1, 1), bg_white),
                        ('TEXTCOLOR', (0, 1), (-1, 1), dark_gray),
                        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                        ('FONTSIZE', (0, 0), (-1, 0), 10),
                        ('FONTSIZE', (0, 1), (-1, 1), 14),
                        ('FONTNAME', (0, 1), (-1, 1), 'Helvetica-Bold'),
                        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
                        ('TOPPADDING', (0, 0), (-1, -1), 10),
                        ('LEFTPADDING', (0, 0), (-1, -1), 10),
                        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
                        ('GRID', (0, 0), (-1, -1), 0.5, light_gray),
                    ]))
                    row_tables.append(card_table)
                
                # Create row table with cards side by side
                # Use available width minus some padding
                card_width = (available_width - 0.2*inch) / 2
                row_table = Table([[row_tables[0], row_tables[1]]], colWidths=[card_width, card_width])
                row_table.setStyle(TableStyle([
                    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ]))
                story.append(row_table)
                story.append(Spacer(1, 0.15*inch))
            
            # Detailed breakdown table
            breakdown_data = [
                ["Detalhamento", "Valor"],
                ["Ativos Totais (Carteiras)", f"R$ {total_assets:,.2f}"],
                ["Investimentos Totais", f"R$ {total_investments:,.2f}"],
                ["Dívidas Totais", f"R$ {total_debts:,.2f}"],
            ]
            
            # Use available width for breakdown table
            breakdown_table = Table(breakdown_data, colWidths=[available_width * 0.5, available_width * 0.5])
            breakdown_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), secondary_blue),
                ('TEXTCOLOR', (0, 0), (-1, 0), bg_white),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('ALIGN', (1, 1), (1, -1), 'RIGHT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('FONTSIZE', (0, 1), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [bg_white, bg_light_gray]),
                ('GRID', (0, 0), (-1, -1), 0.5, light_gray),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('FONTNAME', (1, 2), (1, 2), 'Helvetica-Bold'),  # Investments bold
                ('FONTNAME', (1, 3), (1, 3), 'Helvetica-Bold'),  # Debts bold
            ]))
            story.append(breakdown_table)
            story.append(Spacer(1, 0.3*inch))
        
        # Gráficos e Análises (conditional)
        if "charts" in sections_selected and data.get("charts_data"):
            story.append(PageBreak())
            story.append(Paragraph("GRÁFICOS E ANÁLISES", section_header_style))
            
            for chart_name, chart_data in data["charts_data"].items():
                if not chart_data:
                    continue
                
                chart_path = self._generate_chart(chart_name, chart_data)
                if chart_path and os.path.exists(chart_path):
                    img = Image(chart_path, width=5*inch, height=3.5*inch)
                    story.append(img)
                    story.append(Spacer(1, 0.2*inch))
                    os.remove(chart_path)  # Limpar arquivo temporário
        
        # Render all other sections conditionally (with enhanced colors)
        # Pass available_width to all render methods
        self._render_transactions_section(story, data, sections_selected, section_header_style, primary_blue, bg_white, bg_light_gray, light_gray, success_green, danger_red, dark_gray, secondary_blue, available_width)
        self._render_debts_section(story, data, sections_selected, section_header_style, primary_blue, bg_white, bg_light_gray, light_gray, danger_red, dark_gray, secondary_blue, available_width)
        self._render_credit_cards_section(story, data, sections_selected, section_header_style, primary_blue, bg_white, bg_light_gray, light_gray, warning_yellow, dark_gray, secondary_blue, available_width)
        self._render_investments_section(story, data, sections_selected, section_header_style, primary_blue, bg_white, bg_light_gray, light_gray, success_green, dark_gray, secondary_blue, accent_purple, available_width)
        self._render_savings_section(story, data, sections_selected, section_header_style, primary_blue, bg_white, bg_light_gray, light_gray, success_green, dark_gray, secondary_blue, accent_teal, available_width)
        self._render_budgets_section(story, data, sections_selected, section_header_style, primary_blue, bg_white, bg_light_gray, light_gray, success_green, danger_red, dark_gray, secondary_blue, available_width)
        self._render_bills_section(story, data, sections_selected, section_header_style, primary_blue, bg_white, bg_light_gray, light_gray, warning_yellow, dark_gray, secondary_blue, available_width)
        self._render_loans_section(story, data, sections_selected, section_header_style, primary_blue, bg_white, bg_light_gray, light_gray, neutral_gray, dark_gray, secondary_blue, available_width)
        self._render_subscriptions_section(story, data, sections_selected, section_header_style, primary_blue, bg_white, bg_light_gray, light_gray, neutral_gray, dark_gray, secondary_blue, available_width)
        self._render_income_sources_section(story, data, sections_selected, section_header_style, primary_blue, bg_white, bg_light_gray, light_gray, success_green, dark_gray, secondary_blue, available_width)
        self._render_recurring_transactions_section(story, data, sections_selected, section_header_style, primary_blue, bg_white, bg_light_gray, light_gray, dark_gray, secondary_blue, available_width)
        self._render_wishlist_section(story, data, sections_selected, section_header_style, primary_blue, bg_white, bg_light_gray, light_gray, dark_gray, secondary_blue, available_width)
        self._render_calendar_events_section(story, data, sections_selected, section_header_style, primary_blue, bg_white, bg_light_gray, light_gray, dark_gray, secondary_blue, available_width)
        self._render_reminders_section(story, data, sections_selected, section_header_style, primary_blue, bg_white, bg_light_gray, light_gray, dark_gray, secondary_blue, available_width)
        
        # Professional footer with metadata
        story.append(Spacer(1, 0.4*inch))
        footer_line = Table([[f"Relatório gerado em {datetime.now().strftime('%d/%m/%Y às %H:%M:%S')} | Finamente - Sistema de Gestão Financeira Pessoal"]], 
                           colWidths=[6*inch])
        footer_line.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), bg_light_blue),
            ('TEXTCOLOR', (0, 0), (-1, -1), neutral_gray),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('LEFTPADDING', (0, 0), (-1, -1), 10),
            ('RIGHTPADDING', (0, 0), (-1, -1), 10),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        story.append(footer_line)
        
        # Build PDF with enhanced page numbers using SimpleDocTemplate callbacks
        def on_first_page(canvas_obj, doc):
            canvas_obj.setFont("Helvetica", 8)
            canvas_obj.setFillColor(neutral_gray)
            # Draw footer line
            canvas_obj.setStrokeColor(light_gray)
            canvas_obj.setLineWidth(0.5)
            canvas_obj.line(50, 40, A4[0] - 50, 40)
            # Page number and metadata
            canvas_obj.drawRightString(A4[0] - 50, 25, "Página 1")
            canvas_obj.drawString(50, 25, f"Finamente | {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
        
        def on_later_pages(canvas_obj, doc):
            canvas_obj.setFont("Helvetica", 8)
            canvas_obj.setFillColor(neutral_gray)
            # Draw footer line
            canvas_obj.setStrokeColor(light_gray)
            canvas_obj.setLineWidth(0.5)
            canvas_obj.line(50, 40, A4[0] - 50, 40)
            # Page number and metadata
            canvas_obj.drawRightString(A4[0] - 50, 25, f"Página {canvas_obj.getPageNumber()}")
            canvas_obj.drawString(50, 25, f"Finamente | {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
        
        # Configure document margins
        doc.leftMargin = 0.75*inch
        doc.rightMargin = 0.75*inch
        doc.topMargin = 0.75*inch
        doc.bottomMargin = 1*inch
        
        doc.build(story, onFirstPage=on_first_page, onLaterPages=on_later_pages)
        buffer.seek(0)
        return buffer
    
    def _render_transactions_section(self, story, data, sections_selected, section_header_style, primary_blue, bg_white, bg_light_gray, light_gray, success_green, danger_red, dark_gray=None, secondary_blue=None, available_width=None):
        """Render transactions section."""
        # Always show transactions if data exists, even if not explicitly selected (for better user experience)
        if ("transactions" not in sections_selected and sections_selected) or not data.get("transactions"):
            return
        
        if available_width is None:
            available_width = A4[0] - 2 * 0.75 * inch
        
        story.append(PageBreak())
        story.append(Paragraph("TRANSAÇÕES", section_header_style))
        
        trans_headers = ["Data", "Descrição", "Categoria", "Tipo", "Valor", "Status"]
        trans_data = [trans_headers]
        
        for trans in data["transactions"][:500]:  # Limit to 500 for performance
            trans_type = trans.get("type", "")
            value = float(trans.get("value", 0))
            trans_data.append([
                trans.get("due_date", "")[:10] if trans.get("due_date") else "",
                (trans.get("description", "") or "")[:40],
                (trans.get("category_name", "") or "")[:25],
                "Receita" if trans_type == "income" else "Despesa",
                f"R$ {value:,.2f}",
                trans.get("status", "").capitalize() if trans.get("status") else ""
            ])
        
        # Adjust column widths to fit within page
        trans_table = Table(trans_data, colWidths=[
            available_width * 0.13,  # Data
            available_width * 0.35,  # Descrição
            available_width * 0.20,  # Categoria
            available_width * 0.12,  # Tipo
            available_width * 0.12,  # Valor
            available_width * 0.08   # Status
        ])
        
        # Style rows based on type
        table_style = TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), primary_blue),
            ('TEXTCOLOR', (0, 0), (-1, 0), bg_white),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('ALIGN', (4, 1), (4, -1), 'RIGHT'),  # Amount right-aligned
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('TOPPADDING', (0, 0), (-1, 0), 12),
            ('GRID', (0, 0), (-1, -1), 0.5, light_gray),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [bg_white, bg_light_gray]),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ])
        
        # Color code amounts by type
        for i in range(1, len(trans_data)):
            if i > 500:  # Safety limit
                break
            if trans_data[i][3] == "Receita":
                table_style.add('TEXTCOLOR', (4, i), (4, i), success_green)
                table_style.add('FONTNAME', (4, i), (4, i), 'Helvetica-Bold')
            else:
                table_style.add('TEXTCOLOR', (4, i), (4, i), danger_red)
                table_style.add('FONTNAME', (4, i), (4, i), 'Helvetica-Bold')
        
        trans_table.setStyle(table_style)
        story.append(trans_table)
        story.append(Spacer(1, 0.3*inch))
    
    def _render_debts_section(self, story, data, sections_selected, section_header_style, primary_blue, bg_white, bg_light_gray, light_gray, danger_red, dark_gray=None, secondary_blue=None, available_width=None):
        """Render debts section."""
        if "debts" not in sections_selected or not data.get("debts"):
            return
        
        if available_width is None:
            available_width = A4[0] - 2 * 0.75 * inch
        
        story.append(PageBreak())
        story.append(Paragraph("DÍVIDAS", section_header_style))
        
        headers = ["Credor", "Tipo", "Valor Total", "Saldo Atual", "Taxa (%)", "Parcela Mín.", "Vencimento", "Status"]
        table_data = [headers]
        
        for debt in data["debts"]:
            table_data.append([
                (debt.get("creditor_name", "") or "")[:25],
                debt.get("debt_type", "")[:15],
                f"R$ {debt.get('total_amount', 0):,.2f}",
                f"R$ {debt.get('current_balance', 0):,.2f}",
                f"{debt.get('interest_rate', 0):.2f}%" if debt.get("interest_rate") else "N/A",
                f"R$ {debt.get('minimum_payment', 0):,.2f}" if debt.get("minimum_payment") else "N/A",
                debt.get("due_date", "")[:10] if debt.get("due_date") else "N/A",
                debt.get("status", "").capitalize(),
            ])
        
        # Debts table - 8 columns
        col_width_ratio = available_width / 8.5
        table = Table(table_data, colWidths=[
            col_width_ratio * 1.5,  # Credor
            col_width_ratio * 1.0,  # Tipo
            col_width_ratio * 1.0,  # Valor Total
            col_width_ratio * 1.0,  # Saldo Atual
            col_width_ratio * 0.8,  # Taxa
            col_width_ratio * 1.0,  # Parcela Mín
            col_width_ratio * 1.0,  # Vencimento
            col_width_ratio * 0.7   # Status
        ])
        table.setStyle(self._get_table_style(primary_blue, bg_white, bg_light_gray, light_gray, dark_gray, secondary_blue))
        story.append(table)
        story.append(Spacer(1, 0.3*inch))
    
    def _render_credit_cards_section(self, story, data, sections_selected, section_header_style, primary_blue, bg_white, bg_light_gray, light_gray, warning_yellow, dark_gray=None, secondary_blue=None, available_width=None):
        """Render credit cards section."""
        if "credit_cards" not in sections_selected or not data.get("credit_cards"):
            return
        
        if available_width is None:
            available_width = A4[0] - 2 * 0.75 * inch
        
        story.append(PageBreak())
        story.append(Paragraph("CARTÕES DE CRÉDITO", section_header_style))
        
        headers = ["Nome", "Bandeira", "Saldo", "Limite", "Disponível", "Utilização (%)", "Vencimento", "Status"]
        table_data = [headers]
        
        for card in data["credit_cards"]:
            utilization = card.get("utilization", 0)
            table_data.append([
                (card.get("name", "") or "")[:25],
                card.get("brand", "")[:15],
                f"R$ {card.get('balance', 0):,.2f}",
                f"R$ {card.get('limit', 0):,.2f}",
                f"R$ {card.get('available_credit', 0):,.2f}",
                f"{utilization:.1f}%",
                card.get("payment_due_date", "")[:10] if card.get("payment_due_date") else "N/A",
                card.get("status", "").capitalize(),
            ])
        
        # Credit cards table - 8 columns
        col_width_ratio = available_width / 8.5
        table = Table(table_data, colWidths=[
            col_width_ratio * 1.3,  # Nome
            col_width_ratio * 1.0,  # Bandeira
            col_width_ratio * 1.0,  # Saldo
            col_width_ratio * 1.0,  # Limite
            col_width_ratio * 1.0,  # Disponível
            col_width_ratio * 1.0,  # Utilização
            col_width_ratio * 1.0,  # Vencimento
            col_width_ratio * 0.7   # Status
        ])
        table.setStyle(self._get_table_style(primary_blue, bg_white, bg_light_gray, light_gray, dark_gray, secondary_blue))
        story.append(table)
        story.append(Spacer(1, 0.3*inch))
    
    def _render_investments_section(self, story, data, sections_selected, section_header_style, primary_blue, bg_white, bg_light_gray, light_gray, success_green, dark_gray=None, secondary_blue=None, accent_purple=None, available_width=None):
        """Render investments section."""
        if "investments" not in sections_selected or not data.get("investments"):
            return
        
        if available_width is None:
            available_width = A4[0] - 2 * 0.75 * inch
        
        story.append(PageBreak())
        story.append(Paragraph("INVESTIMENTOS", section_header_style))
        
        headers = ["Nome", "Símbolo", "Tipo", "Compra", "Quantidade", "Preço Atual", "Valor Total", "Lucro/Prejuízo", "ROI (%)", "Status"]
        table_data = [headers]
        
        for inv in data["investments"]:
            profit_loss = inv.get("profit_loss", 0)
            table_data.append([
                (inv.get("name", "") or "")[:20],
                (inv.get("symbol", "") or "")[:10],
                inv.get("investment_type", "")[:15],
                inv.get("purchase_date", "")[:10] if inv.get("purchase_date") else "",
                f"{inv.get('quantity', 0):,.2f}",
                f"R$ {inv.get('current_price', 0):,.2f}",
                f"R$ {inv.get('total_value', 0):,.2f}",
                f"R$ {profit_loss:,.2f}",
                f"{inv.get('roi', 0):.2f}%",
                inv.get("status", "").capitalize(),
            ])
        
        # Investments table - 10 columns, need to be more compact
        col_width_ratio = available_width / 11
        table = Table(table_data, colWidths=[
            col_width_ratio * 1.2,  # Nome
            col_width_ratio * 0.8,  # Símbolo
            col_width_ratio * 1.0,  # Tipo
            col_width_ratio * 0.9,  # Compra
            col_width_ratio * 1.0,  # Quantidade
            col_width_ratio * 1.0,  # Preço Atual
            col_width_ratio * 1.0,  # Valor Total
            col_width_ratio * 1.0,  # Lucro/Prejuízo
            col_width_ratio * 0.8,  # ROI
            col_width_ratio * 0.7   # Status
        ])
        table.setStyle(self._get_table_style(primary_blue, bg_white, bg_light_gray, light_gray, dark_gray, secondary_blue))
        story.append(table)
        story.append(Spacer(1, 0.3*inch))
    
    def _render_savings_section(self, story, data, sections_selected, section_header_style, primary_blue, bg_white, bg_light_gray, light_gray, success_green, dark_gray=None, secondary_blue=None, accent_teal=None, available_width=None):
        """Render savings goals section."""
        if "savings" not in sections_selected or not data.get("savings"):
            return
        
        if available_width is None:
            available_width = A4[0] - 2 * 0.75 * inch
        
        story.append(PageBreak())
        story.append(Paragraph("METAS DE POUPANÇA", section_header_style))
        
        headers = ["Nome", "Meta", "Atual", "Progresso (%)", "Data Meta", "Prioridade", "Status"]
        table_data = [headers]
        
        for saving in data["savings"]:
            progress = saving.get("progress", 0)
            table_data.append([
                (saving.get("name", "") or "")[:30],
                f"R$ {saving.get('target_amount', 0):,.2f}",
                f"R$ {saving.get('current_amount', 0):,.2f}",
                f"{progress:.1f}%",
                saving.get("target_date", "")[:10] if saving.get("target_date") else "N/A",
                saving.get("priority", "").capitalize() if saving.get("priority") else "N/A",
                saving.get("status", "").capitalize(),
            ])
        
        # Savings table - 7 columns
        col_width_ratio = available_width / 10.5
        table = Table(table_data, colWidths=[
            col_width_ratio * 2.0,  # Nome
            col_width_ratio * 1.2,  # Meta
            col_width_ratio * 1.2,  # Atual
            col_width_ratio * 1.0,  # Progresso
            col_width_ratio * 1.0,  # Data Meta
            col_width_ratio * 1.0,  # Prioridade
            col_width_ratio * 1.0   # Status
        ])
        table.setStyle(self._get_table_style(primary_blue, bg_white, bg_light_gray, light_gray, dark_gray, secondary_blue))
        story.append(table)
        story.append(Spacer(1, 0.3*inch))
    
    def _render_budgets_section(self, story, data, sections_selected, section_header_style, primary_blue, bg_white, bg_light_gray, light_gray, success_green, danger_red, dark_gray=None, secondary_blue=None, available_width=None):
        """Render budgets section."""
        if "budgets" not in sections_selected or not data.get("budgets"):
            return
        
        if available_width is None:
            available_width = A4[0] - 2 * 0.75 * inch
        
        story.append(PageBreak())
        story.append(Paragraph("ORÇAMENTOS", section_header_style))
        
        headers = ["Período", "Categoria", "Orçado", "Gasto", "Restante", "Uso (%)", "Status"]
        table_data = [headers]
        
        for budget in data["budgets"]:
            percentage = budget.get("percentage_used", 0)
            table_data.append([
                budget.get("period", "").capitalize(),
                budget.get("category_id", "")[:25] if budget.get("category_id") else "Geral",
                f"R$ {budget.get('amount', 0):,.2f}",
                f"R$ {budget.get('spent', 0):,.2f}",
                f"R$ {budget.get('remaining', 0):,.2f}",
                f"{percentage:.1f}%",
                budget.get("status", "").capitalize(),
            ])
        
        # Budgets table - 7 columns
        col_width_ratio = available_width / 9.2
        table = Table(table_data, colWidths=[
            col_width_ratio * 1.0,  # Período
            col_width_ratio * 1.5,  # Categoria
            col_width_ratio * 1.2,  # Orçado
            col_width_ratio * 1.2,  # Gasto
            col_width_ratio * 1.2,  # Restante
            col_width_ratio * 1.0,  # Uso
            col_width_ratio * 1.0   # Status
        ])
        table.setStyle(self._get_table_style(primary_blue, bg_white, bg_light_gray, light_gray, dark_gray, secondary_blue))
        story.append(table)
        story.append(Spacer(1, 0.3*inch))
    
    def _render_bills_section(self, story, data, sections_selected, section_header_style, primary_blue, bg_white, bg_light_gray, light_gray, warning_yellow, dark_gray=None, secondary_blue=None, available_width=None):
        """Render bills section."""
        if "bills" not in sections_selected or not data.get("bills"):
            return
        
        if available_width is None:
            available_width = A4[0] - 2 * 0.75 * inch
        
        story.append(PageBreak())
        story.append(Paragraph("CONTAS A PAGAR", section_header_style))
        
        headers = ["Nome", "Tipo", "Valor", "Vencimento", "Pagamento", "Status"]
        table_data = [headers]
        
        for bill in data["bills"]:
            table_data.append([
                (bill.get("name", "") or "")[:30],
                bill.get("bill_type", "").capitalize()[:20],
                f"R$ {bill.get('amount', 0):,.2f}",
                bill.get("due_date", "")[:10] if bill.get("due_date") else "N/A",
                bill.get("paid_date", "")[:10] if bill.get("paid_date") else "Pendente",
                bill.get("status", "").capitalize(),
            ])
        
        # Bills table - 6 columns
        col_width_ratio = available_width / 8.5
        table = Table(table_data, colWidths=[
            col_width_ratio * 2.0,  # Nome
            col_width_ratio * 1.5,  # Tipo
            col_width_ratio * 1.2,  # Valor
            col_width_ratio * 1.2,  # Vencimento
            col_width_ratio * 1.2,  # Pagamento
            col_width_ratio * 1.0   # Status
        ])
        table.setStyle(self._get_table_style(primary_blue, bg_white, bg_light_gray, light_gray, dark_gray, secondary_blue))
        story.append(table)
        story.append(Spacer(1, 0.3*inch))
    
    def _render_loans_section(self, story, data, sections_selected, section_header_style, primary_blue, bg_white, bg_light_gray, light_gray, neutral_gray, dark_gray=None, secondary_blue=None, available_width=None):
        """Render loans section."""
        if "loans" not in sections_selected or not data.get("loans"):
            return
        
        if available_width is None:
            available_width = A4[0] - 2 * 0.75 * inch
        
        story.append(PageBreak())
        story.append(Paragraph("EMPRÉSTIMOS", section_header_style))
        
        headers = ["Nome", "Tipo", "Direção", "Valor", "Taxa (%)", "Início", "Fim", "Parcela", "Saldo", "Status"]
        table_data = [headers]
        
        for loan in data["loans"]:
            table_data.append([
                (loan.get("name", "") or "")[:25],
                loan.get("loan_type", "")[:15],
                loan.get("direction", "").capitalize()[:10],
                f"R$ {loan.get('amount', 0):,.2f}",
                f"{loan.get('interest_rate', 0):.2f}%" if loan.get("interest_rate") else "N/A",
                loan.get("start_date", "")[:10] if loan.get("start_date") else "N/A",
                loan.get("end_date", "")[:10] if loan.get("end_date") else "N/A",
                f"R$ {loan.get('monthly_payment', 0):,.2f}" if loan.get("monthly_payment") else "N/A",
                f"R$ {loan.get('remaining_balance', 0):,.2f}" if loan.get("remaining_balance") else "N/A",
                loan.get("status", "").capitalize(),
            ])
        
        # Loans table - 10 columns, need to be compact
        col_width_ratio = available_width / 11
        table = Table(table_data, colWidths=[
            col_width_ratio * 1.2,  # Nome
            col_width_ratio * 1.0,  # Tipo
            col_width_ratio * 0.9,  # Direção
            col_width_ratio * 1.0,  # Valor
            col_width_ratio * 0.9,  # Taxa
            col_width_ratio * 1.0,  # Início
            col_width_ratio * 1.0,  # Fim
            col_width_ratio * 1.0,  # Parcela
            col_width_ratio * 1.0,  # Saldo
            col_width_ratio * 0.7   # Status
        ])
        table.setStyle(self._get_table_style(primary_blue, bg_white, bg_light_gray, light_gray, dark_gray, secondary_blue))
        story.append(table)
        story.append(Spacer(1, 0.3*inch))
    
    def _render_subscriptions_section(self, story, data, sections_selected, section_header_style, primary_blue, bg_white, bg_light_gray, light_gray, neutral_gray, dark_gray=None, secondary_blue=None, available_width=None):
        """Render subscriptions section."""
        if "subscriptions" not in sections_selected or not data.get("subscriptions"):
            return
        
        if available_width is None:
            available_width = A4[0] - 2 * 0.75 * inch
        
        story.append(PageBreak())
        story.append(Paragraph("ASSINATURAS", section_header_style))
        
        headers = ["Nome", "Tipo", "Custo", "Frequência", "Próxima Cobrança", "Renovação", "Status"]
        table_data = [headers]
        
        for sub in data["subscriptions"]:
            table_data.append([
                (sub.get("name", "") or "")[:30],
                sub.get("subscription_type", "").capitalize()[:20],
                f"R$ {sub.get('cost', 0):,.2f}",
                sub.get("billing_frequency", "").capitalize()[:15],
                sub.get("next_billing_date", "")[:10] if sub.get("next_billing_date") else "N/A",
                sub.get("renewal_date", "")[:10] if sub.get("renewal_date") else "N/A",
                sub.get("status", "").capitalize(),
            ])
        
        # Subscriptions table - 7 columns
        col_width_ratio = available_width / 10.7
        table = Table(table_data, colWidths=[
            col_width_ratio * 2.0,  # Nome
            col_width_ratio * 1.5,  # Tipo
            col_width_ratio * 1.2,  # Custo
            col_width_ratio * 1.3,  # Frequência
            col_width_ratio * 1.3,  # Próxima Cobrança
            col_width_ratio * 1.3,  # Renovação
            col_width_ratio * 1.0   # Status
        ])
        table.setStyle(self._get_table_style(primary_blue, bg_white, bg_light_gray, light_gray, dark_gray, secondary_blue))
        story.append(table)
        story.append(Spacer(1, 0.3*inch))
    
    def _render_income_sources_section(self, story, data, sections_selected, section_header_style, primary_blue, bg_white, bg_light_gray, light_gray, success_green, dark_gray=None, secondary_blue=None, available_width=None):
        """Render income sources section."""
        if "income_sources" not in sections_selected or not data.get("income_sources"):
            return
        
        if available_width is None:
            available_width = A4[0] - 2 * 0.75 * inch
        
        story.append(PageBreak())
        story.append(Paragraph("FONTES DE RENDA", section_header_style))
        
        headers = ["Nome", "Tipo", "Valor", "Frequência", "Próximo Pagamento", "Status"]
        table_data = [headers]
        
        for source in data["income_sources"]:
            table_data.append([
                (source.get("name", "") or "")[:30],
                source.get("income_source_type", "").capitalize()[:20],
                f"R$ {source.get('amount', 0):,.2f}",
                source.get("payment_frequency", "").capitalize()[:15] if source.get("payment_frequency") else "N/A",
                source.get("next_payment_date", "")[:10] if source.get("next_payment_date") else "N/A",
                source.get("status", "").capitalize(),
            ])
        
        # Income sources table - 6 columns
        col_width_ratio = available_width / 9.1
        table = Table(table_data, colWidths=[
            col_width_ratio * 2.0,  # Nome
            col_width_ratio * 1.8,  # Tipo
            col_width_ratio * 1.3,  # Valor
            col_width_ratio * 1.5,  # Frequência
            col_width_ratio * 1.5,  # Próximo Pagamento
            col_width_ratio * 1.0   # Status
        ])
        table.setStyle(self._get_table_style(primary_blue, bg_white, bg_light_gray, light_gray, dark_gray, secondary_blue))
        story.append(table)
        story.append(Spacer(1, 0.3*inch))
    
    def _render_recurring_transactions_section(self, story, data, sections_selected, section_header_style, primary_blue, bg_white, bg_light_gray, light_gray, dark_gray=None, secondary_blue=None, available_width=None):
        """Render recurring transactions section."""
        if "recurring_transactions" not in sections_selected or not data.get("recurring_transactions"):
            return
        
        if available_width is None:
            available_width = A4[0] - 2 * 0.75 * inch
        
        story.append(PageBreak())
        story.append(Paragraph("TRANSAÇÕES RECORRENTES", section_header_style))
        
        headers = ["Descrição", "Tipo", "Valor", "Frequência", "Próxima Ocorrência", "Status"]
        table_data = [headers]
        
        for rec in data["recurring_transactions"]:
            table_data.append([
                (rec.get("description", "") or "")[:35],
                rec.get("transaction_type", "").capitalize(),
                f"R$ {rec.get('amount', 0):,.2f}",
                rec.get("frequency", "").capitalize(),
                rec.get("next_occurrence", "")[:10] if rec.get("next_occurrence") else "N/A",
                rec.get("status", "").capitalize(),
            ])
        
        # Recurring transactions table - 6 columns
        col_width_ratio = available_width / 9.5
        table = Table(table_data, colWidths=[
            col_width_ratio * 2.5,  # Descrição
            col_width_ratio * 1.2,  # Tipo
            col_width_ratio * 1.2,  # Valor
            col_width_ratio * 1.3,  # Frequência
            col_width_ratio * 1.5,  # Próxima Ocorrência
            col_width_ratio * 1.0   # Status
        ])
        table.setStyle(self._get_table_style(primary_blue, bg_white, bg_light_gray, light_gray, dark_gray, secondary_blue))
        story.append(table)
        story.append(Spacer(1, 0.3*inch))
    
    def _render_wishlist_section(self, story, data, sections_selected, section_header_style, primary_blue, bg_white, bg_light_gray, light_gray, dark_gray=None, secondary_blue=None, available_width=None):
        """Render wishlist section."""
        if "wishlist" not in sections_selected or not data.get("wishlist"):
            return
        
        if available_width is None:
            available_width = A4[0] - 2 * 0.75 * inch
        
        story.append(PageBreak())
        story.append(Paragraph("LISTA DE DESEJOS", section_header_style))
        
        headers = ["Nome", "Preço", "Prioridade", "Data Meta", "Data Compra", "Status"]
        table_data = [headers]
        
        for item in data["wishlist"]:
            table_data.append([
                (item.get("name", "") or "")[:35],
                f"R$ {item.get('price', 0):,.2f}",
                item.get("priority", "").capitalize() if item.get("priority") else "N/A",
                item.get("target_date", "")[:10] if item.get("target_date") else "N/A",
                item.get("purchase_date", "")[:10] if item.get("purchase_date") else "Não comprado",
                item.get("status", "").capitalize(),
            ])
        
        # Wishlist table - 6 columns
        col_width_ratio = available_width / 9.6
        table = Table(table_data, colWidths=[
            col_width_ratio * 2.5,  # Nome
            col_width_ratio * 1.3,  # Preço
            col_width_ratio * 1.2,  # Prioridade
            col_width_ratio * 1.3,  # Data Meta
            col_width_ratio * 1.3,  # Data Compra
            col_width_ratio * 1.0   # Status
        ])
        table.setStyle(self._get_table_style(primary_blue, bg_white, bg_light_gray, light_gray, dark_gray, secondary_blue))
        story.append(table)
        story.append(Spacer(1, 0.3*inch))
    
    def _render_calendar_events_section(self, story, data, sections_selected, section_header_style, primary_blue, bg_white, bg_light_gray, light_gray, dark_gray=None, secondary_blue=None, available_width=None):
        """Render calendar events section."""
        if "calendar_events" not in sections_selected or not data.get("calendar_events"):
            return
        
        if available_width is None:
            available_width = A4[0] - 2 * 0.75 * inch
        
        story.append(PageBreak())
        story.append(Paragraph("EVENTOS DO CALENDÁRIO", section_header_style))
        
        headers = ["Nome", "Tipo", "Data", "Hora", "Status", "Prioridade"]
        table_data = [headers]
        
        for event in data["calendar_events"]:
            table_data.append([
                (event.get("name", "") or "")[:35],
                event.get("event_type", "").capitalize()[:20],
                event.get("event_date", "")[:10] if event.get("event_date") else "N/A",
                event.get("event_time", "")[:8] if event.get("event_time") else "N/A",
                event.get("status", "").capitalize(),
                event.get("priority", "").capitalize() if event.get("priority") else "N/A",
            ])
        
        # Calendar events table - 6 columns
        col_width_ratio = available_width / 9.4
        table = Table(table_data, colWidths=[
            col_width_ratio * 2.5,  # Nome
            col_width_ratio * 1.5,  # Tipo
            col_width_ratio * 1.2,  # Data
            col_width_ratio * 1.0,  # Hora
            col_width_ratio * 1.2,  # Status
            col_width_ratio * 1.0   # Prioridade
        ])
        table.setStyle(self._get_table_style(primary_blue, bg_white, bg_light_gray, light_gray, dark_gray, secondary_blue))
        story.append(table)
        story.append(Spacer(1, 0.3*inch))
    
    def _render_reminders_section(self, story, data, sections_selected, section_header_style, primary_blue, bg_white, bg_light_gray, light_gray, dark_gray=None, secondary_blue=None, available_width=None):
        """Render reminders section."""
        if "reminders" not in sections_selected or not data.get("reminders"):
            return
        
        if available_width is None:
            available_width = A4[0] - 2 * 0.75 * inch
        
        story.append(PageBreak())
        story.append(Paragraph("LEMBRETES", section_header_style))
        
        headers = ["Nome", "Tipo", "Data de Vencimento", "Status", "Prioridade", "Frequência"]
        table_data = [headers]
        
        for reminder in data["reminders"]:
            table_data.append([
                (reminder.get("name", "") or "")[:35],
                reminder.get("reminder_type", "").capitalize()[:20],
                reminder.get("due_date", "")[:10] if reminder.get("due_date") else "N/A",
                reminder.get("status", "").capitalize(),
                reminder.get("priority", "").capitalize(),
                reminder.get("frequency", "").capitalize() if reminder.get("frequency") else "N/A",
            ])
        
        # Reminders table - 6 columns
        col_width_ratio = available_width / 9.2
        table = Table(table_data, colWidths=[
            col_width_ratio * 2.2,  # Nome
            col_width_ratio * 1.5,  # Tipo
            col_width_ratio * 1.5,  # Data de Vencimento
            col_width_ratio * 1.0,  # Status
            col_width_ratio * 1.0,  # Prioridade
            col_width_ratio * 1.0   # Frequência
        ])
        table.setStyle(self._get_table_style(primary_blue, bg_white, bg_light_gray, light_gray, dark_gray, secondary_blue))
        story.append(table)
        story.append(Spacer(1, 0.3*inch))
    
    def _get_table_style(self, primary_blue, bg_white, bg_light_gray, light_gray, dark_gray=None, secondary_blue=None):
        """Get enhanced standard table style for consistency."""
        dark_gray = dark_gray or colors.HexColor('#374151')
        secondary_blue = secondary_blue or colors.HexColor('#3b82f6')
        return TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), primary_blue),
            ('TEXTCOLOR', (0, 0), (-1, 0), bg_white),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('TOPPADDING', (0, 0), (-1, 0), 12),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, light_gray),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [bg_white, bg_light_gray]),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('TEXTCOLOR', (0, 1), (-1, -1), dark_gray),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ])
    
    def _generate_chart(self, chart_name: str, chart_data: List[Dict]) -> Optional[str]:
        """
        Gera um gráfico matplotlib e retorna o caminho do arquivo temporário.
        
        Args:
            chart_name: Nome/tipo do gráfico
            chart_data: Dados para o gráfico
        
        Returns:
            Caminho do arquivo temporário ou None
        """
        try:
            fig, ax = plt.subplots(figsize=(8, 6))
            
            if "top_income_categories" in chart_name or "top_expense_categories" in chart_name:
                categories = [item["category_name"][:20] for item in chart_data]
                totals = [float(item["total"]) for item in chart_data]
                colors_list = ['#28a745'] * len(categories) if "income" in chart_name else ['#dc3545'] * len(categories)
                
                ax.barh(categories, totals, color=colors_list)
                ax.set_xlabel('Valor (R$)', fontsize=12)
                ax.set_title('Top 10 Categorias', fontsize=14, fontweight='bold')
                ax.ticklabel_format(style='plain', axis='x')
                plt.tight_layout()
            
            elif "top_debt_categories" in chart_name:
                categories = [item["category_name"][:20] for item in chart_data]
                totals = [float(item["total"]) for item in chart_data]
                
                ax.barh(categories, totals, color='#ffc107')
                ax.set_xlabel('Valor Total (R$)', fontsize=12)
                ax.set_title('Top 10 Tipos de Dívidas', fontsize=14, fontweight='bold')
                ax.ticklabel_format(style='plain', axis='x')
                plt.tight_layout()
            
            elif "transaction_evolution" in chart_name:
                periods = [item["period"][:7] for item in chart_data]  # YYYY-MM format
                incomes = [float(item.get("income", 0)) for item in chart_data]
                expenses = [float(item.get("expense", 0)) for item in chart_data]
                
                x = range(len(periods))
                ax.plot(x, incomes, marker='o', label='Receitas', color='#28a745', linewidth=2)
                ax.plot(x, expenses, marker='s', label='Despesas', color='#dc3545', linewidth=2)
                ax.set_xticks(x)
                ax.set_xticklabels(periods, rotation=45, ha='right')
                ax.set_ylabel('Valor (R$)', fontsize=12)
                ax.set_title('Evolução de Transações', fontsize=14, fontweight='bold')
                ax.legend()
                ax.grid(True, alpha=0.3)
                plt.tight_layout()
            
            elif "category_distribution_pie" in chart_name:
                categories = [item["category_name"][:15] for item in chart_data]
                totals = [float(item["total"]) for item in chart_data]
                
                # Usar cores diferentes
                colors_list = plt.cm.Set3(range(len(categories)))
                ax.pie(totals, labels=categories, autopct='%1.1f%%', colors=colors_list, startangle=90)
                ax.set_title('Distribuição por Categoria', fontsize=14, fontweight='bold')
                plt.tight_layout()
            
            elif "balance_evolution" in chart_name:
                periods = [item["period"][:7] for item in chart_data]
                balances = [float(item["balance"]) for item in chart_data]
                
                x = range(len(periods))
                color = '#007bff'
                if balances[-1] < 0:
                    color = '#dc3545'
                ax.plot(x, balances, marker='o', color=color, linewidth=2)
                ax.fill_between(x, balances, alpha=0.3, color=color)
                ax.set_xticks(x)
                ax.set_xticklabels(periods, rotation=45, ha='right')
                ax.set_ylabel('Saldo (R$)', fontsize=12)
                ax.set_title('Evolução do Saldo', fontsize=14, fontweight='bold')
                ax.grid(True, alpha=0.3)
                ax.axhline(y=0, color='black', linestyle='--', linewidth=1)
                plt.tight_layout()
            
            # Salvar em arquivo temporário
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.png')
            temp_path = temp_file.name
            plt.savefig(temp_path, dpi=150, bbox_inches='tight')
            plt.close(fig)
            
            return temp_path
        
        except Exception as e:
            print(f"Erro ao gerar gráfico {chart_name}: {str(e)}")
            plt.close('all')
            return None
    
    def generate_xlsx(
        self,
        user_id: uuid.UUID,
        wallet_id: Optional[uuid.UUID] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        transaction_type: Optional[TransactionType] = None,
        chart_selections: Optional[Set[str]] = None
    ) -> io.BytesIO:
        """
        Gera um arquivo XLSX com múltiplas planilhas.
        
        Args:
            user_id: ID do usuário
            wallet_id: ID da carteira (opcional)
            start_date: Data inicial (opcional)
            end_date: Data final (opcional)
            transaction_type: Tipo de transação (opcional)
            chart_selections: Gráficos a incluir (opcional)
        
        Returns:
            BytesIO com o conteúdo do XLSX
        """
        data = self.prepare_export_data(
            user_id,
            wallet_id=wallet_id,
            start_date=start_date,
            end_date=end_date,
            transaction_type=transaction_type,
            chart_selections=chart_selections
        )
        
        buffer = io.BytesIO()
        workbook = xlsxwriter.Workbook(buffer, {'in_memory': True})
        
        # Formatação
        header_format = workbook.add_format({
            'bold': True,
            'bg_color': '#2c3e50',
            'font_color': 'white',
            'border': 1,
            'align': 'center',
            'valign': 'vcenter'
        })
        
        money_format = workbook.add_format({'num_format': 'R$ #,##0.00'})
        date_format = workbook.add_format({'num_format': 'dd/mm/yyyy'})
        
        # Planilha de Resumo
        summary_sheet = workbook.add_worksheet('Resumo')
        summary_sheet.write(0, 0, 'Resumo Financeiro', workbook.add_format({'bold': True, 'font_size': 14}))
        summary_sheet.write(2, 0, 'Usuário:', workbook.add_format({'bold': True}))
        summary_sheet.write(2, 1, data["user"]["username"])
        summary_sheet.write(3, 0, 'Período:', workbook.add_format({'bold': True}))
        summary_sheet.write(3, 1, f"{data['filters']['start_date'] or 'Início'} a {data['filters']['end_date'] or 'Hoje'}")
        
        summary_sheet.write(5, 0, 'Item', header_format)
        summary_sheet.write(5, 1, 'Valor', header_format)
        
        summary_sheet.write(6, 0, 'Receitas', money_format)
        summary_sheet.write(6, 1, float(data['summary']['total_income']), money_format)
        summary_sheet.write(7, 0, 'Despesas', money_format)
        summary_sheet.write(7, 1, float(data['summary']['total_expense']), money_format)
        summary_sheet.write(8, 0, 'Saldo', money_format)
        summary_sheet.write(8, 1, float(data['summary']['balance']), money_format)
        
        summary_sheet.set_column(0, 0, 20)
        summary_sheet.set_column(1, 1, 15)
        
        # Planilha de Transações
        if data["transactions"]:
            trans_sheet = workbook.add_worksheet('Transações')
            headers = ['Data', 'Descrição', 'Categoria', 'Tipo', 'Valor', 'Status']
            
            for col, header in enumerate(headers):
                trans_sheet.write(0, col, header, header_format)
            
            for row, trans in enumerate(data["transactions"], start=1):
                trans_sheet.write(row, 0, trans.get("due_date", "")[:10] if trans.get("due_date") else "", date_format)
                trans_sheet.write(row, 1, trans.get("description", ""))
                trans_sheet.write(row, 2, trans.get("category_name", "") if trans.get("category_name") else "")
                trans_sheet.write(row, 3, "Receita" if trans.get("type") == "income" else "Despesa")
                trans_sheet.write(row, 4, float(trans.get("value", 0)), money_format)
                trans_sheet.write(row, 5, trans.get("status", "").capitalize() if trans.get("status") else "")
            
            trans_sheet.set_column(0, 0, 12)
            trans_sheet.set_column(1, 1, 30)
            trans_sheet.set_column(2, 2, 20)
            trans_sheet.set_column(3, 3, 12)
            trans_sheet.set_column(4, 4, 15)
            trans_sheet.set_column(5, 5, 12)
        
        # Planilhas de Gráficos (dados)
        for chart_name, chart_data in data["charts_data"].items():
            if not chart_data:
                continue
            
            sheet_name = chart_name.replace("_", " ").title()[:31]  # Limite de caracteres do Excel
            chart_sheet = workbook.add_worksheet(sheet_name)
            
            if "categories" in chart_name:
                chart_sheet.write(0, 0, 'Categoria', header_format)
                chart_sheet.write(0, 1, 'Valor', header_format)
                for row, item in enumerate(chart_data, start=1):
                    chart_sheet.write(row, 0, item.get("category_name", ""))
                    chart_sheet.write(row, 1, float(item.get("total", 0)), money_format)
                chart_sheet.set_column(0, 0, 30)
                chart_sheet.set_column(1, 1, 15)
            
            elif "evolution" in chart_name:
                chart_sheet.write(0, 0, 'Período', header_format)
                if "balance" in chart_name:
                    chart_sheet.write(0, 1, 'Saldo', header_format)
                    for row, item in enumerate(chart_data, start=1):
                        chart_sheet.write(row, 0, item.get("period", ""))
                        chart_sheet.write(row, 1, float(item.get("balance", 0)), money_format)
                else:
                    chart_sheet.write(0, 1, 'Receitas', header_format)
                    chart_sheet.write(0, 2, 'Despesas', header_format)
                    for row, item in enumerate(chart_data, start=1):
                        chart_sheet.write(row, 0, item.get("period", ""))
                        chart_sheet.write(row, 1, float(item.get("income", 0)), money_format)
                        chart_sheet.write(row, 2, float(item.get("expense", 0)), money_format)
                chart_sheet.set_column(0, 0, 15)
                chart_sheet.set_column(1, 2, 15)
            
            elif "pie" in chart_name:
                chart_sheet.write(0, 0, 'Categoria', header_format)
                chart_sheet.write(0, 1, 'Valor', header_format)
                chart_sheet.write(0, 2, 'Percentual', header_format)
                total = sum(float(item.get("total", 0)) for item in chart_data)
                for row, item in enumerate(chart_data, start=1):
                    chart_sheet.write(row, 0, item.get("category_name", ""))
                    chart_sheet.write(row, 1, float(item.get("total", 0)), money_format)
                    if total > 0:
                        percent = (float(item.get("total", 0)) / total) * 100
                        chart_sheet.write(row, 2, percent, workbook.add_format({'num_format': '0.00%'}))
                chart_sheet.set_column(0, 0, 30)
                chart_sheet.set_column(1, 2, 15)
        
        workbook.close()
        buffer.seek(0)
        return buffer
    
    def generate_csv(
        self,
        user_id: uuid.UUID,
        wallet_id: Optional[uuid.UUID] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        transaction_type: Optional[TransactionType] = None,
        chart_selections: Optional[Set[str]] = None
    ) -> Dict[str, io.BytesIO]:
        """
        Gera arquivos CSV para diferentes tipos de dados.
        
        Args:
            user_id: ID do usuário
            wallet_id: ID da carteira (opcional)
            start_date: Data inicial (opcional)
            end_date: Data final (opcional)
            transaction_type: Tipo de transação (opcional)
            chart_selections: Gráficos a incluir (opcional)
        
        Returns:
            Dicionário com nome do arquivo como chave e BytesIO como valor
        """
        data = self.prepare_export_data(
            user_id,
            wallet_id=wallet_id,
            start_date=start_date,
            end_date=end_date,
            transaction_type=transaction_type,
            chart_selections=chart_selections
        )
        
        csv_files = {}
        
        # CSV de Transações
        if data["transactions"]:
            trans_df = pd.DataFrame(data["transactions"])
            trans_buffer = io.BytesIO()
            trans_df.to_csv(trans_buffer, index=False, encoding='utf-8-sig')
            trans_buffer.seek(0)
            csv_files["transactions.csv"] = trans_buffer
        
        # CSV de Resumo
        summary_data = {
            'Item': ['Receitas', 'Despesas', 'Saldo'],
            'Valor': [
                float(data['summary']['total_income']),
                float(data['summary']['total_expense']),
                float(data['summary']['balance'])
            ]
        }
        summary_df = pd.DataFrame(summary_data)
        summary_buffer = io.BytesIO()
        summary_df.to_csv(summary_buffer, index=False, encoding='utf-8-sig')
        summary_buffer.seek(0)
        csv_files["summary.csv"] = summary_buffer
        
        # CSVs para cada gráfico
        for chart_name, chart_data in data["charts_data"].items():
            if not chart_data:
                continue
            
            chart_df = pd.DataFrame(chart_data)
            chart_buffer = io.BytesIO()
            chart_df.to_csv(chart_buffer, index=False, encoding='utf-8-sig')
            chart_buffer.seek(0)
            csv_files[f"{chart_name}.csv"] = chart_buffer
        
        return csv_files

