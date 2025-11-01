/**
 * Store de lembretes (Reminders) Svelte.
 */
import { writable } from 'svelte/store';
import type { Reminder } from '../api/reminders';

function createReminderStore() {
  const { subscribe, set, update } = writable<Reminder[]>([]);

  return {
    subscribe,

    /**
     * Define os lembretes.
     */
    set: (reminders: Reminder[]) => {
      set(reminders);
    },

    /**
     * Adiciona um lembrete à lista.
     */
    add: (reminder: Reminder) => {
      update((reminders) => [...reminders, reminder]);
    },

    /**
     * Atualiza um lembrete na lista.
     */
    update: (updatedReminder: Reminder) => {
      update((reminders) =>
        reminders.map((reminder) =>
          reminder.id === updatedReminder.id ? updatedReminder : reminder
        )
      );
    },

    /**
     * Remove um lembrete da lista.
     */
    remove: (reminderId: string) => {
      update((reminders) =>
        reminders.filter((reminder) => reminder.id !== reminderId)
      );
    },

    /**
     * Limpa a lista de lembretes.
     */
    clear: () => {
      set([]);
    },
  };
}

export const reminderStore = createReminderStore();

