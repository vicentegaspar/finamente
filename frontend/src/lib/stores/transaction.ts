/**
 * Store de transações Svelte.
 */
import { writable } from 'svelte/store';
import type { Transaction } from '../../types';

function createTransactionStore() {
  const { subscribe, set, update } = writable<Transaction[]>([]);

  return {
    subscribe,

    /**
     * Define as transações.
     */
    set: (transactions: Transaction[]) => {
      set(transactions);
    },

    /**
     * Adiciona uma transação à lista.
     */
    add: (transaction: Transaction) => {
      update((transactions) => [...transactions, transaction]);
    },

    /**
     * Atualiza uma transação na lista.
     */
    update: (updatedTransaction: Transaction) => {
      update((transactions) =>
        transactions.map((transaction) =>
          transaction.id === updatedTransaction.id
            ? updatedTransaction
            : transaction
        )
      );
    },

    /**
     * Remove uma transação da lista.
     */
    remove: (transactionId: string) => {
      update((transactions) =>
        transactions.filter((transaction) => transaction.id !== transactionId)
      );
    },

    /**
     * Limpa a lista de transações.
     */
    clear: () => {
      set([]);
    },
  };
}

export const transactionStore = createTransactionStore();

