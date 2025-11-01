/**
 * Store de investimentos Svelte.
 */
import { writable } from 'svelte/store';
import type { Investment } from '../../types';

function createInvestmentStore() {
  const { subscribe, set, update } = writable<Investment[]>([]);

  return {
    subscribe,

    /**
     * Define os investimentos.
     */
    set: (investments: Investment[]) => {
      set(investments);
    },

    /**
     * Adiciona um investimento à lista.
     */
    add: (investment: Investment) => {
      update((investments) => [...investments, investment]);
    },

    /**
     * Atualiza um investimento na lista.
     */
    update: (updatedInvestment: Investment) => {
      update((investments) =>
        investments.map((investment) =>
          investment.id === updatedInvestment.id ? updatedInvestment : investment
        )
      );
    },

    /**
     * Remove um investimento da lista.
     */
    remove: (investmentId: string) => {
      update((investments) => investments.filter((investment) => investment.id !== investmentId));
    },

    /**
     * Limpa a lista de investimentos.
     */
    clear: () => {
      set([]);
    },
  };
}

export const investmentStore = createInvestmentStore();

