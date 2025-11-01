/**
 * API client para transações recorrentes.
 */
import { apiClient } from './client';
import type {
  RecurringTransaction,
  RecurringTransactionResponse,
  RecurringTransactionOccurrencesResponse,
} from '../../types';

export interface RecurringTransactionCreate {
  wallet_id: string;
  category_id: string;
  subcategory_id?: string;
  type: 'income' | 'expense';
  classification?: 'fixed' | 'variable';
  value: number;
  description: string;
  notes?: string;
  frequency: 'daily' | 'weekly' | 'monthly' | 'yearly';
  start_date: string;
  end_date?: string;
  day_of_month?: number;
  day_of_week?: number;
}

export interface RecurringTransactionUpdate {
  wallet_id?: string;
  category_id?: string;
  subcategory_id?: string;
  type?: 'income' | 'expense';
  classification?: 'fixed' | 'variable';
  value?: number;
  description?: string;
  notes?: string;
  frequency?: 'daily' | 'weekly' | 'monthly' | 'yearly';
  start_date?: string;
  end_date?: string;
  day_of_month?: number;
  day_of_week?: number;
  status?: 'active' | 'paused' | 'cancelled';
}

export interface GenerateTransactionsResponse {
  recurring_transaction_id: string;
  generated_count: number;
  transaction_ids: string[];
}

/**
 * Busca todas as transações recorrentes do usuário.
 */
export async function getRecurringTransactions(params?: {
  status?: string;
  wallet_id?: string;
}): Promise<RecurringTransaction[]> {
  const response = await apiClient.get<RecurringTransactionResponse[]>(
    '/recurring-transactions',
    { params }
  );
  return response.data;
}

/**
 * Busca uma transação recorrente específica por ID.
 */
export async function getRecurringTransaction(id: string): Promise<RecurringTransaction> {
  const response = await apiClient.get<RecurringTransactionResponse>(
    `/recurring-transactions/${id}`
  );
  return response.data;
}

/**
 * Cria uma nova transação recorrente.
 */
export async function createRecurringTransaction(
  data: RecurringTransactionCreate
): Promise<RecurringTransaction> {
  const response = await apiClient.post<RecurringTransactionResponse>(
    '/recurring-transactions',
    data
  );
  return response.data;
}

/**
 * Atualiza uma transação recorrente existente.
 */
export async function updateRecurringTransaction(
  id: string,
  data: RecurringTransactionUpdate
): Promise<RecurringTransaction> {
  const response = await apiClient.put<RecurringTransactionResponse>(
    `/recurring-transactions/${id}`,
    data
  );
  return response.data;
}

/**
 * Deleta uma transação recorrente.
 */
export async function deleteRecurringTransaction(id: string): Promise<void> {
  await apiClient.delete(`/recurring-transactions/${id}`);
}

/**
 * Pausa uma transação recorrente.
 */
export async function pauseRecurringTransaction(
  id: string
): Promise<RecurringTransaction> {
  const response = await apiClient.post<RecurringTransactionResponse>(
    `/recurring-transactions/${id}/pause`
  );
  return response.data;
}

/**
 * Resume uma transação recorrente pausada.
 */
export async function resumeRecurringTransaction(
  id: string
): Promise<RecurringTransaction> {
  const response = await apiClient.post<RecurringTransactionResponse>(
    `/recurring-transactions/${id}/resume`
  );
  return response.data;
}

/**
 * Busca próximas ocorrências de uma transação recorrente.
 */
export async function getRecurringTransactionOccurrences(
  id: string,
  params?: {
    limit?: number;
    end_date?: string;
  }
): Promise<RecurringTransactionOccurrencesResponse> {
  const response = await apiClient.get<RecurringTransactionOccurrencesResponse>(
    `/recurring-transactions/${id}/occurrences`,
    { params }
  );
  return response.data;
}

/**
 * Gera transações a partir de uma transação recorrente.
 */
export async function generateRecurringTransactions(
  id: string,
  params?: {
    months_ahead?: number;
    force?: boolean;
  }
): Promise<GenerateTransactionsResponse> {
  const response = await apiClient.post<GenerateTransactionsResponse>(
    `/recurring-transactions/${id}/generate`,
    {},
    { params }
  );
  return response.data;
}

