/**
 * API client para assinaturas (Subscriptions).
 */
import { apiClient } from './client';
import type { Subscription, SubscriptionResponse } from '../../types';

export interface SubscriptionCreate {
  name: string;
  description?: string;
  service_name?: string;
  provider_name?: string;
  subscription_type?: 'streaming' | 'software' | 'gym' | 'music' | 'news' | 'cloud' | 'other';
  amount: number;
  billing_frequency: 'daily' | 'weekly' | 'monthly' | 'quarterly' | 'annual';
  start_date: string;
  end_date?: string;
  next_billing_date?: string;
  cancellation_date?: string;
  wallet_id?: string;
  category_id?: string;
  status?: 'active' | 'paused' | 'cancelled' | 'expired';
  is_active?: boolean;
}

export interface SubscriptionUpdate {
  name?: string;
  description?: string;
  service_name?: string;
  provider_name?: string;
  subscription_type?: 'streaming' | 'software' | 'gym' | 'music' | 'news' | 'cloud' | 'other';
  amount?: number;
  billing_frequency?: 'daily' | 'weekly' | 'monthly' | 'quarterly' | 'annual';
  start_date?: string;
  end_date?: string;
  next_billing_date?: string;
  cancellation_date?: string;
  wallet_id?: string;
  category_id?: string;
  status?: 'active' | 'paused' | 'cancelled' | 'expired';
  is_active?: boolean;
}

export interface TotalCostResponse {
  user_id: string;
  period: 'monthly' | 'annual';
  total_cost: number;
  currency: string;
}

/**
 * Busca todas as assinaturas do usuário.
 */
export async function getSubscriptions(params?: {
  status?: string;
  subscription_type?: string;
  billing_frequency?: string;
  wallet_id?: string;
  is_active?: boolean;
}): Promise<Subscription[]> {
  const response = await apiClient.get<SubscriptionResponse[]>('/subscriptions', { params });
  return response.data;
}

/**
 * Busca uma assinatura específica por ID.
 */
export async function getSubscription(id: string): Promise<Subscription> {
  const response = await apiClient.get<SubscriptionResponse>(`/subscriptions/${id}`);
  return response.data;
}

/**
 * Cria uma nova assinatura.
 */
export async function createSubscription(data: SubscriptionCreate): Promise<Subscription> {
  const response = await apiClient.post<SubscriptionResponse>('/subscriptions', data);
  return response.data;
}

/**
 * Atualiza uma assinatura existente.
 */
export async function updateSubscription(
  id: string,
  data: SubscriptionUpdate
): Promise<Subscription> {
  const response = await apiClient.put<SubscriptionResponse>(`/subscriptions/${id}`, data);
  return response.data;
}

/**
 * Deleta uma assinatura.
 */
export async function deleteSubscription(id: string): Promise<void> {
  await apiClient.delete(`/subscriptions/${id}`);
}

/**
 * Busca assinaturas com cobrança nos próximos N dias.
 */
export async function getUpcomingBillings(days: number = 30): Promise<Subscription[]> {
  const response = await apiClient.get<SubscriptionResponse[]>('/subscriptions/upcoming/billings', {
    params: { days }
  });
  return response.data;
}

/**
 * Busca o custo total mensal ou anual de todas as assinaturas ativas.
 */
export async function getTotalCost(period: 'monthly' | 'annual' = 'monthly'): Promise<TotalCostResponse> {
  const response = await apiClient.get<TotalCostResponse>('/subscriptions/total-cost', {
    params: { period }
  });
  return response.data;
}

