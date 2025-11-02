"""
Entry point da aplicação FastAPI.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.api.v1 import auth, wallets, categories, transactions, reports, credit_cards, debts, wishlist, calendar, savings, investments, exports, recurring_transactions, bills, income_sources, budgets, loans, subcategories, subscriptions, reminders, users

app = FastAPI(
    title="Finamente API",
    description="API de controle financeiro pessoal e corporativo",
    version="1.0.0",
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rotas
app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(users.router, prefix="/api/v1/users", tags=["users"])
app.include_router(wallets.router, prefix="/api/v1/wallets", tags=["wallets"])
app.include_router(categories.router, prefix="/api/v1/categories", tags=["categories"])
app.include_router(transactions.router, prefix="/api/v1/transactions", tags=["transactions"])
app.include_router(reports.router, prefix="/api/v1/reports", tags=["reports"])
app.include_router(exports.router, prefix="/api/v1/exports", tags=["exports"])
app.include_router(credit_cards.router, prefix="/api/v1/credit-cards", tags=["credit-cards"])
app.include_router(debts.router, prefix="/api/v1/debts", tags=["debts"])
app.include_router(wishlist.router, prefix="/api/v1/wishlist", tags=["wishlist"])
app.include_router(calendar.router, prefix="/api/v1/calendar", tags=["calendar"])
app.include_router(savings.router, prefix="/api/v1/savings", tags=["savings"])
app.include_router(investments.router, prefix="/api/v1/investments", tags=["investments"])
app.include_router(recurring_transactions.router, prefix="/api/v1/recurring-transactions", tags=["recurring-transactions"])
app.include_router(bills.router, prefix="/api/v1/bills", tags=["bills"])
app.include_router(income_sources.router, prefix="/api/v1/income-sources", tags=["income-sources"])
app.include_router(budgets.router, prefix="/api/v1/budgets", tags=["budgets"])
app.include_router(loans.router, prefix="/api/v1/loans", tags=["loans"])
app.include_router(subcategories.router, prefix="/api/v1/subcategories", tags=["subcategories"])
app.include_router(subscriptions.router, prefix="/api/v1/subscriptions", tags=["subscriptions"])
app.include_router(reminders.router, prefix="/api/v1/reminders", tags=["reminders"])


@app.get("/")
async def root():
    """Endpoint raiz da API."""
    return {"message": "Finamente API", "version": "1.0.0"}


@app.get("/health")
async def health():
    """Endpoint de health check."""
    return {"status": "healthy"}

