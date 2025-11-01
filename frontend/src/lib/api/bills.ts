/**
 * API client para contas a pagar (Bills).
 */
import { apiClient } from './client';
import type { Bill, BillResponse } from '../../types';

export interface BillCreate {
  name: string;
  description?: string;
  bill_type?: 'utility' | 'rent' | 'subscription' | 'insurance' | 'tax' | 'medical' | 'education' | 'other';
  amount: number;
  paid_amount?: number;
  due_date: string;
  reminder_date?: string;
  is_recurring?: boolean;
  recurrence_frequency?: 'daily' | 'weekly' | 'monthly' | 'yearly';
  wallet_id?: string;
  category_id?: string;
  status?: 'pending' | 'paid' | 'overdue' | 'cancelled';
  is_active?: boolean;
}

export interface BillUpdate {
  name?: string;
  description?: string;
  bill_type?: 'utility' | 'rent' | 'subscription' | 'insurance' | 'tax' | 'medical' | 'education' | 'other';
  amount?: number;
  paid_amount?: number;
  due_date?: string;
  reminder_date?: string;
  paid_date?: string;
  is_recurring?: boolean;
  recurrence_frequency?: 'daily' | 'weekly' | 'monthly' | 'yearly';
  next_due_date?: string;
  wallet_id?: string;
  category_id?: string;
  status?: 'pending' | 'paid' | 'overdue' | 'cancelled';
  is_active?: boolean;
}

export interface BillPayRequest {
  paid_amount?: number;
  paid_date?: string;
  create_transaction?: boolean;
}

export interface RemainingAmountResponse {
  bill_id: string;
  remaining_amount: number;
  paid_amount: number;
  amount: number;
}

/**
 * Busca todas as contas do usuário.
 */
export async function getBills(params?: {
  status?: string;
  bill_type?: string;
  wallet_id?: string;
  overdue?: boolean;
  is_active?: boolean;
}): Promise<Bill[]> {
  const response = await apiClient.get<BillResponse[]>('/bills', { params });
  return response.data;
}

/**
 * Busca uma conta específica por ID.
 */
export async function getBill(id: string): Promise<Bill> {
  const response = await apiClient.get<BillResponse>(`/bills/${id}`);
  return response.data;
}

/**
 * Cria uma nova conta.
 */
export async function createBill(data: BillCreate): Promise<Bill> {
  const response = await apiClient.post<BillResponse>('/bills', data);
  return response.data;
}

/**
 * Atualiza uma conta existente.
 */
export async function updateBill(
  id: string,
  data: BillUpdate
): Promise<Bill> {
  const response = await apiClient.put<BillResponse>(`/bills/${id}`, data);
  return response.data;
}

/**
 * Deleta uma conta.
 */
export async function deleteBill(id: string): Promise<void> {
  await apiClient.delete(`/bills/${id}`);
}

/**
 * Marca uma conta como paga.
 */
export async function payBill(
  id: string,
  data: BillPayRequest
): Promise<Bill> {
  const response = await apiClient.post<BillResponse>(`/bills/${id}/pay`, data);
  return response.data;
}

/**
 * Busca todas as contas vencidas.
 */
export async function getOverdueBills(): Promise<Bill[]> {
  const response = await apiClient.get<BillResponse[]>('/bills/overdue');
  return response.data;
}

/**
 * Busca contas com vencimento nos próximos N dias.
 */
export async function getUpcomingBills(days: number = 7): Promise<Bill[]> {
  const response = await apiClient.get<BillResponse[]>('/bills/upcoming', {
    params: { days }
  });
  return response.data;
}

/**
 * Busca o valor restante de uma conta.
 */
export async function getRemainingAmount(id: string): Promise<RemainingAmountResponse> {
  const response = await apiClient.get<RemainingAmountResponse>(
    `/bills/${id}/remaining-amount`
  );
  return response.data;
}

