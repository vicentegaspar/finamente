/**
 * API client para lembretes (Reminders).
 */
import { apiClient } from './client';

export interface Reminder {
  id: string;
  user_id: string;
  title: string;
  description?: string;
  reminder_type: 'bill' | 'payment' | 'goal' | 'subscription' | 'debt' | 'custom';
  reminder_date: string;
  reminder_time?: string;
  is_recurring: boolean;
  recurrence_frequency?: 'daily' | 'weekly' | 'monthly' | 'yearly';
  recurrence_interval: number;
  next_reminder_date?: string;
  status: 'pending' | 'completed' | 'dismissed' | 'overdue';
  priority: 'high' | 'medium' | 'low';
  is_active: boolean;
  bill_id?: string;
  subscription_id?: string;
  debt_id?: string;
  savings_goal_id?: string;
  completed_at?: string;
  created_at: string;
  updated_at: string;
}

export interface ReminderCreate {
  title: string;
  description?: string;
  reminder_type?: 'bill' | 'payment' | 'goal' | 'subscription' | 'debt' | 'custom';
  reminder_date: string;
  reminder_time?: string;
  is_recurring?: boolean;
  recurrence_frequency?: 'daily' | 'weekly' | 'monthly' | 'yearly';
  recurrence_interval?: number;
  next_reminder_date?: string;
  status?: 'pending' | 'completed' | 'dismissed' | 'overdue';
  priority?: 'high' | 'medium' | 'low';
  is_active?: boolean;
  bill_id?: string;
  subscription_id?: string;
  debt_id?: string;
  savings_goal_id?: string;
}

export interface ReminderUpdate {
  title?: string;
  description?: string;
  reminder_type?: 'bill' | 'payment' | 'goal' | 'subscription' | 'debt' | 'custom';
  reminder_date?: string;
  reminder_time?: string;
  is_recurring?: boolean;
  recurrence_frequency?: 'daily' | 'weekly' | 'monthly' | 'yearly';
  recurrence_interval?: number;
  next_reminder_date?: string;
  status?: 'pending' | 'completed' | 'dismissed' | 'overdue';
  priority?: 'high' | 'medium' | 'low';
  is_active?: boolean;
  bill_id?: string;
  subscription_id?: string;
  debt_id?: string;
  savings_goal_id?: string;
}

/**
 * Busca todas as lembretes do usuário.
 */
export async function getReminders(params?: {
  status?: string;
  reminder_type?: string;
  priority?: string;
  start_date?: string;
  end_date?: string;
  is_active?: boolean;
  is_recurring?: boolean;
}): Promise<Reminder[]> {
  const response = await apiClient.get<Reminder[]>('/reminders', { params });
  return response.data;
}

/**
 * Busca um lembrete específico por ID.
 */
export async function getReminder(id: string): Promise<Reminder> {
  const response = await apiClient.get<Reminder>(`/reminders/${id}`);
  return response.data;
}

/**
 * Cria um novo lembrete.
 */
export async function createReminder(data: ReminderCreate): Promise<Reminder> {
  const response = await apiClient.post<Reminder>('/reminders', data);
  return response.data;
}

/**
 * Atualiza um lembrete existente.
 */
export async function updateReminder(
  id: string,
  data: ReminderUpdate
): Promise<Reminder> {
  const response = await apiClient.put<Reminder>(`/reminders/${id}`, data);
  return response.data;
}

/**
 * Deleta um lembrete.
 */
export async function deleteReminder(id: string): Promise<void> {
  await apiClient.delete(`/reminders/${id}`);
}

/**
 * Marca um lembrete como completo.
 */
export async function completeReminder(id: string): Promise<Reminder> {
  const response = await apiClient.patch<Reminder>(`/reminders/${id}/complete`);
  return response.data;
}

/**
 * Dispensa um lembrete sem completá-lo.
 */
export async function dismissReminder(id: string): Promise<Reminder> {
  const response = await apiClient.patch<Reminder>(`/reminders/${id}/dismiss`);
  return response.data;
}

/**
 * Busca lembretes nos próximos N dias.
 */
export async function getUpcomingReminders(days: number = 7): Promise<Reminder[]> {
  const response = await apiClient.get<Reminder[]>('/reminders/upcoming/list', {
    params: { days }
  });
  return response.data;
}

/**
 * Busca todos os lembretes vencidos.
 */
export async function getOverdueReminders(): Promise<Reminder[]> {
  const response = await apiClient.get<Reminder[]>('/reminders/overdue/list');
  return response.data;
}

