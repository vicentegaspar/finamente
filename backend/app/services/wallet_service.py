"""
Serviço de carteiras financeiras.

Responsável pela lógica de negócio relacionada a carteiras,
incluindo CRUD completo e cálculo automático de saldo baseado em transações.
"""
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid
from decimal import Decimal

from app.models.wallet import Wallet
from app.schemas.wallet import WalletCreate, WalletUpdate


class WalletService:
    """
    Serviço para gerenciamento de carteiras financeiras.
    
    Responsabilidades:
    - Criar, atualizar e deletar carteiras
    - Calcular saldos baseados em transações
    - Gerenciar carteira ativa
    """
    
    def __init__(self, db: Session):
        """
        Inicializa o serviço com uma sessão do banco de dados.
        
        Args:
            db: Sessão do SQLAlchemy
        """
        self.db = db
    
    def create_wallet(
        self,
        wallet_data: WalletCreate,
        user_id: uuid.UUID
    ) -> Wallet:
        """
        Cria uma nova carteira para o usuário.
        
        Args:
            wallet_data: Dados da carteira a ser criada
            user_id: ID do usuário proprietário
        
        Returns:
            Objeto Wallet criado
        """
        wallet = Wallet(
            user_id=user_id,
            **wallet_data.model_dump()
        )
        
        self.db.add(wallet)
        self.db.commit()
        self.db.refresh(wallet)
        
        return wallet
    
    def get_wallet_by_id(
        self,
        wallet_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> Optional[Wallet]:
        """
        Busca uma carteira por ID, verificando se pertence ao usuário.
        
        Args:
            wallet_id: ID da carteira
            user_id: ID do usuário
        
        Returns:
            Objeto Wallet se encontrado e pertencer ao usuário, None caso contrário
        """
        return self.db.query(Wallet).filter(
            Wallet.id == wallet_id,
            Wallet.user_id == user_id
        ).first()
    
    def get_user_wallets(self, user_id: uuid.UUID) -> List[Wallet]:
        """
        Lista todas as carteiras de um usuário.
        
        Args:
            user_id: ID do usuário
        
        Returns:
            Lista de carteiras do usuário
        """
        return self.db.query(Wallet).filter(
            Wallet.user_id == user_id
        ).all()
    
    def update_wallet(
        self,
        wallet_id: uuid.UUID,
        wallet_data: WalletUpdate,
        user_id: uuid.UUID
    ) -> Optional[Wallet]:
        """
        Atualiza uma carteira.
        
        Args:
            wallet_id: ID da carteira
            wallet_data: Dados a serem atualizados
            user_id: ID do usuário (para validação)
        
        Returns:
            Objeto Wallet atualizado ou None se não encontrado
        
        Raises:
            ValueError: Se a carteira não pertencer ao usuário
        """
        wallet = self.get_wallet_by_id(wallet_id, user_id)
        if not wallet:
            return None
        
        update_data = wallet_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(wallet, field, value)
        
        self.db.commit()
        self.db.refresh(wallet)
        
        return wallet
    
    def delete_wallet(
        self,
        wallet_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> bool:
        """
        Deleta uma carteira.
        
        Args:
            wallet_id: ID da carteira
            user_id: ID do usuário (para validação)
        
        Returns:
            True se deletado com sucesso, False caso contrário
        """
        wallet = self.get_wallet_by_id(wallet_id, user_id)
        if not wallet:
            return False
        
        self.db.delete(wallet)
        self.db.commit()
        
        return True
    
    def set_active_wallet(
        self,
        wallet_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> Optional[Wallet]:
        """
        Define uma carteira como ativa, desativando as outras.
        
        Args:
            wallet_id: ID da carteira a ser ativada
            user_id: ID do usuário (para validação)
        
        Returns:
            Objeto Wallet ativado ou None se não encontrado
        """
        wallet = self.get_wallet_by_id(wallet_id, user_id)
        if not wallet:
            return None
        
        # Desativar todas as carteiras do usuário
        self.db.query(Wallet).filter(
            Wallet.user_id == user_id
        ).update({"is_active": False})
        
        # Ativar a carteira selecionada
        wallet.is_active = True
        self.db.commit()
        self.db.refresh(wallet)
        
        return wallet
    
    def calculate_balance(self, wallet_id: uuid.UUID) -> Decimal:
        """
        Calcula o saldo atual da carteira baseado em transações pagas.
        
        Saldo = Saldo inicial + Receitas pagas - Despesas pagas
        
        Args:
            wallet_id: ID da carteira
        
        Returns:
            Saldo calculado da carteira
        """
        wallet = self.db.query(Wallet).filter(Wallet.id == wallet_id).first()
        if not wallet:
            return Decimal("0.00")
        
        # Importação dinâmica para evitar circular dependency
        from app.models.transaction import Transaction as TransactionModel
        
        transactions = self.db.query(TransactionModel).filter(
            TransactionModel.wallet_id == wallet_id,
            TransactionModel.status == "paid"
        ).all()
        
        balance = wallet.initial_balance
        
        for transaction in transactions:
            if transaction.type == "income":
                balance += transaction.value
            elif transaction.type == "expense":
                balance -= transaction.value
        
        return balance
    
    def get_active_wallet(self, user_id: uuid.UUID) -> Optional[Wallet]:
        """
        Retorna a carteira ativa do usuário.
        
        Args:
            user_id: ID do usuário
        
        Returns:
            Carteira ativa ou None se não houver
        """
        return self.db.query(Wallet).filter(
            Wallet.user_id == user_id,
            Wallet.is_active == True
        ).first()

