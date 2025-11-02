/**
 * Constantes da aplicação.
 */

export const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

export const API_VERSION = '/api/v1';

export const ROUTES = {
  HOME: '/',
  LOGIN: '/login',
  REGISTER: '/register',
  DASHBOARD: '/dashboard',
  WALLETS: '/wallets',
  TRANSACTIONS: '/transactions',
  RECURRING_TRANSACTIONS: '/recurring-transactions',
  CATEGORIES: '/categories',
  SUBCATEGORIES: '/subcategories',
  DEBTS: '/debts',
  CREDIT_CARDS: '/credit-cards',
  WISHLIST: '/wishlist',
  EXPORTS: '/exports',
  CALENDAR: '/calendar',
  SAVINGS: '/savings',
  INVESTMENTS: '/investments',
  BILLS: '/bills',
  INCOME_SOURCES: '/income-sources',
  BUDGETS: '/budgets',
  LOANS: '/loans',
  SUBSCRIPTIONS: '/subscriptions',
  REMINDERS: '/reminders',
  REPORTS: '/reports',
  SETTINGS: '/settings',
} as const;

export const CURRENCY_OPTIONS = [
  { value: 'BRL', label: 'Real Brasileiro (R$)' },
  { value: 'USD', label: 'Dólar Americano (US$)' },
  { value: 'EUR', label: 'Euro (€)' },
  { value: 'GBP', label: 'Libra Esterlina (£)' },
  { value: 'JPY', label: 'Iene Japonês (¥)' },
  { value: 'CAD', label: 'Dólar Canadense (C$)' },
  { value: 'AUD', label: 'Dólar Australiano (A$)' },
] as const;

export const DATE_FORMAT_OPTIONS = [
  { value: 'DD/MM/YYYY', label: 'DD/MM/YYYY (31/12/2024)' },
  { value: 'MM/DD/YYYY', label: 'MM/DD/YYYY (12/31/2024)' },
  { value: 'YYYY-MM-DD', label: 'YYYY-MM-DD (2024-12-31)' },
  { value: 'DD-MM-YYYY', label: 'DD-MM-YYYY (31-12-2024)' },
] as const;

export const LANGUAGE_OPTIONS = [
  { value: 'pt-BR', label: 'Português (Brasil)' },
  { value: 'en-US', label: 'English (United States)' },
  { value: 'es-ES', label: 'Español (España)' },
] as const;

