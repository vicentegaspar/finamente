/**
 * Store de fontes de renda Svelte.
 */
import { writable } from 'svelte/store';
import type { IncomeSource } from '../../types';

function createIncomeSourceStore() {
  const { subscribe, set, update } = writable<IncomeSource[]>([]);

  return {
    subscribe,

    /**
     * Define as fontes de renda.
     */
    set: (sources: IncomeSource[]) => {
      set(sources);
    },

    /**
     * Adiciona uma fonte de renda à lista.
     */
    add: (source: IncomeSource) => {
      update((sources) => [...sources, source]);
    },

    /**
     * Atualiza uma fonte de renda na lista.
     */
    update: (updatedSource: IncomeSource) => {
      update((sources) =>
        sources.map((source) => (source.id === updatedSource.id ? updatedSource : source))
      );
    },

    /**
     * Remove uma fonte de renda da lista.
     */
    remove: (sourceId: string) => {
      update((sources) => sources.filter((source) => source.id !== sourceId));
    },

    /**
     * Limpa a lista de fontes de renda.
     */
    clear: () => {
      set([]);
    },
  };
}

export const incomeSourceStore = createIncomeSourceStore();

