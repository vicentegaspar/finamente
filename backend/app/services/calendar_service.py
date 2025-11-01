"""
Serviço de calendário financeiro.

Responsável pela lógica de negócio relacionada a eventos do calendário,
incluindo CRUD completo e sincronização de eventos de outros módulos.
"""
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from typing import List, Optional, Dict
from datetime import date, datetime, timedelta
from dateutil.relativedelta import relativedelta
import uuid
from decimal import Decimal

from app.models.calendar import CalendarEvent, CalendarEventType, CalendarEventStatus
from app.models.transaction import Transaction, TransactionStatus, RecurrenceFrequency
from app.models.debt import Debt, DebtStatus, PaymentFrequency
from app.models.credit_card import CreditCard
from app.models.wishlist import WishlistItem
from app.schemas.calendar import CalendarEventCreate, CalendarEventUpdate, CalendarEventFilter


class CalendarService:
    """
    Serviço para gerenciamento de eventos do calendário financeiro.
    
    Responsabilidades:
    - Criar, atualizar e deletar eventos do calendário
    - Sincronizar eventos de transações, dívidas, cartões de crédito e wishlist
    - Agregar eventos por data
    - Gerenciar eventos do calendário do usuário
    """
    
    def __init__(self, db: Session):
        """
        Inicializa o serviço com uma sessão do banco de dados.
        
        Args:
            db: Sessão do SQLAlchemy
        """
        self.db = db
    
    def create_custom_event(
        self,
        event_data: CalendarEventCreate,
        user_id: uuid.UUID
    ) -> CalendarEvent:
        """
        Cria um novo evento customizado no calendário.
        
        Args:
            event_data: Dados do evento a ser criado
            user_id: ID do usuário proprietário
        
        Returns:
            Objeto CalendarEvent criado
        """
        event = CalendarEvent(
            user_id=user_id,
            **event_data.model_dump()
        )
        
        self.db.add(event)
        self.db.commit()
        self.db.refresh(event)
        
        return event
    
    def get_event_by_id(
        self,
        event_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> Optional[CalendarEvent]:
        """
        Busca um evento do calendário por ID, verificando se pertence ao usuário.
        
        Args:
            event_id: ID do evento
            user_id: ID do usuário
        
        Returns:
            Objeto CalendarEvent se encontrado e pertencer ao usuário, None caso contrário
        """
        return self.db.query(CalendarEvent).filter(
            CalendarEvent.id == event_id,
            CalendarEvent.user_id == user_id
        ).first()
    
    def get_events_by_date_range(
        self,
        user_id: uuid.UUID,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        event_type: Optional[CalendarEventType] = None,
        status: Optional[CalendarEventStatus] = None,
        is_reminder: Optional[bool] = None
    ) -> List[CalendarEvent]:
        """
        Lista eventos do calendário em um intervalo de datas.
        
        Args:
            user_id: ID do usuário
            start_date: Data inicial (opcional)
            end_date: Data final (opcional)
            event_type: Filtrar por tipo de evento (opcional)
            status: Filtrar por status (opcional)
            is_reminder: Filtrar por se é lembrete (opcional)
        
        Returns:
            Lista de eventos do calendário
        """
        query = self.db.query(CalendarEvent).filter(
            CalendarEvent.user_id == user_id
        )
        
        if start_date:
            query = query.filter(CalendarEvent.event_date >= start_date)
        
        if end_date:
            query = query.filter(CalendarEvent.event_date <= end_date)
        
        if event_type:
            query = query.filter(CalendarEvent.event_type == event_type)
        
        if status:
            query = query.filter(CalendarEvent.status == status)
        
        if is_reminder is not None:
            query = query.filter(CalendarEvent.is_reminder == is_reminder)
        
        return query.order_by(CalendarEvent.event_date.asc()).all()
    
    def get_aggregated_events(
        self,
        user_id: uuid.UUID,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        event_type: Optional[CalendarEventType] = None,
        status: Optional[CalendarEventStatus] = None
    ) -> Dict[date, List[CalendarEvent]]:
        """
        Retorna eventos agregados por data.
        
        Args:
            user_id: ID do usuário
            start_date: Data inicial (opcional)
            end_date: Data final (opcional)
            event_type: Filtrar por tipo de evento (opcional)
            status: Filtrar por status (opcional)
        
        Returns:
            Dicionário com eventos agrupados por data
        """
        events = self.get_events_by_date_range(
            user_id=user_id,
            start_date=start_date,
            end_date=end_date,
            event_type=event_type,
            status=status
        )
        
        aggregated: Dict[date, List[CalendarEvent]] = {}
        for event in events:
            if event.event_date not in aggregated:
                aggregated[event.event_date] = []
            aggregated[event.event_date].append(event)
        
        return aggregated
    
    def get_upcoming_events(
        self,
        user_id: uuid.UUID,
        days: int = 7,
        event_type: Optional[CalendarEventType] = None
    ) -> List[CalendarEvent]:
        """
        Retorna eventos dos próximos N dias.
        
        Args:
            user_id: ID do usuário
            days: Número de dias para frente (padrão: 7)
            event_type: Filtrar por tipo de evento (opcional)
        
        Returns:
            Lista de eventos próximos
        """
        start_date = date.today()
        end_date = start_date + timedelta(days=days)
        
        return self.get_events_by_date_range(
            user_id=user_id,
            start_date=start_date,
            end_date=end_date,
            event_type=event_type,
            status=CalendarEventStatus.UPCOMING
        )
    
    def update_event(
        self,
        event_id: uuid.UUID,
        event_data: CalendarEventUpdate,
        user_id: uuid.UUID
    ) -> Optional[CalendarEvent]:
        """
        Atualiza um evento do calendário.
        
        Args:
            event_id: ID do evento
            event_data: Dados a serem atualizados
            user_id: ID do usuário (para validação)
        
        Returns:
            Objeto CalendarEvent atualizado ou None se não encontrado
        """
        event = self.get_event_by_id(event_id, user_id)
        if not event:
            return None
        
        update_data = event_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(event, field, value)
        
        self.db.commit()
        self.db.refresh(event)
        
        return event
    
    def delete_event(
        self,
        event_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> bool:
        """
        Deleta um evento do calendário.
        
        Args:
            event_id: ID do evento
            user_id: ID do usuário (para validação)
        
        Returns:
            True se deletado com sucesso, False caso contrário
        """
        event = self.get_event_by_id(event_id, user_id)
        if not event:
            return False
        
        self.db.delete(event)
        self.db.commit()
        
        return True
    
    def sync_events_from_sources(
        self,
        user_id: uuid.UUID,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> int:
        """
        Sincroniza eventos de transações, dívidas, cartões de crédito e wishlist.
        
        Cria eventos do calendário automaticamente baseado em:
        - Transações com data de vencimento e recorrência
        - Dívidas com data de vencimento e frequência de pagamento
        - Cartões de crédito com dia de vencimento
        - Itens da wishlist com data alvo
        
        Args:
            user_id: ID do usuário
            start_date: Data inicial para sincronização (opcional, padrão: hoje)
            end_date: Data final para sincronização (opcional, padrão: 1 ano à frente)
        
        Returns:
            Número de eventos criados/atualizados
        """
        if not start_date:
            start_date = date.today()
        if not end_date:
            end_date = start_date + relativedelta(years=1)
        
        events_created = 0
        
        # Sincronizar transações
        events_created += self._sync_transaction_events(user_id, start_date, end_date)
        
        # Sincronizar dívidas
        events_created += self._sync_debt_events(user_id, start_date, end_date)
        
        # Sincronizar cartões de crédito
        events_created += self._sync_credit_card_events(user_id, start_date, end_date)
        
        # Sincronizar wishlist
        events_created += self._sync_wishlist_events(user_id, start_date, end_date)
        
        return events_created
    
    def _sync_transaction_events(
        self,
        user_id: uuid.UUID,
        start_date: date,
        end_date: date
    ) -> int:
        """Sincroniza eventos de transações."""
        # Buscar carteiras do usuário
        from app.models.wallet import Wallet
        wallets = self.db.query(Wallet).filter(Wallet.user_id == user_id).all()
        wallet_ids = [w.id for w in wallets]
        
        if not wallet_ids:
            return 0
        
        # Buscar transações pendentes com vencimento no período
        transactions = self.db.query(Transaction).filter(
            Transaction.wallet_id.in_(wallet_ids),
            Transaction.due_date >= start_date,
            Transaction.due_date <= end_date,
            Transaction.status == TransactionStatus.PENDING
        ).all()
        
        events_created = 0
        for transaction in transactions:
            # Verificar se evento já existe
            existing = self.db.query(CalendarEvent).filter(
                CalendarEvent.user_id == user_id,
                CalendarEvent.event_type == CalendarEventType.TRANSACTION,
                CalendarEvent.related_entity_id == transaction.id,
                CalendarEvent.event_date == transaction.due_date
            ).first()
            
            if not existing:
                event = CalendarEvent(
                    user_id=user_id,
                    title=f"{'Receita' if transaction.type.value == 'income' else 'Despesa'}: {transaction.description}",
                    description=transaction.notes or transaction.description,
                    event_date=transaction.due_date,
                    event_type=CalendarEventType.TRANSACTION,
                    related_entity_type="transaction",
                    related_entity_id=transaction.id,
                    color="#EF4444" if transaction.type.value == "expense" else "#10B981",
                    status=CalendarEventStatus.UPCOMING
                )
                self.db.add(event)
                events_created += 1
            
            # Se for recorrente, criar eventos futuros
            if transaction.is_recurring and transaction.recurrence_frequency:
                self._create_recurring_events(
                    user_id=user_id,
                    base_date=transaction.due_date,
                    frequency=transaction.recurrence_frequency,
                    end_date=end_date,
                    title=f"{'Receita' if transaction.type.value == 'income' else 'Despesa'}: {transaction.description}",
                    description=transaction.notes or transaction.description,
                    event_type=CalendarEventType.TRANSACTION,
                    related_entity_id=transaction.id,
                    color="#EF4444" if transaction.type.value == "expense" else "#10B981"
                )
        
        self.db.commit()
        return events_created
    
    def _sync_debt_events(
        self,
        user_id: uuid.UUID,
        start_date: date,
        end_date: date
    ) -> int:
        """Sincroniza eventos de dívidas."""
        debts = self.db.query(Debt).filter(
            Debt.user_id == user_id,
            Debt.status == DebtStatus.ACTIVE,
            Debt.is_active == True,
            Debt.due_date.isnot(None)
        ).all()
        
        events_created = 0
        for debt in debts:
            if not debt.due_date or debt.due_date < start_date or debt.due_date > end_date:
                continue
            
            # Verificar se evento já existe
            existing = self.db.query(CalendarEvent).filter(
                CalendarEvent.user_id == user_id,
                CalendarEvent.event_type == CalendarEventType.DEBT,
                CalendarEvent.related_entity_id == debt.id,
                CalendarEvent.event_date == debt.due_date
            ).first()
            
            if not existing:
                event = CalendarEvent(
                    user_id=user_id,
                    title=f"Pagamento de Dívida: {debt.name}",
                    description=f"Valor mínimo: R$ {debt.minimum_payment or debt.current_balance}",
                    event_date=debt.due_date,
                    event_type=CalendarEventType.DEBT,
                    related_entity_type="debt",
                    related_entity_id=debt.id,
                    color="#F59E0B",
                    status=CalendarEventStatus.UPCOMING
                )
                self.db.add(event)
                events_created += 1
            
            # Se tiver frequência de pagamento, criar eventos futuros
            if debt.payment_frequency and debt.due_date:
                self._create_payment_schedule_events(
                    user_id=user_id,
                    base_date=debt.due_date,
                    frequency=debt.payment_frequency,
                    end_date=end_date,
                    debt_id=debt.id,
                    debt_name=debt.name,
                    minimum_payment=debt.minimum_payment or debt.current_balance
                )
        
        self.db.commit()
        return events_created
    
    def _sync_credit_card_events(
        self,
        user_id: uuid.UUID,
        start_date: date,
        end_date: date
    ) -> int:
        """Sincroniza eventos de cartões de crédito."""
        credit_cards = self.db.query(CreditCard).filter(
            CreditCard.user_id == user_id,
            CreditCard.is_active == True
        ).all()
        
        events_created = 0
        for card in credit_cards:
            # Criar eventos de vencimento mensalmente
            current_date = start_date.replace(day=min(card.due_day, 28))
            
            while current_date <= end_date:
                # Verificar se evento já existe
                existing = self.db.query(CalendarEvent).filter(
                    CalendarEvent.user_id == user_id,
                    CalendarEvent.event_type == CalendarEventType.CREDIT_CARD,
                    CalendarEvent.related_entity_id == card.id,
                    CalendarEvent.event_date == current_date
                ).first()
                
                if not existing:
                    event = CalendarEvent(
                        user_id=user_id,
                        title=f"Vencimento: {card.name}",
                        description=f"Valor: R$ {card.current_balance}",
                        event_date=current_date,
                        event_type=CalendarEventType.CREDIT_CARD,
                        related_entity_type="credit_card",
                        related_entity_id=card.id,
                        color="#8B5CF6",
                        status=CalendarEventStatus.UPCOMING
                    )
                    self.db.add(event)
                    events_created += 1
                
                # Próximo mês
                current_date = current_date + relativedelta(months=1)
                # Ajustar dia se necessário (para meses com menos dias)
                try:
                    current_date = current_date.replace(day=min(card.due_day, 28))
                except ValueError:
                    # Se falhar (ex: 31 de fevereiro), usar último dia do mês
                    current_date = current_date - timedelta(days=1)
                    current_date = current_date.replace(day=min(card.due_day, current_date.day))
        
        self.db.commit()
        return events_created
    
    def _sync_wishlist_events(
        self,
        user_id: uuid.UUID,
        start_date: date,
        end_date: date
    ) -> int:
        """Sincroniza eventos de wishlist."""
        wishlist_items = self.db.query(WishlistItem).filter(
            WishlistItem.user_id == user_id,
            WishlistItem.target_date.isnot(None),
            WishlistItem.target_date >= start_date,
            WishlistItem.target_date <= end_date
        ).all()
        
        events_created = 0
        for item in wishlist_items:
            if not item.target_date:
                continue
            
            # Verificar se evento já existe
            existing = self.db.query(CalendarEvent).filter(
                CalendarEvent.user_id == user_id,
                CalendarEvent.event_type == CalendarEventType.WISHLIST,
                CalendarEvent.related_entity_id == item.id,
                CalendarEvent.event_date == item.target_date
            ).first()
            
            if not existing:
                event = CalendarEvent(
                    user_id=user_id,
                    title=f"Meta Wishlist: {item.name}",
                    description=f"Preço alvo: R$ {item.target_price}",
                    event_date=item.target_date,
                    event_type=CalendarEventType.WISHLIST,
                    related_entity_type="wishlist",
                    related_entity_id=item.id,
                    color="#EC4899",
                    status=CalendarEventStatus.UPCOMING
                )
                self.db.add(event)
                events_created += 1
        
        self.db.commit()
        return events_created
    
    def _create_recurring_events(
        self,
        user_id: uuid.UUID,
        base_date: date,
        frequency: RecurrenceFrequency,
        end_date: date,
        title: str,
        description: str,
        event_type: CalendarEventType,
        related_entity_id: uuid.UUID,
        color: str
    ):
        """Cria eventos recorrentes baseados na frequência."""
        current_date = base_date
        
        if frequency == RecurrenceFrequency.DAILY:
            delta = relativedelta(days=1)
        elif frequency == RecurrenceFrequency.WEEKLY:
            delta = relativedelta(weeks=1)
        elif frequency == RecurrenceFrequency.MONTHLY:
            delta = relativedelta(months=1)
        elif frequency == RecurrenceFrequency.YEARLY:
            delta = relativedelta(years=1)
        else:
            return
        
        current_date = current_date + delta
        
        while current_date <= end_date:
            # Verificar se evento já existe
            existing = self.db.query(CalendarEvent).filter(
                CalendarEvent.user_id == user_id,
                CalendarEvent.event_type == event_type,
                CalendarEvent.related_entity_id == related_entity_id,
                CalendarEvent.event_date == current_date
            ).first()
            
            if not existing:
                event = CalendarEvent(
                    user_id=user_id,
                    title=title,
                    description=description,
                    event_date=current_date,
                    event_type=event_type,
                    related_entity_type="transaction",
                    related_entity_id=related_entity_id,
                    color=color,
                    status=CalendarEventStatus.UPCOMING
                )
                self.db.add(event)
            
            current_date = current_date + delta
    
    def _create_payment_schedule_events(
        self,
        user_id: uuid.UUID,
        base_date: date,
        frequency: PaymentFrequency,
        end_date: date,
        debt_id: uuid.UUID,
        debt_name: str,
        minimum_payment: Decimal
    ):
        """Cria eventos de pagamento recorrente para dívidas."""
        current_date = base_date
        
        if frequency == PaymentFrequency.WEEKLY:
            delta = relativedelta(weeks=1)
        elif frequency == PaymentFrequency.BIWEEKLY:
            delta = relativedelta(weeks=2)
        elif frequency == PaymentFrequency.MONTHLY:
            delta = relativedelta(months=1)
        elif frequency == PaymentFrequency.QUARTERLY:
            delta = relativedelta(months=3)
        elif frequency == PaymentFrequency.YEARLY:
            delta = relativedelta(years=1)
        else:
            return
        
        current_date = current_date + delta
        
        while current_date <= end_date:
            # Verificar se evento já existe
            existing = self.db.query(CalendarEvent).filter(
                CalendarEvent.user_id == user_id,
                CalendarEvent.event_type == CalendarEventType.DEBT,
                CalendarEvent.related_entity_id == debt_id,
                CalendarEvent.event_date == current_date
            ).first()
            
            if not existing:
                event = CalendarEvent(
                    user_id=user_id,
                    title=f"Pagamento de Dívida: {debt_name}",
                    description=f"Valor mínimo: R$ {minimum_payment}",
                    event_date=current_date,
                    event_type=CalendarEventType.DEBT,
                    related_entity_type="debt",
                    related_entity_id=debt_id,
                    color="#F59E0B",
                    status=CalendarEventStatus.UPCOMING
                )
                self.db.add(event)
            
            current_date = current_date + delta

