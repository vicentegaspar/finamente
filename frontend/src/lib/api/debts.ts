/**
 * API client para dívidas.
 */
import { apiClient } from './client';
import type { Debt, DebtResponse } from '../../types';

export interface DebtCreate {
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
  wallet_id?: string;
  status?: 'active' | 'paid' | 'defaulted' | 'settled' | 'in_collection';
  is_active?: boolean;
}

export interface DebtUpdate {
  name?: string;
  description?: string;
  creditor_name?: string;
  debt_type?: 'loan' | 'credit_card' | 'personal' | 'mortgage' | 'student_loan' | 'car_loan' | 'other';
  total_amount?: number;
  current_balance?: number;
  interest_rate?: number;
  due_date?: string;
  minimum_payment?: number;
  payment_frequency?: 'weekly' | 'biweekly' | 'monthly' | 'quarterly' | 'yearly' | 'one_time';
  wallet_id?: string;
  status?: 'active' | 'paid' | 'defaulted' | 'settled' | 'in_collection';
  is_active?: boolean;
}

export interface RemainingAmountResponse {
  debt_id: string;
  remaining_amount: number;
  current_balance: number;
  total_amount: number;
}

export interface TotalPaidResponse {
  debt_id: string;
  total_paid: number;
  current_balance: number;
  total_amount: number;
}

export interface DebtProgressResponse {
  debt_id: string;
  progress_percentage: number;
  total_paid: number;
  remaining_amount: number;
  total_amount: number;
  current_balance: number;
}

/**
 * Busca todas as dívidas do usuário.
 */
export async function getDebts(params?: {
  status?: string;
  is_active?: boolean;
}): Promise<Debt[]> {
  const response = await apiClient.get<DebtResponse[]>('/debts', { params });
  return response.data;
}

/**
 * Busca uma dívida específica por ID.
 */
export async function getDebt(id: string): Promise<Debt> {
  const response = await apiClient.get<DebtResponse>(`/debts/${id}`);
  return response.data;
}

/**
 * Cria uma nova dívida.
 */
export async function createDebt(data: DebtCreate): Promise<Debt> {
  const response = await apiClient.post<DebtResponse>('/debts', data);
  return response.data;
}

/**
 * Atualiza uma dívida existente.
 */
export async function updateDebt(
  id: string,
  data: DebtUpdate
): Promise<Debt> {
  const response = await apiClient.put<DebtResponse>(`/debts/${id}`, data);
  return response.data;
}

/**
 * Deleta uma dívida.
 */
export async function deleteDebt(id: string): Promise<void> {
  await apiClient.delete(`/debts/${id}`);
}

/**
 * Busca o valor restante de uma dívida.
 */
export async function getRemainingAmount(id: string): Promise<RemainingAmountResponse> {
  const response = await apiClient.get<RemainingAmountResponse>(
    `/debts/${id}/remaining-amount`
  );
  return response.data;
}

/**
 * Busca o total já pago de uma dívida.
 */
export async function getTotalPaid(id: string): Promise<TotalPaidResponse> {
  const response = await apiClient.get<TotalPaidResponse>(
    `/debts/${id}/total-paid`
  );
  return response.data;
}

/**
 * Busca o progresso de pagamento de uma dívida.
 */
export async function getDebtProgress(id: string): Promise<DebtProgressResponse> {
  const response = await apiClient.get<DebtProgressResponse>(
    `/debts/${id}/progress`
  );
  return response.data;
}

