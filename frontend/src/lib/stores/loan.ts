/**
 * Store de empréstimos Svelte.
 */
import { writable } from 'svelte/store';
import type { Loan } from '../../types';

function createLoanStore() {
  const { subscribe, set, update } = writable<Loan[]>([]);

  return {
    subscribe,

    /**
     * Define os empréstimos.
     */
    set: (loans: Loan[]) => {
      set(loans);
    },

    /**
     * Adiciona um empréstimo à lista.
     */
    add: (loan: Loan) => {
      update((loans) => [...loans, loan]);
    },

    /**
     * Atualiza um empréstimo na lista.
     */
    update: (updatedLoan: Loan) => {
      update((loans) =>
        loans.map((loan) => (loan.id === updatedLoan.id ? updatedLoan : loan))
      );
    },

    /**
     * Remove um empréstimo da lista.
     */
    remove: (loanId: string) => {
      update((loans) => loans.filter((loan) => loan.id !== loanId));
    },

    /**
     * Limpa a lista de empréstimos.
     */
    clear: () => {
      set([]);
    },
  };
}

export const loanStore = createLoanStore();

