/**
 * Store de eventos do calendário Svelte.
 */
import { writable } from 'svelte/store';
import type { CalendarEvent } from '../../types';

function createCalendarStore() {
  const { subscribe, set, update } = writable<CalendarEvent[]>([]);

  return {
    subscribe,

    /**
     * Define os eventos do calendário.
     */
    set: (events: CalendarEvent[]) => {
      set(events);
    },

    /**
     * Adiciona um evento à lista.
     */
    add: (event: CalendarEvent) => {
      update((events) => [...events, event]);
    },

    /**
     * Atualiza um evento na lista.
     */
    update: (updatedEvent: CalendarEvent) => {
      update((events) =>
        events.map((event) =>
          event.id === updatedEvent.id ? updatedEvent : event
        )
      );
    },

    /**
     * Remove um evento da lista.
     */
    remove: (eventId: string) => {
      update((events) =>
        events.filter((event) => event.id !== eventId)
      );
    },

    /**
     * Limpa a lista de eventos.
     */
    clear: () => {
      set([]);
    },
  };
}

export const calendarStore = createCalendarStore();

