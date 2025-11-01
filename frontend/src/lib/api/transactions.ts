/**
 * API client para transações financeiras.
 */
import { apiClient } from './client';
import type { Transaction, TransactionResponse } from '../../types';

export interface TransactionCreate {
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
  is_recurring?: boolean;
  recurrence_frequency?: 'daily' | 'weekly' | 'monthly' | 'yearly';
  status?: 'pending' | 'paid' | 'overdue' | 'cancelled';
  tags?: string[];
}

export interface TransactionUpdate {
  type?: 'income' | 'expense';
  classification?: 'fixed' | 'variable';
  category_id?: string;
  subcategory_id?: string;
  value?: number;
  due_date?: string;
  paid_date?: string;
  description?: string;
  notes?: string;
  is_recurring?: boolean;
  recurrence_frequency?: 'daily' | 'weekly' | 'monthly' | 'yearly';
  status?: 'pending' | 'paid' | 'overdue' | 'cancelled';
  tags?: string[];
}

export interface TransactionFilters {
  wallet_id?: string;
  type?: 'income' | 'expense';
  category_id?: string;
  status?: 'pending' | 'paid' | 'overdue' | 'cancelled';
  start_date?: string;
  end_date?: string;
  skip?: number;
  limit?: number;
}

/**
 * Busca todas as transações do usuário com filtros opcionais.
 */
export async function getTransactions(
  filters?: TransactionFilters
): Promise<Transaction[]> {
  const response = await apiClient.get<TransactionResponse[]>('/transactions', {
    params: filters,
  });
  return response.data;
}

/**
 * Busca uma transação específica por ID.
 */
export async function getTransaction(id: string): Promise<Transaction> {
  const response = await apiClient.get<TransactionResponse>(`/transactions/${id}`);
  return response.data;
}

/**
 * Cria uma nova transação.
 */
export async function createTransaction(
  data: TransactionCreate
): Promise<Transaction> {
  const response = await apiClient.post<TransactionResponse>(
    '/transactions',
    data
  );
  return response.data;
}

/**
 * Atualiza uma transação existente.
 */
export async function updateTransaction(
  id: string,
  data: TransactionUpdate
): Promise<Transaction> {
  const response = await apiClient.put<TransactionResponse>(
    `/transactions/${id}`,
    data
  );
  return response.data;
}

/**
 * Deleta uma transação.
 */
export async function deleteTransaction(id: string): Promise<void> {
  await apiClient.delete(`/transactions/${id}`);
}

/**
 * Marca uma transação como paga.
 */
export async function markTransactionPaid(
  id: string,
  paid_date?: string
): Promise<Transaction> {
  const response = await apiClient.patch<TransactionResponse>(
    `/transactions/${id}/mark-paid`,
    null,
    {
      params: paid_date ? { paid_date } : undefined,
    }
  );
  return response.data;
}

