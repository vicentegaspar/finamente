/**
 * Store de metas de economia Svelte.
 */
import { writable } from 'svelte/store';
import type { SavingsGoal } from '../../types';

function createSavingsStore() {
  const { subscribe, set, update } = writable<SavingsGoal[]>([]);

  return {
    subscribe,

    /**
     * Define as metas de economia.
     */
    set: (goals: SavingsGoal[]) => {
      set(goals);
    },

    /**
     * Adiciona uma meta à lista.
     */
    add: (goal: SavingsGoal) => {
      update((goals) => [...goals, goal]);
    },

    /**
     * Atualiza uma meta na lista.
     */
    update: (updatedGoal: SavingsGoal) => {
      update((goals) =>
        goals.map((goal) => (goal.id === updatedGoal.id ? updatedGoal : goal))
      );
    },

    /**
     * Remove uma meta da lista.
     */
    remove: (goalId: string) => {
      update((goals) => goals.filter((goal) => goal.id !== goalId));
    },

    /**
     * Limpa a lista de metas.
     */
    clear: () => {
      set([]);
    },
  };
}

export const savingsStore = createSavingsStore();

