"""
Testes para o serviço de dívidas.
"""
import pytest
from decimal import Decimal
import uuid

from app.models.debt import Debt, DebtType, DebtStatus, PaymentFrequency
from app.schemas.debt import DebtCreate, DebtUpdate
from app.services.debt_service import DebtService


def test_create_debt(db, test_user):
    """Testa criação de dívida."""
    service = DebtService(db)
    
    debt_data = DebtCreate(
        name="My Debt",
        creditor_name="Bank XYZ",
        debt_type=DebtType.LOAN,
        total_amount=Decimal("10000.00"),
        current_balance=Decimal("10000.00"),
        interest_rate=Decimal("5.50"),
        due_date=None,
        minimum_payment=Decimal("500.00"),
        payment_frequency=PaymentFrequency.MONTHLY,
        status=DebtStatus.ACTIVE,
        is_active=True
    )
    
    debt = service.create_debt(debt_data, test_user.id)
    
    assert debt.id is not None
    assert debt.user_id == test_user.id
    assert debt.name == "My Debt"
    assert debt.creditor_name == "Bank XYZ"
    assert debt.debt_type == DebtType.LOAN
    assert debt.total_amount == Decimal("10000.00")
    assert debt.current_balance == Decimal("10000.00")
    assert debt.interest_rate == Decimal("5.50")


def test_get_debt_by_id(db, test_user, test_debt):
    """Testa busca de dívida por ID."""
    service = DebtService(db)
    
    found_debt = service.get_debt_by_id(test_debt.id, test_user.id)
    
    assert found_debt is not None
    assert found_debt.id == test_debt.id
    assert found_debt.name == test_debt.name


def test_get_debt_by_id_wrong_user(db, test_user, test_debt):
    """Testa que dívida de outro usuário não é retornada."""
    service = DebtService(db)
    
    # Criar outro usuário
    other_user = test_user.__class__(
        id=uuid.uuid4(),
        email="other@example.com",
        username="otheruser",
        hashed_password="hashed"
    )
    db.add(other_user)
    db.commit()
    
    found_debt = service.get_debt_by_id(test_debt.id, other_user.id)
    
    assert found_debt is None


def test_get_user_debts(db, test_user, test_debt):
    """Testa listagem de dívidas do usuário."""
    service = DebtService(db)
    
    # Criar outra dívida para o mesmo usuário
    another_debt = Debt(
        id=uuid.uuid4(),
        user_id=test_user.id,
        name="Another Debt",
        creditor_name="Another Creditor",
        debt_type=DebtType.PERSONAL,
        total_amount=Decimal("5000.00"),
        current_balance=Decimal("5000.00"),
        status=DebtStatus.ACTIVE
    )
    db.add(another_debt)
    db.commit()
    
    debts = service.get_user_debts(test_user.id)
    
    assert len(debts) == 2
    debt_ids = [debt.id for debt in debts]
    assert test_debt.id in debt_ids
    assert another_debt.id in debt_ids


def test_get_user_debts_with_status_filter(db, test_user, test_debt):
    """Testa listagem de dívidas com filtro por status."""
    service = DebtService(db)
    
    # Criar outra dívida com status diferente
    paid_debt = Debt(
        id=uuid.uuid4(),
        user_id=test_user.id,
        name="Paid Debt",
        creditor_name="Creditor",
        debt_type=DebtType.PERSONAL,
        total_amount=Decimal("2000.00"),
        current_balance=Decimal("0.00"),
        status=DebtStatus.PAID
    )
    db.add(paid_debt)
    db.commit()
    
    # Filtrar apenas por status ACTIVE
    active_debts = service.get_user_debts(test_user.id, status=DebtStatus.ACTIVE)
    
    assert len(active_debts) == 1
    assert active_debts[0].id == test_debt.id
    assert active_debts[0].status == DebtStatus.ACTIVE


