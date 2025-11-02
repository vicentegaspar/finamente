/**
 * Tipos TypeScript compartilhados.
 */

export interface User {
  id: string;
  email: string;
  username: string;
  created_at: string;
  updated_at: string;
}

export interface UserSettings {
  id: string;
  user_id: string;
  currency: string;
  date_format: string;
  language: string;
  theme: 'light' | 'dark';
  notifications_enabled: boolean;
  created_at: string;
  updated_at: string;
}

export interface UserSettingsUpdate {
  currency?: string;
  date_format?: string;
  language?: string;
  theme?: 'light' | 'dark';
  notifications_enabled?: boolean;
}

export interface ProfileUpdate {
  email?: string;
  username?: string;
}

export interface PasswordChange {
  current_password: string;
  new_password: string;
}

export interface Token {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface Wallet {
  id: string;
  user_id: string;
  name: string;
  description?: string;
  initial_balance: number;
  currency: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface Category {
  id: string;
  name: string;
  type: 'income' | 'expense' | 'both';
  parent_id?: string;
  icon?: string;
  color?: string;
  created_at: string;
  updated_at: string;
  subcategories?: Category[];
}

export interface Subcategory {
  id: string;
  name: string;
  type: 'income' | 'expense' | 'both';
  parent_id: string;  // Required for subcategories
  parent?: {
    id: string;
    name: string;
    type: 'income' | 'expense' | 'both';
  };
  icon?: string;
  color?: string;
  created_at: string;
  updated_at: string;
}

export interface Transaction {
  id: string;
  wallet_id: string;
  type: 'income' | 'expense';
  classification: 'fixed' | 'variable';
  category_id: string;
  subcategory_id?: string;
  value: number;
  due_date: string;
  paid_date?: string;
  description: string;
  notes?: string;
  is_recurring: boolean;
  recurrence_frequency?: 'daily' | 'weekly' | 'monthly' | 'yearly';
  status: 'pending' | 'paid' | 'overdue' | 'cancelled';
  tags?: string[];
  recurring_transaction_id?: string;
  created_at: string;
  updated_at: string;
}

export interface CreditCard {
  id: string;
  user_id: string;
  wallet_id?: string;
  name: string;
  brand: 'visa' | 'mastercard' | 'amex' | 'elo' | 'hipercard' | 'diners' | 'discover' | 'jcb' | 'other';
  last_four_digits: string;
  expiration_month: number;
  expiration_year: number;
  credit_limit: number;
  current_balance: number;
  due_day: number;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface Debt {
  id: string;
  user_id: string;
  wallet_id?: string;
  name: string;
  description?: string;
  creditor_name: string;
  debt_type: 'loan' | 'credit_card' | 'personal' | 'mortgage' | 'student_loan' | 'car_loan' | 'other';
  total_amount: number;
  current_balance: number;
  interest_rate?: number;
  due_date?: string;
  minimum_payment?: number;
  payment_frequency?: 'weekly' | 'biweekly' | 'monthly' | 'quarterly' | 'yearly' | 'one_time';
  status: 'active' | 'paid' | 'defaulted' | 'settled' | 'in_collection';
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface WishlistItem {
  id: string;
  user_id: string;
  wallet_id?: string;
  name: string;
  description?: string;
  target_price: number;
  current_saved_amount: number;
  priority: 'high' | 'medium' | 'low';
  category: 'electronics' | 'clothing' | 'travel' | 'food' | 'entertainment' | 'home' | 'health' | 'education' | 'sports' | 'other';
  status: 'wishlist' | 'saved' | 'purchased' | 'cancelled';
  target_date?: string;
  purchase_date?: string;
  actual_price?: number;
  image_url?: string;
  created_at: string;
  updated_at: string;
}

export interface CalendarEvent {
  id: string;
  user_id: string;
  title: string;
  description?: string;
  event_date: string;
  event_type: 'transaction' | 'debt' | 'credit_card' | 'wishlist' | 'custom';
  related_entity_type?: string;
  related_entity_id?: string;
  is_reminder: boolean;
  reminder_days_before?: number;
  reminder_sent: boolean;
  status: 'upcoming' | 'completed' | 'cancelled';
  color?: string;
  created_at: string;
  updated_at: string;
}

export interface SavingsGoal {
  id: string;
  user_id: string;
  wallet_id?: string;
  name: string;
  description?: string;
  target_amount: number;
  current_amount: number;
  target_date?: string;
  status: 'active' | 'completed' | 'cancelled' | 'paused';
  priority: 'high' | 'medium' | 'low';
  created_at: string;
  updated_at: string;
}

export interface Investment {
  id: string;
  user_id: string;
  wallet_id?: string;
  name: string;
  symbol?: string;
  investment_type: 'stocks' | 'fixed_income' | 'real_estate' | 'cryptocurrency';
  purchase_date: string;
  purchase_price: number;
  quantity: number;
  current_price?: number;
  currency: string;
  broker_platform?: string;
  status: 'active' | 'sold' | 'matured' | 'cancelled';
  notes?: string;
  dividend_yield?: number;
  total_purchase_value: number;
  current_value: number;
  total_return: number;
  return_percentage: number;
  created_at: string;
  updated_at: string;
}

export interface RecurringTransaction {
  id: string;
  user_id: string;
  wallet_id: string;
  category_id: string;
  subcategory_id?: string;
  type: 'income' | 'expense';
  classification: 'fixed' | 'variable';
  value: number;
  description: string;
  notes?: string;
  frequency: 'daily' | 'weekly' | 'monthly' | 'yearly';
  start_date: string;
  end_date?: string;
  day_of_month?: number;
  day_of_week?: number;
  status: 'active' | 'paused' | 'cancelled';
  last_generated_date?: string;
  next_due_date?: string;
  created_at: string;
  updated_at: string;
}

export interface RecurringTransactionOccurrence {
  due_date: string;
  value: number;
  description: string;
  will_be_generated: boolean;
}

export interface RecurringTransactionOccurrencesResponse {
  recurring_transaction_id: string;
  occurrences: RecurringTransactionOccurrence[];
  total_upcoming: number;
  next_due_date?: string;
}

export interface Bill {
  id: string;
  user_id: string;
  wallet_id?: string;
  category_id?: string;
  name: string;
  description?: string;
  bill_type: 'utility' | 'rent' | 'subscription' | 'insurance' | 'tax' | 'medical' | 'education' | 'other';
  amount: number;
  paid_amount: number;
  due_date: string;
  reminder_date?: string;
  paid_date?: string;
  is_recurring: boolean;
  recurrence_frequency?: 'daily' | 'weekly' | 'monthly' | 'yearly';
  next_due_date?: string;
  status: 'pending' | 'paid' | 'overdue' | 'cancelled';
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface IncomeSource {
  id: string;
  user_id: string;
  wallet_id?: string;
  name: string;
  description?: string;
  income_type: 'salary' | 'freelance' | 'business' | 'investment' | 'rental' | 'pension' | 'other';
  expected_monthly_amount: number;
  payment_frequency: 'daily' | 'weekly' | 'biweekly' | 'monthly' | 'quarterly' | 'yearly' | 'irregular';
  status: 'active' | 'inactive' | 'on_hold';
  start_date: string;
  end_date?: string;
  last_payment_date?: string;
  is_active: boolean;
  is_taxable: boolean;
  created_at: string;
  updated_at: string;
}

export interface Loan {
  id: string;
  user_id: string;
  wallet_id?: string;
  name: string;
  description?: string;
  direction: 'given' | 'received';
  loan_type: 'personal' | 'business' | 'family' | 'friend' | 'bank' | 'other';
  borrower_name?: string;
  lender_name?: string;
  total_amount: number;
  current_balance: number;
  interest_rate?: number;
  minimum_payment?: number;
  loan_date?: string;
  due_date?: string;
  payment_frequency?: 'weekly' | 'biweekly' | 'monthly' | 'quarterly' | 'yearly' | 'one_time';
  status: 'active' | 'paid' | 'defaulted' | 'settled' | 'cancelled';
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface Subscription {
  id: string;
  user_id: string;
  wallet_id?: string;
  category_id?: string;
  name: string;
  description?: string;
  service_name?: string;
  provider_name?: string;
  subscription_type: 'streaming' | 'software' | 'gym' | 'music' | 'news' | 'cloud' | 'other';
  amount: number;
  billing_frequency: 'daily' | 'weekly' | 'monthly' | 'quarterly' | 'annual';
  start_date: string;
  end_date?: string;
  next_billing_date?: string;
  cancellation_date?: string;
  status: 'active' | 'paused' | 'cancelled' | 'expired';
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

// Tipos para compatibilidade com API
export type UserResponse = User;
export type WalletResponse = Wallet;
export type CategoryResponse = Category;
export type SubcategoryResponse = Subcategory;
export type TransactionResponse = Transaction;
export type CreditCardResponse = CreditCard;
export type DebtResponse = Debt;
export type WishlistItemResponse = WishlistItem;
export type CalendarEventResponse = CalendarEvent;
export type SavingsGoalResponse = SavingsGoal;
export type InvestmentResponse = Investment;
export type RecurringTransactionResponse = RecurringTransaction;
export type BillResponse = Bill;
export type IncomeSourceResponse = IncomeSource;
export type LoanResponse = Loan;
export type SubscriptionResponse = Subscription;

// Report Types
export interface SummaryResponse {
  total_income: number;
  total_expense: number;
  balance: number;
  wallets_balance: Record<string, { name: string; balance: number }>;
  period: {
    start_date: string | null;
    end_date: string | null;
  };
}

export interface EvolutionResponse {
  period: string;
  income: number;
  expense: number;
}

export interface CategoryDistributionResponse {
  category_id: string;
  category_name: string;
  total: number;
}

export interface UpcomingDueResponse {
  id: string;
  description: string;
  value: number;
  due_date: string;
  type: 'income' | 'expense';
  wallet_name: string;
}

export interface OverdueResponse {
  id: string;
  description: string;
  value: number;
  due_date: string;
  type: 'income' | 'expense';
  wallet_name: string;
  days_overdue: number;
}

