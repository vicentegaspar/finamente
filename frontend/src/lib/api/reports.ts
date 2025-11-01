/**
 * API client para relatórios financeiros.
 */
import { apiClient } from './client';
import type {
  SummaryResponse,
  EvolutionResponse,
  CategoryDistributionResponse,
  UpcomingDueResponse,
  OverdueResponse,
} from '../../types';

export interface ReportFilters {
  wallet_id?: string;
  start_date?: string;
  end_date?: string;
}

export interface EvolutionFilters extends ReportFilters {
  group_by?: 'day' | 'week' | 'month' | 'year';
}

export interface CategoryDistributionFilters extends ReportFilters {
  type?: 'income' | 'expense';
}

export interface UpcomingDueFilters {
  wallet_id?: string;
  days?: number;
}

/**
 * Busca resumo financeiro.
 */
export async function getSummary(
  filters?: ReportFilters
): Promise<SummaryResponse> {
  const params = new URLSearchParams();

  if (filters?.wallet_id) params.append('wallet_id', filters.wallet_id);
  if (filters?.start_date) params.append('start_date', filters.start_date);
  if (filters?.end_date) params.append('end_date', filters.end_date);

  const response = await apiClient.get<SummaryResponse>(
    `/reports/summary${params.toString() ? '?' + params.toString() : ''}`
  );
  return response.data;
}

/**
 * Busca evolução temporal de receitas e despesas.
 */
export async function getEvolution(
  filters?: EvolutionFilters
): Promise<EvolutionResponse[]> {
  const params = new URLSearchParams();

  if (filters?.wallet_id) params.append('wallet_id', filters.wallet_id);
  if (filters?.start_date) params.append('start_date', filters.start_date);
  if (filters?.end_date) params.append('end_date', filters.end_date);
  if (filters?.group_by) params.append('group_by', filters.group_by);

  const response = await apiClient.get<EvolutionResponse[]>(
    `/reports/evolution${params.toString() ? '?' + params.toString() : ''}`
  );
  return response.data;
}

/**
 * Busca distribuição de transações por categoria.
 */
export async function getCategoryDistribution(
  filters?: CategoryDistributionFilters
): Promise<CategoryDistributionResponse[]> {
  const params = new URLSearchParams();

  if (filters?.wallet_id) params.append('wallet_id', filters.wallet_id);
  if (filters?.start_date) params.append('start_date', filters.start_date);
  if (filters?.end_date) params.append('end_date', filters.end_date);
  if (filters?.type) params.append('type', filters.type);

  const response = await apiClient.get<CategoryDistributionResponse[]>(
    `/reports/category-distribution${params.toString() ? '?' + params.toString() : ''}`
  );
  return response.data;
}

/**
 * Busca transações com vencimento nos próximos N dias.
 */
export async function getUpcomingDue(
  filters?: UpcomingDueFilters
): Promise<UpcomingDueResponse[]> {
  const params = new URLSearchParams();

  if (filters?.wallet_id) params.append('wallet_id', filters.wallet_id);
  if (filters?.days) params.append('days', filters.days.toString());

  const response = await apiClient.get<UpcomingDueResponse[]>(
    `/reports/upcoming-due${params.toString() ? '?' + params.toString() : ''}`
  );
  return response.data;
}

/**
 * Busca transações vencidas.
 */
export async function getOverdue(
  wallet_id?: string
): Promise<OverdueResponse[]> {
  const params = new URLSearchParams();

  if (wallet_id) params.append('wallet_id', wallet_id);

  const response = await apiClient.get<OverdueResponse[]>(
    `/reports/overdue${params.toString() ? '?' + params.toString() : ''}`
  );
  return response.data;
}

