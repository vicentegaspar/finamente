/**
 * APIs de autenticação.
 */
import { apiClient } from './client';
import type { UserResponse, Token } from '../../types';

export interface LoginData {
  email?: string;
  username?: string;
  password: string;
}

export interface RegisterData {
  email: string;
  username: string;
  password: string;
}

/**
 * Registra um novo usuário.
 */
export async function register(data: RegisterData): Promise<UserResponse> {
  const response = await apiClient.post<UserResponse>('/auth/register', data);
  return response.data;
}

/**
 * Faz login e retorna tokens.
 */
export async function login(data: LoginData): Promise<Token> {
  const response = await apiClient.post<Token>('/auth/login', data);
  return response.data;
}

/**
 * Faz logout.
 */
export async function logout(): Promise<void> {
  await apiClient.post('/auth/logout');
}

/**
 * Obtém dados do usuário atual.
 */
export async function getCurrentUser(): Promise<UserResponse> {
  const response = await apiClient.get<UserResponse>('/auth/me');
  return response.data;
}

/**
 * Refresh do access token.
 */
export async function refreshToken(refreshToken: string): Promise<{ access_token: string }> {
  const response = await apiClient.post<{ access_token: string }>('/auth/refresh', {
    refresh_token: refreshToken,
  });
  return response.data;
}

