/**
 * Store de transações recorrentes Svelte.
 */
import { writable } from 'svelte/store';
import type { RecurringTransaction } from '../../types';

function createRecurringTransactionStore() {
  const { subscribe, set, update } = writable<RecurringTransaction[]>([]);

  return {
    subscribe,

    /**
     * Define as transações recorrentes.
     */
    set: (recurringTransactions: RecurringTransaction[]) => {
      set(recurringTransactions);
    },

    /**
     * Adiciona uma transação recorrente à lista.
     */
    add: (recurringTransaction: RecurringTransaction) => {
      update((recurringTransactions) => [...recurringTransactions, recurringTransaction]);
    },

    /**
     * Atualiza uma transação recorrente na lista.
     */
    update: (updatedRecurringTransaction: RecurringTransaction) => {
      update((recurringTransactions) =>
        recurringTransactions.map((recurringTransaction) =>
          recurringTransaction.id === updatedRecurringTransaction.id
            ? updatedRecurringTransaction
            : recurringTransaction
        )
      );
    },

    /**
     * Remove uma transação recorrente da lista.
     */
    remove: (recurringTransactionId: string) => {
      update((recurringTransactions) =>
        recurringTransactions.filter(
          (recurringTransaction) => recurringTransaction.id !== recurringTransactionId
        )
      );
    },

    /**
     * Limpa a lista de transações recorrentes.
     */
    clear: () => {
      set([]);
    },
  };
}

export const recurringTransactionStore = createRecurringTransactionStore();

