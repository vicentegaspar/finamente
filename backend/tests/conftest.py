"""
Configuração do pytest e fixtures compartilhadas.
"""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient
from decimal import Decimal
import uuid

from app.database import Base, get_db
from app.main import app
from app.models.user import User
from app.models.credit_card import CreditCard, CreditCardBrand
from app.models.debt import Debt, DebtType, DebtStatus
from app.utils.security import get_password_hash
import bcrypt

# Import all models to ensure all tables are created
from app.models import *  # noqa: F401, F403


# Criar banco de dados em memória para testes
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db():
    """Cria uma nova sessão de banco de dados para cada teste."""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db):
    """Cria um cliente de teste FastAPI."""
    def override_get_db():
        try:
            yield db
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def test_user(db):
    """Cria um usuário de teste."""
    # Use bcrypt directly to avoid passlib compatibility issues in tests
    password = "testpassword123"
    hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    user = User(
        id=uuid.uuid4(),
        email="test@example.com",
        username="testuser",
        hashed_password=hashed
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def test_credit_card(db, test_user):
    """Cria um cartão de crédito de teste."""
    credit_card = CreditCard(
        id=uuid.uuid4(),
        user_id=test_user.id,
        name="Test Card",
        brand=CreditCardBrand.VISA,
        last_four_digits="1234",
        expiration_month=12,
        expiration_year=2025,
        credit_limit=Decimal("5000.00"),
        current_balance=Decimal("1000.00"),
        due_day=15,
        is_active=True
    )
    db.add(credit_card)
    db.commit()
    db.refresh(credit_card)
    return credit_card


@pytest.fixture
def test_debt(db, test_user):
    """Cria uma dívida de teste."""
    debt = Debt(
        id=uuid.uuid4(),
        user_id=test_user.id,
        name="Test Debt",
        creditor_name="Test Creditor",
        debt_type=DebtType.LOAN,
        total_amount=Decimal("10000.00"),
        current_balance=Decimal("8000.00"),
        interest_rate=Decimal("5.50"),
        status=DebtStatus.ACTIVE,
        is_active=True
    )
    db.add(debt)
    db.commit()
    db.refresh(debt)
    return debt


@pytest.fixture
def auth_headers(client, test_user):
    """Retorna headers de autenticação para o usuário de teste."""
    # Primeiro, fazer login para obter o token
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": test_user.email,
            "password": "testpassword123"
        },
        headers={"Content-Type": "application/json"}
    )
    assert response.status_code == 200, f"Login failed: {response.json()}"
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

