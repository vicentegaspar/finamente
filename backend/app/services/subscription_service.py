"""
Serviço de assinaturas (Subscriptions).

Responsável pela lógica de negócio relacionada a assinaturas,
incluindo CRUD completo e cálculos relacionados.
"""
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from typing import List, Optional
import uuid
from decimal import Decimal
from datetime import date, timedelta

from app.models.subscription import Subscription, SubscriptionStatus, SubscriptionType, BillingFrequency
from app.schemas.subscription import SubscriptionCreate, SubscriptionUpdate


class SubscriptionService:
    """
    Serviço para gerenciamento de assinaturas.
    
    Responsabilidades:
    - Criar, atualizar e deletar assinaturas
    - Calcular próximas datas de cobrança
    - Buscar assinaturas próximas
    - Calcular custo total mensal/anual
    """
    
    def __init__(self, db: Session):
        """
        Inicializa o serviço com uma sessão do banco de dados.
        
        Args:
            db: Sessão do SQLAlchemy
        """
        self.db = db
    
    def create_subscription(
        self,
        subscription_data: SubscriptionCreate,
        user_id: uuid.UUID
    ) -> Subscription:
        """
        Cria uma nova assinatura para o usuário.
        
        Args:
            subscription_data: Dados da assinatura a ser criada
            user_id: ID do usuário proprietário
        
        Returns:
            Objeto Subscription criado
        """
        subscription = Subscription(
            user_id=user_id,
            **subscription_data.model_dump()
        )
        
        # Calcular próxima data de cobrança se não fornecida
        if not subscription.next_billing_date:
            subscription.next_billing_date = subscription.calculate_next_billing_date(
                subscription.start_date
            )
        
        # Verificar se está expirada
        if subscription.end_date and subscription.end_date < date.today():
            subscription.status = SubscriptionStatus.EXPIRED
        
        self.db.add(subscription)
        self.db.commit()
        self.db.refresh(subscription)
        
        return subscription
    
    def get_subscription_by_id(
        self,
        subscription_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> Optional[Subscription]:
        """
        Busca uma assinatura por ID, verificando se pertence ao usuário.
        
        Args:
            subscription_id: ID da assinatura
            user_id: ID do usuário
        
        Returns:
            Objeto Subscription se encontrado e pertencer ao usuário, None caso contrário
        """
        return self.db.query(Subscription).filter(
            Subscription.id == subscription_id,
            Subscription.user_id == user_id
        ).first()
    
    def get_user_subscriptions(
        self,
        user_id: uuid.UUID,
        status: Optional[SubscriptionStatus] = None,
        subscription_type: Optional[SubscriptionType] = None,
        billing_frequency: Optional[BillingFrequency] = None,
        wallet_id: Optional[uuid.UUID] = None,
        is_active: Optional[bool] = None
    ) -> List[Subscription]:
        """
        Lista todas as assinaturas de um usuário.
        
        Args:
            user_id: ID do usuário
            status: Filtrar por status (opcional)
            subscription_type: Filtrar por tipo (opcional)
            billing_frequency: Filtrar por frequência de cobrança (opcional)
            wallet_id: Filtrar por carteira (opcional)
            is_active: Filtrar por ativo/inativo (opcional)
        
        Returns:
            Lista de assinaturas do usuário
        """
        query = self.db.query(Subscription).filter(Subscription.user_id == user_id)
        
        if status is not None:
            query = query.filter(Subscription.status == status)
        
        if subscription_type is not None:
            query = query.filter(Subscription.subscription_type == subscription_type)
        
        if billing_frequency is not None:
            query = query.filter(Subscription.billing_frequency == billing_frequency)
        
        if wallet_id is not None:
            query = query.filter(Subscription.wallet_id == wallet_id)
        
        if is_active is not None:
            query = query.filter(Subscription.is_active == is_active)
        
        return query.order_by(Subscription.next_billing_date.asc().nulls_last()).all()
    
    def update_subscription(
        self,
        subscription_id: uuid.UUID,
        subscription_data: SubscriptionUpdate,
        user_id: uuid.UUID
    ) -> Optional[Subscription]:
        """
        Atualiza uma assinatura.
        
        Args:
            subscription_id: ID da assinatura
            subscription_data: Dados a serem atualizados
            user_id: ID do usuário (para validação)
        
        Returns:
            Objeto Subscription atualizado ou None se não encontrado
        """
        subscription = self.get_subscription_by_id(subscription_id, user_id)
        if not subscription:
            return None
        
        update_data = subscription_data.model_dump(exclude_unset=True)
        
        # Se billing_frequency mudou, recalcular next_billing_date
        billing_frequency_changed = (
            'billing_frequency' in update_data and 
            update_data['billing_frequency'] != subscription.billing_frequency
        )
        
        # Se start_date mudou e não há next_billing_date, recalcular
        start_date_changed = (
            'start_date' in update_data and 
            update_data['start_date'] != subscription.start_date
        )
        
        for field, value in update_data.items():
            setattr(subscription, field, value)
        
        # Recalcular próxima data de cobrança se necessário
        if billing_frequency_changed or start_date_changed:
            if not subscription.next_billing_date:
                subscription.next_billing_date = subscription.calculate_next_billing_date()
        
        # Atualizar status automaticamente baseado em datas
        if subscription.end_date and subscription.end_date < date.today():
            subscription.status = SubscriptionStatus.EXPIRED
        elif subscription.status == SubscriptionStatus.EXPIRED and (
            not subscription.end_date or subscription.end_date >= date.today()
        ):
            subscription.status = SubscriptionStatus.ACTIVE
        
        self.db.commit()
        self.db.refresh(subscription)
        
        return subscription
    
    def delete_subscription(
        self,
        subscription_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> bool:
        """
        Deleta uma assinatura.
        
        Args:
            subscription_id: ID da assinatura
            user_id: ID do usuário (para validação)
        
        Returns:
            True se deletado com sucesso, False caso contrário
        """
        subscription = self.get_subscription_by_id(subscription_id, user_id)
        if not subscription:
            return False
        
        self.db.delete(subscription)
        self.db.commit()
        
        return True
    
    def calculate_next_billing_date(
        self,
        subscription_id: uuid.UUID
    ) -> Optional[date]:
        """
        Calcula a próxima data de cobrança de uma assinatura.
        
        Args:
            subscription_id: ID da assinatura
        
        Returns:
            Próxima data de cobrança ou None
        """
        subscription = self.db.query(Subscription).filter(
            Subscription.id == subscription_id
        ).first()
        
        if not subscription:
            return None
        
        return subscription.calculate_next_billing_date()
    
    def get_upcoming_billings(
        self,
        user_id: uuid.UUID,
        days: int = 30
    ) -> List[Subscription]:
        """
        Busca assinaturas com cobrança nos próximos N dias.
        
        Args:
            user_id: ID do usuário
            days: Número de dias à frente para buscar (padrão: 30)
        
        Returns:
            Lista de assinaturas com cobranças próximas
        """
        today = date.today()
        end_date = today + timedelta(days=days)
        
        return self.db.query(Subscription).filter(
            Subscription.user_id == user_id,
            Subscription.status == SubscriptionStatus.ACTIVE,
            Subscription.is_active == True,
            Subscription.next_billing_date >= today,
            Subscription.next_billing_date <= end_date
        ).order_by(Subscription.next_billing_date.asc()).all()
    
    def get_active_total_cost(
        self,
        user_id: uuid.UUID,
        period: str = "monthly"
    ) -> Decimal:
        """
        Calcula o custo total mensal ou anual de todas as assinaturas ativas.
        
        Args:
            user_id: ID do usuário
            period: "monthly" ou "annual" (padrão: "monthly")
        
        Returns:
            Custo total mensal ou anual
        """
        subscriptions = self.get_user_subscriptions(
            user_id=user_id,
            status=SubscriptionStatus.ACTIVE,
            is_active=True
        )
        
        total = Decimal("0.00")
        
        if period == "monthly":
            for subscription in subscriptions:
                total += Decimal(str(subscription.monthly_cost))
        else:  # annual
            for subscription in subscriptions:
                total += Decimal(str(subscription.annual_cost))
        
        return total

