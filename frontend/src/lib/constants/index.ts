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
} as const;

