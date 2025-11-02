"""
Modelos do banco de dados.
"""
from app.models.user import User, UserSettings
from app.models.wallet import Wallet
from app.models.category import Category, CategoryType
from app.models.transaction import (
    Transaction,
    TransactionType,
    TransactionClassification,
    TransactionStatus,
    RecurrenceFrequency,
)
from app.models.credit_card import CreditCard, CreditCardBrand
from app.models.debt import (
    Debt,
    DebtType,
    DebtStatus,
    PaymentFrequency,
)
from app.models.wishlist import (
    WishlistItem,
    WishlistPriority,
    WishlistStatus,
    WishlistCategory,
)
from app.models.calendar import (
    CalendarEvent,
    CalendarEventType,
    CalendarEventStatus,
)
from app.models.savings import (
    SavingsGoal,
    SavingsStatus,
    SavingsPriority,
)
from app.models.investment import (
    Investment,
    InvestmentType,
    InvestmentStatus,
)
from app.models.recurring_transaction import (
    RecurringTransaction,
    RecurringStatus,
)
from app.models.bill import (
    Bill,
    BillType,
    BillStatus,
)
from app.models.income_source import (
    IncomeSource,
    IncomeSourceType,
    IncomeStatus,
    IncomePaymentFrequency,
)
from app.models.budget import (
    Budget,
    BudgetPeriod,
    BudgetStatus,
)
from app.models.loan import (
    Loan,
    LoanDirection,
    LoanType,
    LoanStatus,
)
from app.models.subscription import (
    Subscription,
    SubscriptionType,
    SubscriptionStatus,
    BillingFrequency,
)
from app.models.reminder import (
    Reminder,
    ReminderType,
    ReminderStatus,
    ReminderPriority,
    RecurrenceFrequency as ReminderRecurrenceFrequency,
)

__all__ = [
    "User",
    "UserSettings",
    "Wallet",
    "Category",
    "CategoryType",
    "Transaction",
    "TransactionType",
    "TransactionClassification",
    "TransactionStatus",
    "RecurrenceFrequency",
    "CreditCard",
    "CreditCardBrand",
    "Debt",
    "DebtType",
    "DebtStatus",
    "PaymentFrequency",
    "WishlistItem",
    "WishlistPriority",
    "WishlistStatus",
    "WishlistCategory",
    "CalendarEvent",
    "CalendarEventType",
    "CalendarEventStatus",
    "SavingsGoal",
    "SavingsStatus",
    "SavingsPriority",
    "Investment",
    "InvestmentType",
    "InvestmentStatus",
    "RecurringTransaction",
    "RecurringStatus",
    "Bill",
    "BillType",
    "BillStatus",
    "IncomeSource",
    "IncomeSourceType",
    "IncomeStatus",
    "IncomePaymentFrequency",
    "Budget",
    "BudgetPeriod",
    "BudgetStatus",
    "Loan",
    "LoanDirection",
    "LoanType",
    "LoanStatus",
    "Subscription",
    "SubscriptionType",
    "SubscriptionStatus",
    "BillingFrequency",
    "Reminder",
    "ReminderType",
    "ReminderStatus",
    "ReminderPriority",
    "ReminderRecurrenceFrequency",
]

