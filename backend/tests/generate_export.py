"""
Script para gerar PDF de exportação com dados mockados e filtros aleatórios.
"""
import sys
import os
from pathlib import Path
from datetime import date, datetime, timedelta
from decimal import Decimal
import uuid
import random

# Set environment variables before importing app modules
os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")
os.environ.setdefault("SECRET_KEY", "test-secret-key-for-export-script-only")

# Add parent directory to path to import app modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient
import bcrypt

from app.database import Base, get_db
from app.main import app
from app.models.user import User
from app.models.wallet import Wallet
from app.models.transaction import Transaction, TransactionType, TransactionStatus, TransactionClassification
from app.models.category import Category, CategoryType
from app.models.credit_card import CreditCard, CreditCardBrand
from app.models.debt import Debt, DebtType, DebtStatus
from app.models.investment import Investment, InvestmentType, InvestmentStatus
from app.models.budget import Budget, BudgetPeriod, BudgetStatus

# Import all models to ensure all tables are created
from app.models import *  # noqa: F401, F403

# Database setup
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create tables
Base.metadata.create_all(bind=engine)
db = TestingSessionLocal()

try:
    # Create test user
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
    print(f"✓ Created test user: {user.username} ({user.email})")

    # Create wallet
    wallet = Wallet(
        id=uuid.uuid4(),
        user_id=user.id,
        name="Main Wallet",
        description="Primary wallet for testing",
        initial_balance=Decimal("10000.00"),
        currency="BRL",
        is_active=True
    )
    db.add(wallet)
    db.commit()
    db.refresh(wallet)
    print(f"✓ Created wallet: {wallet.name} (Balance: {wallet.initial_balance})")

    # Create categories
    expense_category = Category(
        id=uuid.uuid4(),
        name="Expenses",
        type=CategoryType.EXPENSE
    )
    income_category = Category(
        id=uuid.uuid4(),
        name="Income",
        type=CategoryType.INCOME
    )
    db.add(expense_category)
    db.add(income_category)
    db.commit()
    print(f"✓ Created categories")

    # Create transactions
    transaction_types = [TransactionType.INCOME, TransactionType.EXPENSE]
    descriptions = [
        "Grocery Shopping", "Restaurant", "Salary", "Freelance Work",
        "Electric Bill", "Water Bill", "Internet", "Rent",
        "Gas Station", "Pharmacy", "Clothing Store", "Coffee Shop",
        "Project Payment", "Consulting Fee", "Investment Return"
    ]
    
    transactions = []
    end_date = date.today()
    start_date = end_date - timedelta(days=60)
    
    for i in range(30):
        transaction_date = start_date + timedelta(days=random.randint(0, 60))
        trans_type = random.choice(transaction_types)
        amount = Decimal(str(random.randint(100, 5000)))
        
        transaction = Transaction(
            id=uuid.uuid4(),
            wallet_id=wallet.id,
            type=trans_type,
            category_id=income_category.id if trans_type == TransactionType.INCOME else expense_category.id,
            value=amount,
            due_date=transaction_date,
            paid_date=transaction_date if random.random() > 0.3 else None,
            description=random.choice(descriptions),
            classification=TransactionClassification.VARIABLE,
            status=TransactionStatus.PAID if random.random() > 0.2 else TransactionStatus.PENDING,
        )
        db.add(transaction)
        transactions.append(transaction)
    
    db.commit()
    print(f"✓ Created {len(transactions)} transactions")

    # Create credit card
    credit_card = CreditCard(
        id=uuid.uuid4(),
        user_id=user.id,
        name="Test Credit Card",
        brand=CreditCardBrand.VISA,
        last_four_digits="1234",
        expiration_month=12,
        expiration_year=2025,
        credit_limit=Decimal("5000.00"),
        current_balance=Decimal("1500.00"),
        due_day=15,
        is_active=True
    )
    db.add(credit_card)
    db.commit()
    print(f"✓ Created credit card: {credit_card.name}")

    # Create debt
    debt = Debt(
        id=uuid.uuid4(),
        user_id=user.id,
        name="Test Debt",
        creditor_name="Test Bank",
        debt_type=DebtType.LOAN,
        total_amount=Decimal("10000.00"),
        current_balance=Decimal("7500.00"),
        interest_rate=Decimal("5.50"),
        status=DebtStatus.ACTIVE,
        is_active=True
    )
    db.add(debt)
    db.commit()
    print(f"✓ Created debt: {debt.name}")

    # Create investment
    investment = Investment(
        id=uuid.uuid4(),
        user_id=user.id,
        wallet_id=wallet.id,
        name="Test Investment",
        investment_type=InvestmentType.STOCKS,
        purchase_date=date.today() - timedelta(days=30),
        purchase_price=Decimal("100.00"),
        quantity=Decimal("50.00"),
        current_price=Decimal("110.00"),
        status=InvestmentStatus.ACTIVE
    )
    db.add(investment)
    db.commit()
    print(f"✓ Created investment: {investment.name}")

    # Create budget
    budget_start = date.today().replace(day=1)  # First day of current month
    budget_end = (budget_start + timedelta(days=32)).replace(day=1) - timedelta(days=1)  # Last day of month
    
    budget = Budget(
        id=uuid.uuid4(),
        user_id=user.id,
        wallet_id=wallet.id,
        category_id=expense_category.id,
        name="Monthly Budget",
        amount=Decimal("3000.00"),
        period=BudgetPeriod.MONTHLY,
        start_date=budget_start,
        end_date=budget_end,
        status=BudgetStatus.ACTIVE
    )
    db.add(budget)
    db.commit()
    print(f"✓ Created budget: {budget.name}")

    # Setup test client
    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)

    # Login to get token
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": user.email,
            "password": "testpassword123"
        },
        headers={"Content-Type": "application/json"}
    )
    
    if response.status_code != 200:
        print(f"✗ Login failed: {response.json()}")
        sys.exit(1)
    
    token = response.json()["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}
    print("✓ Authenticated successfully")

    # Generate random filters
    filter_options = [
        {"transaction_type": "expense"},
        {"transaction_type": "income"},
        {"start_date": (end_date - timedelta(days=30)).isoformat(), "end_date": end_date.isoformat()},
        {"start_date": (end_date - timedelta(days=7)).isoformat(), "end_date": end_date.isoformat()},
        {"transaction_type": "expense", "start_date": (end_date - timedelta(days=30)).isoformat(), "end_date": end_date.isoformat()},
        {"transaction_type": "income", "start_date": (end_date - timedelta(days=15)).isoformat(), "end_date": end_date.isoformat()},
        {"chart_selections": "spending,income"},
        {"section_selections": "transactions,summary"},
    ]
    
    selected_filters = random.choice(filter_options)
    print(f"\n✓ Selected filters: {selected_filters}")

    # Add wallet_id filter randomly
    if random.random() > 0.5:
        selected_filters["wallet_id"] = str(wallet.id)

    # Call export API
    print("\nGenerating PDF export...")
    response = client.post(
        "/api/v1/exports/pdf",
        params=selected_filters,
        headers=auth_headers
    )

    if response.status_code != 200:
        print(f"✗ Export failed: {response.status_code} - {response.text}")
        sys.exit(1)

    # Verify PDF content
    if not response.content.startswith(b'%PDF'):
        print("✗ Response is not a valid PDF")
        sys.exit(1)

    # Create export directory inside tests
    export_dir = Path(__file__).parent / "exported_pdfs"
    export_dir.mkdir(exist_ok=True)

    # Generate filename
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filter_str = "_".join([f"{k}_{v}" for k, v in selected_filters.items() if k != "wallet_id"])
    filename = f"mock_export_{timestamp}_{filter_str[:50]}.pdf"
    pdf_path = export_dir / filename

    # Save PDF
    with open(pdf_path, 'wb') as f:
        f.write(response.content)

    print(f"\n✓ PDF exported successfully!")
    print(f"  Location: {pdf_path}")
    print(f"  Size: {pdf_path.stat().st_size} bytes")
    print(f"  Filters applied: {selected_filters}")

finally:
    db.close()
    app.dependency_overrides.clear()

