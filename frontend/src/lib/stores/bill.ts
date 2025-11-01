/**
 * Store de contas a pagar (Bills) Svelte.
 */
import { writable } from 'svelte/store';
import type { Bill } from '../../types';

function createBillStore() {
  const { subscribe, set, update } = writable<Bill[]>([]);

  return {
    subscribe,

    /**
     * Define as contas.
     */
    set: (bills: Bill[]) => {
      set(bills);
    },

    /**
     * Adiciona uma conta à lista.
     */
    add: (bill: Bill) => {
      update((bills) => [...bills, bill]);
    },

    /**
     * Atualiza uma conta na lista.
     */
    update: (updatedBill: Bill) => {
      update((bills) =>
        bills.map((bill) => (bill.id === updatedBill.id ? updatedBill : bill))
      );
    },

    /**
     * Remove uma conta da lista.
     */
    remove: (billId: string) => {
      update((bills) => bills.filter((bill) => bill.id !== billId));
    },

    /**
     * Limpa a lista de contas.
     */
    clear: () => {
      set([]);
    },
  };
}

export const billStore = createBillStore();

