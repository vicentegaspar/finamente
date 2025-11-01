/**
 * API client para investimentos.
 */
import { apiClient } from './client';
import type { Investment, InvestmentResponse } from '../../types';

export interface InvestmentCreate {
  name: string;
  symbol?: string;
  investment_type: 'stocks' | 'fixed_income' | 'real_estate' | 'cryptocurrency';
  purchase_date: string;
  purchase_price: number;
  quantity: number;
  current_price?: number;
  currency?: string;
  broker_platform?: string;
  status?: 'active' | 'sold' | 'matured' | 'cancelled';
  notes?: string;
  dividend_yield?: number;
  wallet_id?: string;
}

export interface InvestmentUpdate {
  name?: string;
  symbol?: string;
  investment_type?: 'stocks' | 'fixed_income' | 'real_estate' | 'cryptocurrency';
  purchase_date?: string;
  purchase_price?: number;
  quantity?: number;
  current_price?: number;
  currency?: string;
  broker_platform?: string;
  status?: 'active' | 'sold' | 'matured' | 'cancelled';
  notes?: string;
  dividend_yield?: number;
  wallet_id?: string;
}

export interface InvestmentPerformanceResponse {
  investment_id: string;
  total_purchase_value: number;
  current_value: number;
  total_return: number;
  return_percentage: number;
  current_price?: number;
  purchase_price: number;
  quantity: number;
}

/**
 * Busca todos os investimentos do usuário.
 */
export async function getInvestments(params?: {
  investment_type?: string;
  status?: string;
}): Promise<Investment[]> {
  const response = await apiClient.get<InvestmentResponse[]>('/investments', { params });
  return response.data;
}

/**
 * Busca um investimento específico por ID.
 */
export async function getInvestment(id: string): Promise<Investment> {
  const response = await apiClient.get<InvestmentResponse>(`/investments/${id}`);
  return response.data;
}

/**
 * Cria um novo investimento.
 */
export async function createInvestment(data: InvestmentCreate): Promise<Investment> {
  const response = await apiClient.post<InvestmentResponse>('/investments', data);
  return response.data;
}

/**
 * Atualiza um investimento existente.
 */
export async function updateInvestment(
  id: string,
  data: InvestmentUpdate
): Promise<Investment> {
  const response = await apiClient.put<InvestmentResponse>(`/investments/${id}`, data);
  return response.data;
}

/**
 * Deleta um investimento.
 */
export async function deleteInvestment(id: string): Promise<void> {
  await apiClient.delete(`/investments/${id}`);
}

/**
 * Busca métricas de performance de um investimento.
 */
export async function getInvestmentPerformance(
  id: string
): Promise<InvestmentPerformanceResponse> {
  const response = await apiClient.get<InvestmentPerformanceResponse>(
    `/investments/${id}/performance`
  );
  return response.data;
}

