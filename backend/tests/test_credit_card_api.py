"""
Testes para as rotas de API de cartões de crédito.
"""
import pytest
from decimal import Decimal
import uuid

from app.models.credit_card import CreditCardBrand


def test_list_credit_cards(client, auth_headers, test_credit_card):
    """Testa listagem de cartões de crédito."""
    response = client.get("/api/v1/credit-cards", headers=auth_headers)
    
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["id"] == str(test_credit_card.id)
    assert data[0]["name"] == test_credit_card.name


def test_list_credit_cards_unauthorized(client):
    """Testa que listagem requer autenticação."""
    response = client.get("/api/v1/credit-cards")
    
    assert response.status_code == 401


def test_create_credit_card(client, auth_headers, test_user):
    """Testa criação de cartão de crédito via API."""
    credit_card_data = {
        "name": "New Credit Card",
        "brand": "visa",
        "last_four_digits": "5678",
        "expiration_month": 12,
        "expiration_year": 2025,
        "credit_limit": "5000.00",
        "current_balance": "0.00",
        "due_day": 15,
        "is_active": True
    }
    
    response = client.post(
        "/api/v1/credit-cards",
        json=credit_card_data,
        headers=auth_headers
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == credit_card_data["name"]
    assert data["brand"] == credit_card_data["brand"]
    assert data["last_four_digits"] == credit_card_data["last_four_digits"]


def test_create_credit_card_invalid_data(client, auth_headers):
    """Testa criação com dados inválidos."""
    credit_card_data = {
        "name": "",  # Nome vazio
        "brand": "visa",
        "last_four_digits": "123",
        "expiration_month": 13,  # Mês inválido
        "expiration_year": 2025,
        "credit_limit": "5000.00",
        "current_balance": "0.00",
        "due_day": 15,
        "is_active": True
    }
    
    response = client.post(
        "/api/v1/credit-cards",
        json=credit_card_data,
        headers=auth_headers
    )
    
    assert response.status_code == 422  # Validation error


def test_get_credit_card(client, auth_headers, test_credit_card):
    """Testa busca de cartão específico."""
    response = client.get(
        f"/api/v1/credit-cards/{test_credit_card.id}",
        headers=auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == str(test_credit_card.id)
    assert data["name"] == test_credit_card.name


def test_get_credit_card_not_found(client, auth_headers):
    """Testa busca de cartão inexistente."""
    fake_id = uuid.uuid4()
    response = client.get(
        f"/api/v1/credit-cards/{fake_id}",
        headers=auth_headers
    )
    
    assert response.status_code == 404


def test_update_credit_card(client, auth_headers, test_credit_card):
    """Testa atualização de cartão."""
    update_data = {
        "name": "Updated Card Name",
        "current_balance": "2000.00"
    }
    
    response = client.put(
        f"/api/v1/credit-cards/{test_credit_card.id}",
        json=update_data,
        headers=auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == update_data["name"]
    assert data["current_balance"] == update_data["current_balance"]


def test_update_credit_card_not_found(client, auth_headers):
    """Testa atualização de cartão inexistente."""
    fake_id = uuid.uuid4()
    update_data = {"name": "Updated Name"}
    
    response = client.put(
        f"/api/v1/credit-cards/{fake_id}",
        json=update_data,
        headers=auth_headers
    )
    
    assert response.status_code == 404


def test_delete_credit_card(client, auth_headers, test_credit_card):
    """Testa deleção de cartão."""
    response = client.delete(
        f"/api/v1/credit-cards/{test_credit_card.id}",
        headers=auth_headers
    )
    
    assert response.status_code == 204
    
    # Verificar que foi deletado
    get_response = client.get(
        f"/api/v1/credit-cards/{test_credit_card.id}",
        headers=auth_headers
    )
    assert get_response.status_code == 404


def test_delete_credit_card_not_found(client, auth_headers):
    """Testa deleção de cartão inexistente."""
    fake_id = uuid.uuid4()
    response = client.delete(
        f"/api/v1/credit-cards/{fake_id}",
        headers=auth_headers
    )
    
    assert response.status_code == 404


def test_get_available_credit(client, auth_headers, test_credit_card):
    """Testa endpoint de crédito disponível."""
    response = client.get(
        f"/api/v1/credit-cards/{test_credit_card.id}/available-credit",
        headers=auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "available_credit" in data
    assert "credit_limit" in data
    assert "current_balance" in data
    # Limite: 5000.00, Saldo: 1000.00, Disponível: 4000.00
    assert float(data["available_credit"]) == 4000.00


def test_get_available_credit_not_found(client, auth_headers):
    """Testa crédito disponível de cartão inexistente."""
    fake_id = uuid.uuid4()
    response = client.get(
        f"/api/v1/credit-cards/{fake_id}/available-credit",
        headers=auth_headers
    )
    
    assert response.status_code == 404

