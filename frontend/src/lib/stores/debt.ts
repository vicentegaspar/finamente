/**
 * Store de dívidas Svelte.
 */
import { writable } from 'svelte/store';
import type { Debt } from '../../types';

function createDebtStore() {
  const { subscribe, set, update } = writable<Debt[]>([]);

  return {
    subscribe,

    /**
     * Define as dívidas.
     */
    set: (debts: Debt[]) => {
      set(debts);
    },

    /**
     * Adiciona uma dívida à lista.
     */
    add: (debt: Debt) => {
      update((debts) => [...debts, debt]);
    },

    /**
     * Atualiza uma dívida na lista.
     */
    update: (updatedDebt: Debt) => {
      update((debts) =>
        debts.map((debt) => (debt.id === updatedDebt.id ? updatedDebt : debt))
      );
    },

    /**
     * Remove uma dívida da lista.
     */
    remove: (debtId: string) => {
      update((debts) => debts.filter((debt) => debt.id !== debtId));
    },

    /**
     * Limpa a lista de dívidas.
     */
    clear: () => {
      set([]);
    },
  };
}

export const debtStore = createDebtStore();

