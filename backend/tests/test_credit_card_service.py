"""
Testes para o serviço de cartões de crédito.
"""
import pytest
from decimal import Decimal
import uuid

from app.models.credit_card import CreditCard, CreditCardBrand
from app.schemas.credit_card import CreditCardCreate, CreditCardUpdate
from app.services.credit_card_service import CreditCardService


def test_create_credit_card(db, test_user):
    """Testa criação de cartão de crédito."""
    service = CreditCardService(db)
    
    credit_card_data = CreditCardCreate(
        name="My Credit Card",
        brand=CreditCardBrand.VISA,
        last_four_digits="1234",
        expiration_month=12,
        expiration_year=2025,
        credit_limit=Decimal("5000.00"),
        current_balance=Decimal("0.00"),
        due_day=15,
        is_active=True
    )
    
    credit_card = service.create_credit_card(credit_card_data, test_user.id)
    
    assert credit_card.id is not None
    assert credit_card.user_id == test_user.id
    assert credit_card.name == "My Credit Card"
    assert credit_card.brand == CreditCardBrand.VISA
    assert credit_card.last_four_digits == "1234"
    assert credit_card.credit_limit == Decimal("5000.00")
    assert credit_card.current_balance == Decimal("0.00")


def test_get_credit_card_by_id(db, test_user, test_credit_card):
    """Testa busca de cartão por ID."""
    service = CreditCardService(db)
    
    found_card = service.get_credit_card_by_id(test_credit_card.id, test_user.id)
    
    assert found_card is not None
    assert found_card.id == test_credit_card.id
    assert found_card.name == test_credit_card.name


def test_get_credit_card_by_id_wrong_user(db, test_user, test_credit_card):
    """Testa que cartão de outro usuário não é retornado."""
    service = CreditCardService(db)
    
    # Criar outro usuário
    other_user = test_user.__class__(
        id=uuid.uuid4(),
        email="other@example.com",
        username="otheruser",
        hashed_password="hashed"
    )
    db.add(other_user)
    db.commit()
    
    found_card = service.get_credit_card_by_id(test_credit_card.id, other_user.id)
    
    assert found_card is None


def test_get_user_credit_cards(db, test_user, test_credit_card):
    """Testa listagem de cartões do usuário."""
    service = CreditCardService(db)
    
    # Criar outro cartão para o mesmo usuário
    another_card = CreditCard(
        id=uuid.uuid4(),
        user_id=test_user.id,
        name="Another Card",
        brand=CreditCardBrand.MASTERCARD,
        last_four_digits="5678",
        expiration_month=6,
        expiration_year=2026,
        credit_limit=Decimal("3000.00"),
        current_balance=Decimal("500.00"),
        due_day=20,
        is_active=True
    )
    db.add(another_card)
    db.commit()
    
    cards = service.get_user_credit_cards(test_user.id)
    
    assert len(cards) == 2
    card_ids = [card.id for card in cards]
    assert test_credit_card.id in card_ids
    assert another_card.id in card_ids


def test_update_credit_card(db, test_user, test_credit_card):
    """Testa atualização de cartão de crédito."""
    service = CreditCardService(db)
    
    update_data = CreditCardUpdate(
        name="Updated Card Name",
        current_balance=Decimal("2000.00")
    )
    
    updated_card = service.update_credit_card(
        test_credit_card.id, update_data, test_user.id
    )
    
    assert updated_card is not None
    assert updated_card.name == "Updated Card Name"
    assert updated_card.current_balance == Decimal("2000.00")
    assert updated_card.brand == test_credit_card.brand  # Não foi alterado


def test_update_credit_card_wrong_user(db, test_user, test_credit_card):
    """Testa que cartão de outro usuário não pode ser atualizado."""
    service = CreditCardService(db)
    
    # Criar outro usuário
    other_user = test_user.__class__(
        id=uuid.uuid4(),
        email="other@example.com",
        username="otheruser",
        hashed_password="hashed"
    )
    db.add(other_user)
    db.commit()
    
    update_data = CreditCardUpdate(name="Hacked Card")
    
    updated_card = service.update_credit_card(
        test_credit_card.id, update_data, other_user.id
    )
    
    assert updated_card is None


def test_delete_credit_card(db, test_user, test_credit_card):
    """Testa deleção de cartão de crédito."""
    service = CreditCardService(db)
    
    result = service.delete_credit_card(test_credit_card.id, test_user.id)
    
    assert result is True
    
    # Verificar que foi deletado
    found_card = service.get_credit_card_by_id(test_credit_card.id, test_user.id)
    assert found_card is None


def test_delete_credit_card_wrong_user(db, test_user, test_credit_card):
    """Testa que cartão de outro usuário não pode ser deletado."""
    service = CreditCardService(db)
    
    # Criar outro usuário
    other_user = test_user.__class__(
        id=uuid.uuid4(),
        email="other@example.com",
        username="otheruser",
        hashed_password="hashed"
    )
    db.add(other_user)
    db.commit()
    
    result = service.delete_credit_card(test_credit_card.id, other_user.id)
    
    assert result is False
    
    # Verificar que o cartão ainda existe
    found_card = service.get_credit_card_by_id(test_credit_card.id, test_user.id)
    assert found_card is not None


def test_calculate_available_credit(db, test_credit_card):
    """Testa cálculo de crédito disponível."""
    service = CreditCardService(db)
    
    available = service.calculate_available_credit(test_credit_card.id)
    
    # Limite: 5000.00, Saldo: 1000.00, Disponível: 4000.00
    assert available == Decimal("4000.00")


def test_calculate_available_credit_over_limit(db, test_user):
    """Testa que crédito disponível não pode ser negativo."""
    service = CreditCardService(db)
    
    # Criar cartão com saldo maior que o limite (não deveria acontecer, mas testar)
    card = CreditCard(
        id=uuid.uuid4(),
        user_id=test_user.id,
        name="Test Card",
        brand=CreditCardBrand.VISA,
        last_four_digits="1234",
        expiration_month=12,
        expiration_year=2025,
        credit_limit=Decimal("5000.00"),
        current_balance=Decimal("6000.00"),  # Maior que o limite
        due_day=15,
        is_active=True
    )
    db.add(card)
    db.commit()
    
    available = service.calculate_available_credit(card.id)
    
    # Não pode ser negativo
    assert available >= Decimal("0.00")

