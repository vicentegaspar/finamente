/**
 * API client para metas de economia.
 */
import { apiClient } from './client';
import type { SavingsGoal, SavingsGoalResponse } from '../../types';

export interface SavingsGoalCreate {
  name: string;
  description?: string;
  target_amount: number;
  current_amount?: number;
  target_date?: string;
  priority?: 'high' | 'medium' | 'low';
  status?: 'active' | 'completed' | 'cancelled' | 'paused';
  wallet_id?: string;
}

export interface SavingsGoalUpdate {
  name?: string;
  description?: string;
  target_amount?: number;
  current_amount?: number;
  target_date?: string;
  priority?: 'high' | 'medium' | 'low';
  status?: 'active' | 'completed' | 'cancelled' | 'paused';
  wallet_id?: string;
}

export interface SavingsProgressResponse {
  goal_id: string;
  progress_percentage: number;
  current_amount: number;
  remaining_amount: number;
  target_amount: number;
}

export interface SavingsRemainingResponse {
  goal_id: string;
  remaining_amount: number;
  current_amount: number;
  target_amount: number;
}

/**
 * Busca todas as metas de economia do usuário.
 */
export async function getSavingsGoals(params?: {
  status?: string;
  priority?: string;
}): Promise<SavingsGoal[]> {
  const response = await apiClient.get<SavingsGoalResponse[]>('/savings', { params });
  return response.data;
}

/**
 * Busca uma meta de economia específica por ID.
 */
export async function getSavingsGoal(id: string): Promise<SavingsGoal> {
  const response = await apiClient.get<SavingsGoalResponse>(`/savings/${id}`);
  return response.data;
}

/**
 * Cria uma nova meta de economia.
 */
export async function createSavingsGoal(data: SavingsGoalCreate): Promise<SavingsGoal> {
  const response = await apiClient.post<SavingsGoalResponse>('/savings', data);
  return response.data;
}

/**
 * Atualiza uma meta de economia existente.
 */
export async function updateSavingsGoal(
  id: string,
  data: SavingsGoalUpdate
): Promise<SavingsGoal> {
  const response = await apiClient.put<SavingsGoalResponse>(`/savings/${id}`, data);
  return response.data;
}

/**
 * Deleta uma meta de economia.
 */
export async function deleteSavingsGoal(id: string): Promise<void> {
  await apiClient.delete(`/savings/${id}`);
}

/**
 * Busca o progresso de economia de uma meta.
 */
export async function getSavingsProgress(id: string): Promise<SavingsProgressResponse> {
  const response = await apiClient.get<SavingsProgressResponse>(
    `/savings/${id}/progress`
  );
  return response.data;
}

/**
 * Busca o valor restante que precisa ser economizado.
 */
export async function getSavingsRemaining(id: string): Promise<SavingsRemainingResponse> {
  const response = await apiClient.get<SavingsRemainingResponse>(
    `/savings/${id}/remaining`
  );
  return response.data;
}

