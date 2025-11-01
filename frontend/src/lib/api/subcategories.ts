/**
 * API client para subcategorias.
 */
import { apiClient } from './client';
import type { Subcategory, SubcategoryResponse } from '../../types';

export interface SubcategoryCreate {
  name: string;
  type?: 'income' | 'expense' | 'both';
  parent_id: string;  // Required for subcategories
  icon?: string;
  color?: string;
}

export interface SubcategoryUpdate {
  name?: string;
  type?: 'income' | 'expense' | 'both';
  parent_id?: string;
  icon?: string;
  color?: string;
}

/**
 * Busca todas as subcategorias.
 */
export async function getSubcategories(
  parentId?: string,
  typeFilter?: 'income' | 'expense' | 'both'
): Promise<Subcategory[]> {
  const params: Record<string, any> = {};
  if (parentId) {
    params.parent_id = parentId;
  }
  if (typeFilter) {
    params.type_filter = typeFilter;
  }
  
  const response = await apiClient.get<SubcategoryResponse[]>('/subcategories', { params });
  return response.data;
}

/**
 * Busca uma subcategoria específica por ID.
 */
export async function getSubcategory(id: string): Promise<Subcategory> {
  const response = await apiClient.get<SubcategoryResponse>(`/subcategories/${id}`);
  return response.data;
}

/**
 * Cria uma nova subcategoria.
 */
export async function createSubcategory(data: SubcategoryCreate): Promise<Subcategory> {
  const response = await apiClient.post<SubcategoryResponse>('/subcategories', data);
  return response.data;
}

/**
 * Atualiza uma subcategoria existente.
 */
export async function updateSubcategory(
  id: string,
  data: SubcategoryUpdate
): Promise<Subcategory> {
  const response = await apiClient.put<SubcategoryResponse>(`/subcategories/${id}`, data);
  return response.data;
}

/**
 * Deleta uma subcategoria.
 */
export async function deleteSubcategory(id: string): Promise<void> {
  await apiClient.delete(`/subcategories/${id}`);
}

/**
 * Busca todas as subcategorias de uma categoria pai.
 */
export async function getSubcategoriesByParent(parentId: string): Promise<Subcategory[]> {
  const response = await apiClient.get<SubcategoryResponse[]>(`/subcategories/parent/${parentId}`);
  return response.data;
}

