/**
 * API client para carteiras financeiras.
 */
import { apiClient } from './client';
import type { Wallet, WalletResponse } from '../../types';

export interface WalletCreate {
  name: string;
  description?: string;
  initial_balance: number;
  currency?: string;
}

export interface WalletUpdate {
  name?: string;
  description?: string;
  initial_balance?: number;
  currency?: string;
  is_active?: boolean;
}

/**
 * Busca todas as carteiras do usuário.
 */
export async function getWallets(): Promise<Wallet[]> {
  const response = await apiClient.get<WalletResponse[]>('/wallets');
  return response.data;
}

/**
 * Busca uma carteira específica por ID.
 */
export async function getWallet(id: string): Promise<Wallet> {
  const response = await apiClient.get<WalletResponse>(`/wallets/${id}`);
  return response.data;
}

/**
 * Cria uma nova carteira.
 */
export async function createWallet(data: WalletCreate): Promise<Wallet> {
  const response = await apiClient.post<WalletResponse>('/wallets', data);
  return response.data;
}

/**
 * Atualiza uma carteira existente.
 */
export async function updateWallet(
  id: string,
  data: WalletUpdate
): Promise<Wallet> {
  const response = await apiClient.put<WalletResponse>(`/wallets/${id}`, data);
  return response.data;
}

/**
 * Deleta uma carteira.
 */
export async function deleteWallet(id: string): Promise<void> {
  await apiClient.delete(`/wallets/${id}`);
}

/**
 * Define uma carteira como ativa.
 */
export async function setActiveWallet(id: string): Promise<Wallet> {
  const response = await apiClient.patch<WalletResponse>(
    `/wallets/${id}/set-active`
  );
  return response.data;
}

