/**
 * API client para empréstimos.
 */
import { apiClient } from './client';
import type { Loan, LoanResponse } from '../../types';

export interface LoanCreate {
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
  wallet_id?: string;
  status?: 'active' | 'paid' | 'defaulted' | 'settled' | 'cancelled';
  is_active?: boolean;
}

export interface LoanUpdate {
  name?: string;
  description?: string;
  direction?: 'given' | 'received';
  loan_type?: 'personal' | 'business' | 'family' | 'friend' | 'bank' | 'other';
  borrower_name?: string;
  lender_name?: string;
  total_amount?: number;
  current_balance?: number;
  interest_rate?: number;
  minimum_payment?: number;
  loan_date?: string;
  due_date?: string;
  payment_frequency?: 'weekly' | 'biweekly' | 'monthly' | 'quarterly' | 'yearly' | 'one_time';
  wallet_id?: string;
  status?: 'active' | 'paid' | 'defaulted' | 'settled' | 'cancelled';
  is_active?: boolean;
}

export interface RemainingAmountResponse {
  loan_id: string;
  remaining_amount: number;
  current_balance: number;
  total_amount: number;
}

export interface TotalPaidResponse {
  loan_id: string;
  total_paid: number;
  current_balance: number;
  total_amount: number;
}

export interface LoanProgressResponse {
  loan_id: string;
  progress_percentage: number;
  total_paid: number;
  remaining_amount: number;
  total_amount: number;
  current_balance: number;
}

/**
 * Busca todos os empréstimos do usuário.
 */
export async function getLoans(params?: {
  direction?: string;
  status?: string;
  is_active?: boolean;
}): Promise<Loan[]> {
  const response = await apiClient.get<LoanResponse[]>('/loans', { params });
  return response.data;
}

/**
 * Busca um empréstimo específico por ID.
 */
export async function getLoan(id: string): Promise<Loan> {
  const response = await apiClient.get<LoanResponse>(`/loans/${id}`);
  return response.data;
}

/**
 * Cria um novo empréstimo.
 */
export async function createLoan(data: LoanCreate): Promise<Loan> {
  const response = await apiClient.post<LoanResponse>('/loans', data);
  return response.data;
}

/**
 * Atualiza um empréstimo existente.
 */
export async function updateLoan(
  id: string,
  data: LoanUpdate
): Promise<Loan> {
  const response = await apiClient.put<LoanResponse>(`/loans/${id}`, data);
  return response.data;
}

/**
 * Deleta um empréstimo.
 */
export async function deleteLoan(id: string): Promise<void> {
  await apiClient.delete(`/loans/${id}`);
}

/**
 * Busca o valor restante de um empréstimo.
 */
export async function getRemainingAmount(id: string): Promise<RemainingAmountResponse> {
  const response = await apiClient.get<RemainingAmountResponse>(
    `/loans/${id}/remaining-amount`
  );
  return response.data;
}

/**
 * Busca o total já pago/recebido de um empréstimo.
 */
export async function getTotalPaid(id: string): Promise<TotalPaidResponse> {
  const response = await apiClient.get<TotalPaidResponse>(
    `/loans/${id}/total-paid`
  );
  return response.data;
}

/**
 * Busca o progresso de pagamento/recebimento de um empréstimo.
 */
export async function getLoanProgress(id: string): Promise<LoanProgressResponse> {
  const response = await apiClient.get<LoanProgressResponse>(
    `/loans/${id}/progress`
  );
  return response.data;
}

