/**
 * API client para eventos do calendário financeiro.
 */
import { apiClient } from './client';
import type { CalendarEvent, CalendarEventResponse } from '../../types';

export interface CalendarEventCreate {
  title: string;
  description?: string;
  event_date: string;
  event_type: 'transaction' | 'debt' | 'credit_card' | 'wishlist' | 'custom';
  related_entity_type?: string;
  related_entity_id?: string;
  is_reminder?: boolean;
  reminder_days_before?: number;
  reminder_sent?: boolean;
  status?: 'upcoming' | 'completed' | 'cancelled';
  color?: string;
}

export interface CalendarEventUpdate {
  title?: string;
  description?: string;
  event_date?: string;
  event_type?: 'transaction' | 'debt' | 'credit_card' | 'wishlist' | 'custom';
  related_entity_type?: string;
  related_entity_id?: string;
  is_reminder?: boolean;
  reminder_days_before?: number;
  reminder_sent?: boolean;
  status?: 'upcoming' | 'completed' | 'cancelled';
  color?: string;
}

export interface CalendarEventFilters {
  start_date?: string;
  end_date?: string;
  event_type?: 'transaction' | 'debt' | 'credit_card' | 'wishlist' | 'custom';
  status?: 'upcoming' | 'completed' | 'cancelled';
  is_reminder?: boolean;
}

export interface CalendarAggregatedResponse {
  [date: string]: CalendarEventResponse[];
}

/**
 * Busca todos os eventos do calendário do usuário com filtros opcionais.
 */
export async function getCalendarEvents(
  filters?: CalendarEventFilters
): Promise<CalendarEvent[]> {
  const response = await apiClient.get<CalendarEventResponse[]>('/calendar/events', {
    params: filters,
  });
  return response.data;
}

/**
 * Busca eventos agregados por data.
 */
export async function getAggregatedEvents(
  filters?: CalendarEventFilters
): Promise<CalendarAggregatedResponse> {
  const response = await apiClient.get<CalendarAggregatedResponse>(
    '/calendar/aggregated',
    {
      params: filters,
    }
  );
  return response.data;
}

/**
 * Busca eventos dos próximos N dias.
 */
export async function getUpcomingEvents(
  days: number = 7,
  event_type?: 'transaction' | 'debt' | 'credit_card' | 'wishlist' | 'custom'
): Promise<CalendarEvent[]> {
  const response = await apiClient.get<CalendarEventResponse[]>('/calendar/upcoming', {
    params: { days, event_type },
  });
  return response.data;
}

/**
 * Busca um evento específico por ID.
 */
export async function getCalendarEvent(id: string): Promise<CalendarEvent> {
  const response = await apiClient.get<CalendarEventResponse>(`/calendar/events/${id}`);
  return response.data;
}

/**
 * Cria um novo evento customizado no calendário.
 */
export async function createCalendarEvent(
  data: CalendarEventCreate
): Promise<CalendarEvent> {
  const response = await apiClient.post<CalendarEventResponse>(
    '/calendar/events',
    data
  );
  return response.data;
}

/**
 * Atualiza um evento existente.
 */
export async function updateCalendarEvent(
  id: string,
  data: CalendarEventUpdate
): Promise<CalendarEvent> {
  const response = await apiClient.put<CalendarEventResponse>(
    `/calendar/events/${id}`,
    data
  );
  return response.data;
}

/**
 * Deleta um evento.
 */
export async function deleteCalendarEvent(id: string): Promise<void> {
  await apiClient.delete(`/calendar/events/${id}`);
}

/**
 * Sincroniza eventos do calendário a partir de transações, dívidas, cartões de crédito e wishlist.
 */
export async function syncCalendarEvents(
  start_date?: string,
  end_date?: string
): Promise<{ message: string; events_created: number }> {
  const response = await apiClient.post<{ message: string; events_created: number }>(
    '/calendar/sync',
    null,
    {
      params: start_date || end_date ? { start_date, end_date } : undefined,
    }
  );
  return response.data;
}

