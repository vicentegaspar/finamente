"""
Schemas de validação e serialização.
"""
from app.schemas.user import (
    UserCreate,
    UserLogin,
    UserResponse,
    Token,
    TokenData,
)
from app.schemas.wallet import (
    WalletCreate,
    WalletUpdate,
    WalletResponse,
)
from app.schemas.category import (
    CategoryCreate,
    CategoryUpdate,
    CategoryResponse,
    CategoryTypeEnum,
)
from app.schemas.transaction import (
    TransactionCreate,
    TransactionUpdate,
    TransactionResponse,
    TransactionFilter,
    TransactionTypeEnum,
    TransactionStatusEnum,
)
from app.schemas.credit_card import (
    CreditCardCreate,
    CreditCardUpdate,
    CreditCardResponse,
)
from app.schemas.debt import (
    DebtCreate,
    DebtUpdate,
    DebtResponse,
)
from app.schemas.wishlist import (
    WishlistItemCreate,
    WishlistItemUpdate,
    WishlistItemResponse,
)
from app.schemas.calendar import (
    CalendarEventCreate,
    CalendarEventUpdate,
    CalendarEventResponse,
    CalendarEventFilter,
    CalendarAggregatedResponse,
)
from app.schemas.savings import (
    SavingsGoalCreate,
    SavingsGoalUpdate,
    SavingsGoalResponse,
)
from app.schemas.investment import (
    InvestmentCreate,
    InvestmentUpdate,
    InvestmentResponse,
    InvestmentPerformanceResponse,
)
from app.schemas.loan import (
    LoanCreate,
    LoanUpdate,
    LoanResponse,
)
from app.schemas.subscription import (
    SubscriptionCreate,
    SubscriptionUpdate,
    SubscriptionResponse,
)
from app.schemas.reminder import (
    ReminderCreate,
    ReminderUpdate,
    ReminderResponse,
)

__all__ = [
    "UserCreate",
    "UserLogin",
    "UserResponse",
    "Token",
    "TokenData",
    "WalletCreate",
    "WalletUpdate",
    "WalletResponse",
    "CategoryCreate",
    "CategoryUpdate",
    "CategoryResponse",
    "CategoryTypeEnum",
    "TransactionCreate",
    "TransactionUpdate",
    "TransactionResponse",
    "TransactionFilter",
    "TransactionTypeEnum",
    "TransactionStatusEnum",
    "CreditCardCreate",
    "CreditCardUpdate",
    "CreditCardResponse",
    "DebtCreate",
    "DebtUpdate",
    "DebtResponse",
    "WishlistItemCreate",
    "WishlistItemUpdate",
    "WishlistItemResponse",
    "CalendarEventCreate",
    "CalendarEventUpdate",
    "CalendarEventResponse",
    "CalendarEventFilter",
    "CalendarAggregatedResponse",
    "SavingsGoalCreate",
    "SavingsGoalUpdate",
    "SavingsGoalResponse",
    "InvestmentCreate",
    "InvestmentUpdate",
    "InvestmentResponse",
    "InvestmentPerformanceResponse",
    "LoanCreate",
    "LoanUpdate",
    "LoanResponse",
    "SubscriptionCreate",
    "SubscriptionUpdate",
    "SubscriptionResponse",
    "ReminderCreate",
    "ReminderUpdate",
    "ReminderResponse",
]

