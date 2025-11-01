/**
 * Store de orçamentos (Budgets) Svelte.
 */
import { writable } from 'svelte/store';
import type { Budget, BudgetWithSpent } from '../../lib/api/budgets';

function createBudgetStore() {
  const { subscribe, set, update } = writable<Budget[]>([]);

  return {
    subscribe,

    /**
     * Define os orçamentos.
     */
    set: (budgets: Budget[]) => {
      set(budgets);
    },

    /**
     * Adiciona um orçamento à lista.
     */
    add: (budget: Budget) => {
      update((budgets) => [...budgets, budget]);
    },

    /**
     * Atualiza um orçamento na lista.
     */
    update: (updatedBudget: Budget) => {
      update((budgets) =>
        budgets.map((budget) => (budget.id === updatedBudget.id ? updatedBudget : budget))
      );
    },

    /**
     * Remove um orçamento da lista.
     */
    remove: (budgetId: string) => {
      update((budgets) => budgets.filter((budget) => budget.id !== budgetId));
    },

    /**
     * Limpa a lista de orçamentos.
     */
    clear: () => {
      set([]);
    },
  };
}

function createBudgetWithSpentStore() {
  const { subscribe, set, update } = writable<BudgetWithSpent | null>(null);

  return {
    subscribe,

    /**
     * Define o orçamento com valores gastos.
     */
    set: (budget: BudgetWithSpent | null) => {
      set(budget);
    },

    /**
     * Atualiza o orçamento com valores gastos.
     */
    update: (updatedBudget: BudgetWithSpent) => {
      set(updatedBudget);
    },

    /**
     * Limpa o orçamento.
     */
    clear: () => {
      set(null);
    },
  };
}

export const budgetStore = createBudgetStore();
export const budgetWithSpentStore = createBudgetWithSpentStore();

