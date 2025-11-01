"""
Testes para as rotas de API de dívidas.
"""
import pytest
from decimal import Decimal
import uuid

from app.models.debt import DebtType, DebtStatus, PaymentFrequency


def test_list_debts(client, auth_headers, test_debt):
    """Testa listagem de dívidas."""
    response = client.get("/api/v1/debts", headers=auth_headers)
    
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["id"] == str(test_debt.id)
    assert data[0]["name"] == test_debt.name


def test_list_debts_unauthorized(client):
    """Testa que listagem requer autenticação."""
    response = client.get("/api/v1/debts")
    
    assert response.status_code == 401


def test_list_debts_with_status_filter(client, auth_headers, test_debt, db, test_user):
    """Testa listagem de dívidas com filtro por status."""
    # Criar outra dívida com status diferente
    from app.models.debt import Debt
    paid_debt = Debt(
        id=uuid.uuid4(),
        user_id=test_user.id,
        name="Paid Debt",
        creditor_name="Creditor 2",
        debt_type=DebtType.PERSONAL,
        total_amount=Decimal("2000.00"),
        current_balance=Decimal("0.00"),
        status=DebtStatus.PAID
    )
    db.add(paid_debt)
    db.commit()
    
    # Filtrar apenas por status ACTIVE
    response = client.get(
        "/api/v1/debts",
        params={"status": "active"},
        headers=auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["status"] == "active"


def test_list_debts_with_active_filter(client, auth_headers, test_debt, db, test_user):
    """Testa listagem de dívidas com filtro por ativo/inativo."""
    # Criar outra dívida inativa
    from app.models.debt import Debt
    inactive_debt = Debt(
        id=uuid.uuid4(),
        user_id=test_user.id,
        name="Inactive Debt",
        creditor_name="Creditor 3",
        debt_type=DebtType.PERSONAL,
        total_amount=Decimal("3000.00"),
        current_balance=Decimal("3000.00"),
        is_active=False
    )
    db.add(inactive_debt)
    db.commit()
    
    # Filtrar apenas por ativas
    response = client.get(
        "/api/v1/debts",
        params={"is_active": True},
        headers=auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    assert all(item["is_active"] for item in data)


def test_create_debt(client, auth_headers, test_user):
    """Testa criação de dívida via API."""
    debt_data = {
        "name": "New Debt",
        "creditor_name": "Bank XYZ",
        "debt_type": "loan",
        "total_amount": "10000.00",
        "current_balance": "10000.00",
        "interest_rate": "5.50",
        "due_date": "2025-12-31",
        "minimum_payment": "500.00",
        "payment_frequency": "monthly",
        "status": "active",
        "is_active": True
    }
    
    response = client.post(
        "/api/v1/debts",
        json=debt_data,
        headers=auth_headers
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == debt_data["name"]
    assert data["creditor_name"] == debt_data["creditor_name"]
    assert data["debt_type"] == debt_data["debt_type"]
    assert data["total_amount"] == debt_data["total_amount"]
    assert data["current_balance"] == debt_data["current_balance"]


def test_create_debt_invalid_data(client, auth_headers):
    """Testa criação com dados inválidos."""
    debt_data = {
        "name": "",  # Nome vazio
        "creditor_name": "Bank",
        "debt_type": "invalid_type",  # Tipo inválido
        "total_amount": "-1000.00",  # Valor negativo
        "current_balance": "5000.00",  # Saldo maior que total
    }
    
    response = client.post(
        "/api/v1/debts",
        json=debt_data,
        headers=auth_headers
    )
    
    assert response.status_code == 422  # Validation error


def test_create_debt_balance_exceeds_total(client, auth_headers):
    """Testa que saldo não pode exceder valor total."""
    debt_data = {
        "name": "Test Debt",
        "creditor_name": "Bank",
        "debt_type": "loan",
        "total_amount": "1000.00",
        "current_balance": "1500.00",  # Maior que total
    }
    
    response = client.post(
        "/api/v1/debts",
        json=debt_data,
        headers=auth_headers
    )
    
    assert response.status_code == 422  # Validation error


def test_get_debt(client, auth_headers, test_debt):
    """Testa busca de dívida específica."""
    response = client.get(
        f"/api/v1/debts/{test_debt.id}",
        headers=auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == str(test_debt.id)
    assert data["name"] == test_debt.name


def test_get_debt_not_found(client, auth_headers):
    """Testa busca de dívida inexistente."""
    fake_id = uuid.uuid4()
    response = client.get(
        f"/api/v1/debts/{fake_id}",
        headers=auth_headers
    )
    
    assert response.status_code == 404


def test_update_debt(client, auth_headers, test_debt):
    """Testa atualização de dívida."""
    update_data = {
        "name": "Updated Debt Name",
        "current_balance": "8000.00"
    }
    
    response = client.put(
        f"/api/v1/debts/{test_debt.id}",
        json=update_data,
        headers=auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == update_data["name"]
    assert data["current_balance"] == update_data["current_balance"]


def test_update_debt_not_found(client, auth_headers):
    """Testa atualização de dívida inexistente."""
    fake_id = uuid.uuid4()
    update_data = {"name": "Updated Name"}
    
    response = client.put(
        f"/api/v1/debts/{fake_id}",
        json=update_data,
        headers=auth_headers
    )
    
    assert response.status_code == 404


def test_delete_debt(client, auth_headers, test_debt):
    """Testa deleção de dívida."""
    response = client.delete(
        f"/api/v1/debts/{test_debt.id}",
        headers=auth_headers
    )
    
    assert response.status_code == 204
    
    # Verificar que foi deletado
    get_response = client.get(
        f"/api/v1/debts/{test_debt.id}",
        headers=auth_headers
    )
    assert get_response.status_code == 404


def test_delete_debt_not_found(client, auth_headers):
    """Testa deleção de dívida inexistente."""
    fake_id = uuid.uuid4()
    response = client.delete(
        f"/api/v1/debts/{fake_id}",
        headers=auth_headers
    )
    
    assert response.status_code == 404


def test_get_remaining_amount(client, auth_headers, test_debt):
    """Testa endpoint de valor restante."""
    response = client.get(
        f"/api/v1/debts/{test_debt.id}/remaining-amount",
        headers=auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "remaining_amount" in data
    assert "current_balance" in data
    assert "total_amount" in data
    assert data["debt_id"] == str(test_debt.id)
    assert float(data["remaining_amount"]) == float(test_debt.current_balance)


def test_get_remaining_amount_not_found(client, auth_headers):
    """Testa valor restante de dívida inexistente."""
    fake_id = uuid.uuid4()
    response = client.get(
        f"/api/v1/debts/{fake_id}/remaining-amount",
        headers=auth_headers
    )
    
    assert response.status_code == 404


def test_get_total_paid(client, auth_headers, test_debt):
    """Testa endpoint de total pago."""
    response = client.get(
        f"/api/v1/debts/{test_debt.id}/total-paid",
        headers=auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "total_paid" in data
    assert "current_balance" in data
    assert "total_amount" in data
    assert data["debt_id"] == str(test_debt.id)
    # Total pago = total_amount - current_balance
    expected_paid = float(test_debt.total_amount) - float(test_debt.current_balance)
    assert float(data["total_paid"]) == pytest.approx(expected_paid, rel=1e-9)


def test_get_total_paid_not_found(client, auth_headers):
    """Testa total pago de dívida inexistente."""
    fake_id = uuid.uuid4()
    response = client.get(
        f"/api/v1/debts/{fake_id}/total-paid",
        headers=auth_headers
    )
    
    assert response.status_code == 404


def test_get_debt_progress(client, auth_headers, test_debt):
    """Testa endpoint de progresso de pagamento."""
    response = client.get(
        f"/api/v1/debts/{test_debt.id}/progress",
        headers=auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "progress_percentage" in data
    assert "total_paid" in data
    assert "remaining_amount" in data
    assert "total_amount" in data
    assert "current_balance" in data
    assert data["debt_id"] == str(test_debt.id)
    assert 0 <= data["progress_percentage"] <= 100


def test_get_debt_progress_not_found(client, auth_headers):
    """Testa progresso de pagamento de dívida inexistente."""
    fake_id = uuid.uuid4()
    response = client.get(
        f"/api/v1/debts/{fake_id}/progress",
        headers=auth_headers
    )
    
    assert response.status_code == 404


def test_get_debt_progress_fully_paid(client, auth_headers, db, test_user):
    """Testa progresso de dívida totalmente paga."""
    from app.models.debt import Debt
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
    
    response = client.get(
        f"/api/v1/debts/{paid_debt.id}/progress",
        headers=auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["progress_percentage"] == 100.0
    assert float(data["remaining_amount"]) == 0.0

