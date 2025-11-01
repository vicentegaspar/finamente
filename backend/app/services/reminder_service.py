"""
Serviço de lembretes (Reminders).

Responsável pela lógica de negócio relacionada a lembretes,
incluindo CRUD completo, cálculos de recorrência e filtros.
"""
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from typing import List, Optional
import uuid
from datetime import date, datetime, timedelta

from app.models.reminder import (
    Reminder,
    ReminderStatus,
    ReminderType,
    ReminderPriority,
    RecurrenceFrequency
)
from app.schemas.reminder import ReminderCreate, ReminderUpdate


class ReminderService:
    """
    Serviço para gerenciamento de lembretes.
    
    Responsabilidades:
    - Criar, atualizar e deletar lembretes
    - Calcular próximas datas de lembretes recorrentes
    - Buscar lembretes próximos e vencidos
    - Marcar lembretes como completos ou dispensados
    """
    
    def __init__(self, db: Session):
        """
        Inicializa o serviço com uma sessão do banco de dados.
        
        Args:
            db: Sessão do SQLAlchemy
        """
        self.db = db
    
    def create_reminder(
        self,
        reminder_data: ReminderCreate,
        user_id: uuid.UUID
    ) -> Reminder:
        """
        Cria um novo lembrete para o usuário.
        
        Args:
            reminder_data: Dados do lembrete a ser criado
            user_id: ID do usuário proprietário
        
        Returns:
            Objeto Reminder criado
        """
        reminder = Reminder(
            user_id=user_id,
            **reminder_data.model_dump()
        )
        
        # Calcular próxima data de lembrete se for recorrente
        if reminder.is_recurring and reminder.recurrence_frequency:
            reminder.next_reminder_date = reminder.calculate_next_reminder_date()
        
        # Verificar se está vencido
        if reminder.reminder_date < date.today():
            reminder.status = ReminderStatus.OVERDUE
        
        self.db.add(reminder)
        self.db.commit()
        self.db.refresh(reminder)
        
        return reminder
    
    def get_reminder_by_id(
        self,
        reminder_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> Optional[Reminder]:
        """
        Busca um lembrete por ID, verificando se pertence ao usuário.
        
        Args:
            reminder_id: ID do lembrete
            user_id: ID do usuário
        
        Returns:
            Objeto Reminder se encontrado e pertencer ao usuário, None caso contrário
        """
        return self.db.query(Reminder).filter(
            Reminder.id == reminder_id,
            Reminder.user_id == user_id
        ).first()
    
    def get_user_reminders(
        self,
        user_id: uuid.UUID,
        status: Optional[ReminderStatus] = None,
        reminder_type: Optional[ReminderType] = None,
        priority: Optional[ReminderPriority] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        is_active: Optional[bool] = None,
        is_recurring: Optional[bool] = None
    ) -> List[Reminder]:
        """
        Lista todos os lembretes de um usuário.
        
        Args:
            user_id: ID do usuário
            status: Filtrar por status (opcional)
            reminder_type: Filtrar por tipo (opcional)
            priority: Filtrar por prioridade (opcional)
            start_date: Data inicial para filtrar (opcional)
            end_date: Data final para filtrar (opcional)
            is_active: Filtrar por ativo/inativo (opcional)
            is_recurring: Filtrar por recorrente/não recorrente (opcional)
        
        Returns:
            Lista de lembretes do usuário
        """
        query = self.db.query(Reminder).filter(Reminder.user_id == user_id)
        
        if status is not None:
            query = query.filter(Reminder.status == status)
        
        if reminder_type is not None:
            query = query.filter(Reminder.reminder_type == reminder_type)
        
        if priority is not None:
            query = query.filter(Reminder.priority == priority)
        
        if start_date is not None:
            query = query.filter(Reminder.reminder_date >= start_date)
        
        if end_date is not None:
            query = query.filter(Reminder.reminder_date <= end_date)
        
        if is_active is not None:
            query = query.filter(Reminder.is_active == is_active)
        
        if is_recurring is not None:
            query = query.filter(Reminder.is_recurring == is_recurring)
        
        return query.order_by(
            Reminder.reminder_date.asc(),
            Reminder.priority.desc()
        ).all()
    
    def update_reminder(
        self,
        reminder_id: uuid.UUID,
        reminder_data: ReminderUpdate,
        user_id: uuid.UUID
    ) -> Optional[Reminder]:
        """
        Atualiza um lembrete.
        
        Args:
            reminder_id: ID do lembrete
            reminder_data: Dados a serem atualizados
            user_id: ID do usuário (para validação)
        
        Returns:
            Objeto Reminder atualizado ou None se não encontrado
        """
        reminder = self.get_reminder_by_id(reminder_id, user_id)
        if not reminder:
            return None
        
        update_data = reminder_data.model_dump(exclude_unset=True)
        
        # Se frequência de recorrência mudou, recalcular next_reminder_date
        recurrence_changed = (
            ('recurrence_frequency' in update_data or 'is_recurring' in update_data) and
            (
                update_data.get('recurrence_frequency') != reminder.recurrence_frequency or
                update_data.get('is_recurring') != reminder.is_recurring
            )
        )
        
        # Se reminder_date mudou, recalcular
        date_changed = (
            'reminder_date' in update_data and
            update_data['reminder_date'] != reminder.reminder_date
        )
        
        for field, value in update_data.items():
            setattr(reminder, field, value)
        
        # Recalcular próxima data de lembrete se necessário
        if recurrence_changed or date_changed:
            if reminder.is_recurring and reminder.recurrence_frequency:
                reminder.next_reminder_date = reminder.calculate_next_reminder_date()
            elif not reminder.is_recurring:
                reminder.next_reminder_date = None
        
        # Atualizar status automaticamente baseado em datas
        if reminder.reminder_date < date.today() and reminder.status == ReminderStatus.PENDING:
            reminder.status = ReminderStatus.OVERDUE
        
        self.db.commit()
        self.db.refresh(reminder)
        
        return reminder
    
    def delete_reminder(
        self,
        reminder_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> bool:
        """
        Deleta um lembrete.
        
        Args:
            reminder_id: ID do lembrete
            user_id: ID do usuário (para validação)
        
        Returns:
            True se deletado com sucesso, False caso contrário
        """
        reminder = self.get_reminder_by_id(reminder_id, user_id)
        if not reminder:
            return False
        
        self.db.delete(reminder)
        self.db.commit()
        
        return True
    
    def mark_as_completed(
        self,
        reminder_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> Optional[Reminder]:
        """
        Marca um lembrete como completo.
        
        Se for recorrente, cria o próximo lembrete automaticamente.
        
        Args:
            reminder_id: ID do lembrete
            user_id: ID do usuário (para validação)
        
        Returns:
            Objeto Reminder atualizado ou None se não encontrado
        """
        reminder = self.get_reminder_by_id(reminder_id, user_id)
        if not reminder:
            return None
        
        if reminder.status == ReminderStatus.COMPLETED:
            return reminder  # Já está completo
        
        reminder.status = ReminderStatus.COMPLETED
        reminder.completed_at = datetime.now()
        
        # Se for recorrente, criar próximo lembrete
        if reminder.is_recurring and reminder.recurrence_frequency and reminder.next_reminder_date:
            next_reminder = Reminder(
                user_id=reminder.user_id,
                title=reminder.title,
                description=reminder.description,
                reminder_type=reminder.reminder_type,
                reminder_date=reminder.next_reminder_date,
                reminder_time=reminder.reminder_time,
                is_recurring=reminder.is_recurring,
                recurrence_frequency=reminder.recurrence_frequency,
                recurrence_interval=reminder.recurrence_interval,
                priority=reminder.priority,
                is_active=reminder.is_active,
                bill_id=reminder.bill_id,
                subscription_id=reminder.subscription_id,
                debt_id=reminder.debt_id,
                savings_goal_id=reminder.savings_goal_id
            )
            next_reminder.next_reminder_date = next_reminder.calculate_next_reminder_date()
            self.db.add(next_reminder)
        
        # Limpar próxima data do lembrete atual
        reminder.next_reminder_date = None
        
        self.db.commit()
        self.db.refresh(reminder)
        
        return reminder
    
    def dismiss_reminder(
        self,
        reminder_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> Optional[Reminder]:
        """
        Dispensa um lembrete sem completá-lo.
        
        Args:
            reminder_id: ID do lembrete
            user_id: ID do usuário (para validação)
        
        Returns:
            Objeto Reminder atualizado ou None se não encontrado
        """
        reminder = self.get_reminder_by_id(reminder_id, user_id)
        if not reminder:
            return None
        
        if reminder.status == ReminderStatus.DISMISSED:
            return reminder  # Já está dispensado
        
        reminder.status = ReminderStatus.DISMISSED
        
        self.db.commit()
        self.db.refresh(reminder)
        
        return reminder
    
    def get_upcoming_reminders(
        self,
        user_id: uuid.UUID,
        days: int = 7
    ) -> List[Reminder]:
        """
        Busca lembretes nos próximos N dias.
        
        Args:
            user_id: ID do usuário
            days: Número de dias à frente para buscar (padrão: 7)
        
        Returns:
            Lista de lembretes próximos
        """
        today = date.today()
        end_date = today + timedelta(days=days)
        
        return self.db.query(Reminder).filter(
            Reminder.user_id == user_id,
            Reminder.status == ReminderStatus.PENDING,
            Reminder.is_active == True,
            Reminder.reminder_date >= today,
            Reminder.reminder_date <= end_date
        ).order_by(Reminder.reminder_date.asc()).all()
    
    def get_overdue_reminders(
        self,
        user_id: uuid.UUID
    ) -> List[Reminder]:
        """
        Busca todos os lembretes vencidos do usuário.
        
        Args:
            user_id: ID do usuário
        
        Returns:
            Lista de lembretes vencidos
        """
        today = date.today()
        
        return self.db.query(Reminder).filter(
            Reminder.user_id == user_id,
            or_(
                Reminder.status == ReminderStatus.PENDING,
                Reminder.status == ReminderStatus.OVERDUE
            ),
            Reminder.is_active == True,
            Reminder.reminder_date < today
        ).order_by(Reminder.reminder_date.asc()).all()
    
    def calculate_next_reminder_date(
        self,
        reminder_id: uuid.UUID
    ) -> Optional[date]:
        """
        Calcula a próxima data de lembrete de um lembrete recorrente.
        
        Args:
            reminder_id: ID do lembrete
        
        Returns:
            Próxima data de lembrete ou None
        """
        reminder = self.db.query(Reminder).filter(
            Reminder.id == reminder_id
        ).first()
        
        if not reminder:
            return None
        
        return reminder.calculate_next_reminder_date()

