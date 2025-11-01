/**
 * API client para fontes de renda.
 */
import { apiClient } from './client';
import type { IncomeSource, IncomeSourceResponse } from '../../types';

export interface IncomeSourceCreate {
  name: string;
  description?: string;
  income_type?: 'salary' | 'freelance' | 'business' | 'investment' | 'rental' | 'pension' | 'other';
  expected_monthly_amount: number;
  payment_frequency?: 'daily' | 'weekly' | 'biweekly' | 'monthly' | 'quarterly' | 'yearly' | 'irregular';
  status?: 'active' | 'inactive' | 'on_hold';
  start_date: string;
  end_date?: string;
  last_payment_date?: string;
  is_active?: boolean;
  is_taxable?: boolean;
  wallet_id?: string;
}

export interface IncomeSourceUpdate {
  name?: string;
  description?: string;
  income_type?: 'salary' | 'freelance' | 'business' | 'investment' | 'rental' | 'pension' | 'other';
  expected_monthly_amount?: number;
  payment_frequency?: 'daily' | 'weekly' | 'biweekly' | 'monthly' | 'quarterly' | 'yearly' | 'irregular';
  status?: 'active' | 'inactive' | 'on_hold';
  start_date?: string;
  end_date?: string;
  last_payment_date?: string;
  is_active?: boolean;
  is_taxable?: boolean;
  wallet_id?: string;
}

export interface TotalIncomeResponse {
  total_monthly_income: number;
  currency: string;
}

/**
 * Busca todas as fontes de renda do usuário.
 */
export async function getIncomeSources(params?: {
  status?: string;
  income_type?: string;
  is_active?: boolean;
}): Promise<IncomeSource[]> {
  const response = await apiClient.get<IncomeSourceResponse[]>('/income-sources', { params });
  return response.data;
}

/**
 * Busca uma fonte de renda específica por ID.
 */
export async function getIncomeSource(id: string): Promise<IncomeSource> {
  const response = await apiClient.get<IncomeSourceResponse>(`/income-sources/${id}`);
  return response.data;
}

/**
 * Cria uma nova fonte de renda.
 */
export async function createIncomeSource(data: IncomeSourceCreate): Promise<IncomeSource> {
  const response = await apiClient.post<IncomeSourceResponse>('/income-sources', data);
  return response.data;
}

/**
 * Atualiza uma fonte de renda existente.
 */
export async function updateIncomeSource(
  id: string,
  data: IncomeSourceUpdate
): Promise<IncomeSource> {
  const response = await apiClient.put<IncomeSourceResponse>(`/income-sources/${id}`, data);
  return response.data;
}

/**
 * Deleta uma fonte de renda.
 */
export async function deleteIncomeSource(id: string): Promise<void> {
  await apiClient.delete(`/income-sources/${id}`);
}

/**
 * Busca a renda mensal total do usuário.
 */
export async function getTotalMonthlyIncome(): Promise<TotalIncomeResponse> {
  const response = await apiClient.get<TotalIncomeResponse>('/income-sources/total/monthly');
  return response.data;
}

/**
 * Busca apenas as fontes de renda ativas.
 */
export async function getActiveIncomeSources(): Promise<IncomeSource[]> {
  const response = await apiClient.get<IncomeSourceResponse[]>('/income-sources/active');
  return response.data;
}

