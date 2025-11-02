/**
 * API client para usuários e configurações.
 */
import { apiClient } from './client';
import type {
  UserSettings,
  UserSettingsUpdate,
  ProfileUpdate,
  PasswordChange,
  User,
} from '../../types';

/**
 * Busca as configurações do usuário autenticado.
 */
export async function getUserSettings(): Promise<UserSettings> {
  const response = await apiClient.get<UserSettings>('/users/me/settings');
  return response.data;
}

/**
 * Atualiza as configurações do usuário autenticado.
 */
export async function updateUserSettings(
  data: UserSettingsUpdate
): Promise<UserSettings> {
  const response = await apiClient.put<UserSettings>(
    '/users/me/settings',
    data
  );
  return response.data;
}

/**
 * Atualiza o perfil do usuário autenticado (email e/ou username).
 */
export async function updateProfile(data: ProfileUpdate): Promise<User> {
  const response = await apiClient.put<User>('/users/me/profile', data);
  return response.data;
}

/**
 * Altera a senha do usuário autenticado.
 */
export async function changePassword(data: PasswordChange): Promise<void> {
  await apiClient.put('/users/me/password', data);
}

