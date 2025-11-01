/**
 * API client para categorias.
 */
import { apiClient } from './client';
import type { Category, CategoryResponse } from '../../types';

export interface CategoryCreate {
  name: string;
  type?: 'income' | 'expense' | 'both';
  parent_id?: string;
  icon?: string;
  color?: string;
}

export interface CategoryUpdate {
  name?: string;
  type?: 'income' | 'expense' | 'both';
  parent_id?: string;
  icon?: string;
  color?: string;
}

/**
 * Busca todas as categorias.
 */
export async function getCategories(
  typeFilter?: 'income' | 'expense' | 'both',
  includeSubcategories: boolean = true
): Promise<Category[]> {
  const params: Record<string, any> = {};
  if (typeFilter) {
    params.type_filter = typeFilter;
  }
  params.include_subcategories = includeSubcategories;
  
  const response = await apiClient.get<CategoryResponse[]>('/categories', { params });
  return response.data;
}

/**
 * Busca uma categoria específica por ID.
 */
export async function getCategory(id: string): Promise<Category> {
  const response = await apiClient.get<CategoryResponse>(`/categories/${id}`);
  return response.data;
}

/**
 * Cria uma nova categoria.
 */
export async function createCategory(data: CategoryCreate): Promise<Category> {
  const response = await apiClient.post<CategoryResponse>('/categories', data);
  return response.data;
}

/**
 * Atualiza uma categoria existente.
 */
export async function updateCategory(
  id: string,
  data: CategoryUpdate
): Promise<Category> {
  const response = await apiClient.put<CategoryResponse>(`/categories/${id}`, data);
  return response.data;
}

/**
 * Deleta uma categoria.
 */
export async function deleteCategory(id: string): Promise<void> {
  await apiClient.delete(`/categories/${id}`);
}