def test_get_user_debts_with_active_filter(db, test_user, test_debt):
    """Testa listagem de dívidas com filtro por ativo/inativo."""
    service = DebtService(db)
    
    # Criar outra dívida inativa
    inactive_debt = Debt(
        id=uuid.uuid4(),
        user_id=test_user.id,
        name="Inactive Debt",
        creditor_name="Creditor",
        debt_type=DebtType.PERSONAL,
        total_amount=Decimal("3000.00"),
        current_balance=Decimal("3000.00"),
        is_active=False
    )
    db.add(inactive_debt)
    db.commit()
    
    # Filtrar apenas por ativas
    active_debts = service.get_user_debts(test_user.id, is_active=True)
    
    assert len(active_debts) == 1
    assert active_debts[0].id == test_debt.id
    assert active_debts[0].is_active is True


def test_update_debt(db, test_user, test_debt):
    """Testa atualização de dívida."""
    service = DebtService(db)
    
    update_data = DebtUpdate(
        name="Updated Debt Name",
        current_balance=Decimal("7000.00")
    )
    
    updated_debt = service.update_debt(
        test_debt.id, update_data, test_user.id
    )
    
    assert updated_debt is not None
    assert updated_debt.name == "Updated Debt Name"
    assert updated_debt.current_balance == Decimal("7000.00")
    assert updated_debt.debt_type == test_debt.debt_type  # Não foi alterado


def test_update_debt_wrong_user(db, test_user, test_debt):
    """Testa que dívida de outro usuário não pode ser atualizada."""
    service = DebtService(db)
    
    # Criar outro usuário
    other_user = test_user.__class__(
        id=uuid.uuid4(),
        email="other@example.com",
        username="otheruser",
        hashed_password="hashed"
    )
    db.add(other_user)
    db.commit()
    
    update_data = DebtUpdate(name="Hacked Debt")
    
    updated_debt = service.update_debt(
        test_debt.id, update_data, other_user.id
    )
    
    assert updated_debt is None


def test_update_debt_status_to_paid_when_balance_zero(db, test_user):
    """Testa que status é atualizado para PAID quando saldo chega a zero."""
    service = DebtService(db)
    
    # Criar dívida
    debt_data = DebtCreate(
        name="Test Debt",
        creditor_name="Creditor",
        debt_type=DebtType.LOAN,
        total_amount=Decimal("10000.00"),
        current_balance=Decimal("1000.00"),
        status=DebtStatus.ACTIVE
    )
    debt = service.create_debt(debt_data, test_user.id)
    
    # Atualizar saldo para zero
    update_data = DebtUpdate(current_balance=Decimal("0.00"))
    updated_debt = service.update_debt(debt.id, update_data, test_user.id)
    
    assert updated_debt is not None
    assert updated_debt.status == DebtStatus.PAID


def test_delete_debt(db, test_user, test_debt):
    """Testa deleção de dívida."""
    service = DebtService(db)
    
    result = service.delete_debt(test_debt.id, test_user.id)
    
    assert result is True
    
    # Verificar que foi deletado
    found_debt = service.get_debt_by_id(test_debt.id, test_user.id)
    assert found_debt is None


def test_delete_debt_wrong_user(db, test_user, test_debt):
    """Testa que dívida de outro usuário não pode ser deletada."""
    service = DebtService(db)
    
    # Criar outro usuário
    other_user = test_user.__class__(
        id=uuid.uuid4(),
        email="other@example.com",
        username="otheruser",
        hashed_password="hashed"
    )
    db.add(other_user)
    db.commit()
    
    result = service.delete_debt(test_debt.id, other_user.id)
    
    assert result is False
    
    # Verificar que a dívida ainda existe
    found_debt = service.get_debt_by_id(test_debt.id, test_user.id)
    assert found_debt is not None


def test_calculate_remaining_amount(db, test_debt):
    """Testa cálculo de valor restante."""
    service = DebtService(db)
    
    remaining = service.calculate_remaining_amount(test_debt.id)
    
    # Valor restante = saldo atual
    assert remaining == test_debt.current_balance


