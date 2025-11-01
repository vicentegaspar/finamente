/**
 * API client para wishlist.
 */
import { apiClient } from './client';
import type { WishlistItem, WishlistItemResponse } from '../../types';

export interface WishlistItemCreate {
  name: string;
  description?: string;
  target_price: number;
  current_saved_amount?: number;
  priority?: 'high' | 'medium' | 'low';
  category?: 'electronics' | 'clothing' | 'travel' | 'food' | 'entertainment' | 'home' | 'health' | 'education' | 'sports' | 'other';
  status?: 'wishlist' | 'saved' | 'purchased' | 'cancelled';
  target_date?: string;
  purchase_date?: string;
  actual_price?: number;
  image_url?: string;
  wallet_id?: string;
}

export interface WishlistItemUpdate {
  name?: string;
  description?: string;
  target_price?: number;
  current_saved_amount?: number;
  priority?: 'high' | 'medium' | 'low';
  category?: 'electronics' | 'clothing' | 'travel' | 'food' | 'entertainment' | 'home' | 'health' | 'education' | 'sports' | 'other';
  status?: 'wishlist' | 'saved' | 'purchased' | 'cancelled';
  target_date?: string;
  purchase_date?: string;
  actual_price?: number;
  image_url?: string;
  wallet_id?: string;
}

export interface WishlistProgressResponse {
  item_id: string;
  progress_percentage: number;
  current_saved_amount: number;
  remaining_amount: number;
  target_price: number;
}

export interface WishlistRemainingResponse {
  item_id: string;
  remaining_amount: number;
  current_saved_amount: number;
  target_price: number;
}

/**
 * Busca todos os itens da wishlist do usuário.
 */
export async function getWishlistItems(params?: {
  status?: string;
  priority?: string;
  category?: string;
}): Promise<WishlistItem[]> {
  const response = await apiClient.get<WishlistItemResponse[]>('/wishlist', { params });
  return response.data;
}

/**
 * Busca um item da wishlist específico por ID.
 */
export async function getWishlistItem(id: string): Promise<WishlistItem> {
  const response = await apiClient.get<WishlistItemResponse>(`/wishlist/${id}`);
  return response.data;
}

/**
 * Cria um novo item da wishlist.
 */
export async function createWishlistItem(data: WishlistItemCreate): Promise<WishlistItem> {
  const response = await apiClient.post<WishlistItemResponse>('/wishlist', data);
  return response.data;
}

/**
 * Atualiza um item da wishlist existente.
 */
export async function updateWishlistItem(
  id: string,
  data: WishlistItemUpdate
): Promise<WishlistItem> {
  const response = await apiClient.put<WishlistItemResponse>(`/wishlist/${id}`, data);
  return response.data;
}

/**
 * Deleta um item da wishlist.
 */
export async function deleteWishlistItem(id: string): Promise<void> {
  await apiClient.delete(`/wishlist/${id}`);
}

/**
 * Busca o progresso de economia de um item da wishlist.
 */
export async function getWishlistProgress(id: string): Promise<WishlistProgressResponse> {
  const response = await apiClient.get<WishlistProgressResponse>(
    `/wishlist/${id}/progress`
  );
  return response.data;
}

/**
 * Busca o valor restante que precisa ser economizado.
 */
export async function getWishlistRemaining(id: string): Promise<WishlistRemainingResponse> {
  const response = await apiClient.get<WishlistRemainingResponse>(
    `/wishlist/${id}/remaining`
  );
  return response.data;
}

