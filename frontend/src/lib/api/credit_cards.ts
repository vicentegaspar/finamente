/**
 * API client para cartões de crédito.
 */
import { apiClient } from './client';
import type { CreditCard, CreditCardResponse } from '../../types';

export interface CreditCardCreate {
  name: string;
  brand: 'visa' | 'mastercard' | 'amex' | 'elo' | 'hipercard' | 'diners' | 'discover' | 'jcb' | 'other';
  last_four_digits: string;
  expiration_month: number;
  expiration_year: number;
  credit_limit: number;
  current_balance?: number;
  due_day: number;
  wallet_id?: string;
  is_active?: boolean;
}

export interface CreditCardUpdate {
  name?: string;
  brand?: 'visa' | 'mastercard' | 'amex' | 'elo' | 'hipercard' | 'diners' | 'discover' | 'jcb' | 'other';
  last_four_digits?: string;
  expiration_month?: number;
  expiration_year?: number;
  credit_limit?: number;
  current_balance?: number;
  due_day?: number;
  wallet_id?: string;
  is_active?: boolean;
}

export interface AvailableCreditResponse {
  credit_card_id: string;
  available_credit: number;
  credit_limit: number;
  current_balance: number;
}

/**
 * Busca todos os cartões de crédito do usuário.
 */
export async function getCreditCards(): Promise<CreditCard[]> {
  const response = await apiClient.get<CreditCardResponse[]>('/credit-cards');
  return response.data;
}

/**
 * Busca um cartão de crédito específico por ID.
 */
export async function getCreditCard(id: string): Promise<CreditCard> {
  const response = await apiClient.get<CreditCardResponse>(`/credit-cards/${id}`);
  return response.data;
}

/**
 * Cria um novo cartão de crédito.
 */
export async function createCreditCard(data: CreditCardCreate): Promise<CreditCard> {
  const response = await apiClient.post<CreditCardResponse>('/credit-cards', data);
  return response.data;
}

/**
 * Atualiza um cartão de crédito existente.
 */
export async function updateCreditCard(
  id: string,
  data: CreditCardUpdate
): Promise<CreditCard> {
  const response = await apiClient.put<CreditCardResponse>(`/credit-cards/${id}`, data);
  return response.data;
}

/**
 * Deleta um cartão de crédito.
 */
export async function deleteCreditCard(id: string): Promise<void> {
  await apiClient.delete(`/credit-cards/${id}`);
}

/**
 * Busca o crédito disponível de um cartão.
 */
export async function getAvailableCredit(id: string): Promise<AvailableCreditResponse> {
  const response = await apiClient.get<AvailableCreditResponse>(
    `/credit-cards/${id}/available-credit`
  );
  return response.data;
}