def test_calculate_remaining_amount_not_found(db):
    """Testa cálculo de valor restante para dívida inexistente."""
    service = DebtService(db)
    
    fake_id = uuid.uuid4()
    remaining = service.calculate_remaining_amount(fake_id)
    
    assert remaining == Decimal("0.00")


def test_calculate_total_paid(db, test_debt):
    """Testa cálculo de total pago."""
    service = DebtService(db)
    
    total_paid = service.calculate_total_paid(test_debt.id)
    
    # Total pago = total_amount - current_balance
    expected_paid = test_debt.total_amount - test_debt.current_balance
    assert total_paid == expected_paid


def test_calculate_total_paid_not_found(db):
    """Testa cálculo de total pago para dívida inexistente."""
    service = DebtService(db)
    
    fake_id = uuid.uuid4()
    total_paid = service.calculate_total_paid(fake_id)
    
    assert total_paid == Decimal("0.00")


def test_calculate_total_paid_fully_paid(db, test_user):
    """Testa cálculo de total pago para dívida totalmente paga."""
    service = DebtService(db)
    
    # Criar dívida totalmente paga
    paid_debt = Debt(
        id=uuid.uuid4(),
        user_id=test_user.id,
        name="Paid Debt",
        creditor_name="Creditor",
        debt_type=DebtType.LOAN,
        total_amount=Decimal("10000.00"),
        current_balance=Decimal("0.00"),
        status=DebtStatus.PAID
    )
    db.add(paid_debt)
    db.commit()
    
    total_paid = service.calculate_total_paid(paid_debt.id)
    
    assert total_paid == Decimal("10000.00")


def test_calculate_progress_percentage(db, test_debt):
    """Testa cálculo de percentual de progresso."""
    service = DebtService(db)
    
    progress = service.calculate_progress_percentage(test_debt.id)
    
    # Progresso = (total_paid / total_amount) * 100
    # total_paid = 10000.00 - 8000.00 = 2000.00
    # progress = (2000.00 / 10000.00) * 100 = 20.0
    expected_progress = ((test_debt.total_amount - test_debt.current_balance) / test_debt.total_amount) * 100
    assert progress == pytest.approx(expected_progress, rel=1e-9)
    assert 0 <= progress <= 100


def test_calculate_progress_percentage_not_found(db):
    """Testa cálculo de progresso para dívida inexistente."""
    service = DebtService(db)
    
    fake_id = uuid.uuid4()
    progress = service.calculate_progress_percentage(fake_id)
    
    assert progress == 0.0


def test_calculate_progress_percentage_fully_paid(db, test_user):
    """Testa cálculo de progresso para dívida totalmente paga."""
    service = DebtService(db)
    
    # Criar dívida totalmente paga
    paid_debt = Debt(
        id=uuid.uuid4(),
        user_id=test_user.id,
        name="Paid Debt",
        creditor_name="Creditor",
        debt_type=DebtType.LOAN,
        total_amount=Decimal("10000.00"),
        current_balance=Decimal("0.00"),
        status=DebtStatus.PAID
    )
    db.add(paid_debt)
    db.commit()
    
    progress = service.calculate_progress_percentage(paid_debt.id)
    
    assert progress == 100.0


def test_calculate_progress_percentage_zero_total(db, test_user):
    """Testa cálculo de progresso para dívida com valor total zero."""
    service = DebtService(db)
    
    # Criar dívida com valor total zero (edge case)
    zero_debt = Debt(
        id=uuid.uuid4(),
        user_id=test_user.id,
        name="Zero Debt",
        creditor_name="Creditor",
        debt_type=DebtType.LOAN,
        total_amount=Decimal("0.00"),
        current_balance=Decimal("0.00"),
        status=DebtStatus.PAID
    )
    db.add(zero_debt)
    db.commit()
    
    progress = service.calculate_progress_percentage(zero_debt.id)
    
    assert progress == 0.0

