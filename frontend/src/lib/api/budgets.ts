/**
 * API client para orçamentos (Budgets).
 */
import { apiClient } from './client';

export interface Budget {
  id: string;
  user_id: string;
  wallet_id?: string;
  category_id?: string;
  name: string;
  description?: string;
  amount: number;
  period: 'monthly' | 'quarterly' | 'yearly' | 'custom';
  start_date: string;
  end_date: string;
  status: 'active' | 'exceeded' | 'completed' | 'cancelled';
  alert_threshold?: number;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface BudgetWithSpent extends Budget {
  spent_amount: number;
  remaining_amount: number;
  percentage_used: number;
  is_exceeded: boolean;
  should_alert: boolean;
}

export interface BudgetCreate {
  name: string;
  description?: string;
  amount: number;
  period?: 'monthly' | 'quarterly' | 'yearly' | 'custom';
  start_date: string;
  end_date: string;
  alert_threshold?: number;
  wallet_id?: string;
  category_id?: string;
  status?: 'active' | 'exceeded' | 'completed' | 'cancelled';
  is_active?: boolean;
}

export interface BudgetUpdate {
  name?: string;
  description?: string;
  amount?: number;
  period?: 'monthly' | 'quarterly' | 'yearly' | 'custom';
  start_date?: string;
  end_date?: string;
  alert_threshold?: number;
  wallet_id?: string;
  category_id?: string;
  status?: 'active' | 'exceeded' | 'completed' | 'cancelled';
  is_active?: boolean;
}

export interface BudgetSummary {
  total_budgets: number;
  active_budgets: number;
  exceeded_budgets: number;
  total_budgeted: number;
  total_spent: number;
  total_remaining: number;
  budgets: BudgetWithSpent[];
}

export interface SpentAmountResponse {
  budget_id: string;
  spent_amount: number;
  budget_amount: number;
  remaining_amount: number;
  percentage_used: number;
}

/**
 * Busca todos os orçamentos do usuário.
 */
export async function getBudgets(params?: {
  period?: string;
  status?: string;
  category_id?: string;
  wallet_id?: string;
  is_active?: boolean;
  include_expired?: boolean;
}): Promise<Budget[]> {
  const response = await apiClient.get<Budget[]>('/budgets', { params });
  return response.data;
}

/**
 * Busca um orçamento específico por ID com valores gastos.
 */
export async function getBudget(id: string): Promise<BudgetWithSpent> {
  const response = await apiClient.get<BudgetWithSpent>(`/budgets/${id}`);
  return response.data;
}

/**
 * Cria um novo orçamento.
 */
export async function createBudget(data: BudgetCreate): Promise<Budget> {
  const response = await apiClient.post<Budget>('/budgets', data);
  return response.data;
}

/**
 * Atualiza um orçamento existente.
 */
export async function updateBudget(
  id: string,
  data: BudgetUpdate
): Promise<Budget> {
  const response = await apiClient.put<Budget>(`/budgets/${id}`, data);
  return response.data;
}

/**
 * Deleta um orçamento.
 */
export async function deleteBudget(id: string): Promise<void> {
  await apiClient.delete(`/budgets/${id}`);
}

/**
 * Busca todos os orçamentos ativos.
 */
export async function getActiveBudgets(
  category_id?: string
): Promise<Budget[]> {
  const response = await apiClient.get<Budget[]>('/budgets/active/list', {
    params: { category_id }
  });
  return response.data;
}

/**
 * Busca todos os orçamentos excedidos.
 */
export async function getExceededBudgets(): Promise<Budget[]> {
  const response = await apiClient.get<Budget[]>('/budgets/exceeded/list');
  return response.data;
}

/**
 * Busca resumo de todos os orçamentos.
 */
export async function getBudgetsSummary(): Promise<BudgetSummary> {
  const response = await apiClient.get<BudgetSummary>('/budgets/summary/all');
  return response.data;
}

/**
 * Busca o valor gasto em um orçamento.
 */
export async function getSpentAmount(id: string): Promise<SpentAmountResponse> {
  const response = await apiClient.get<SpentAmountResponse>(
    `/budgets/${id}/spent-amount`
  );
  return response.data;
}

