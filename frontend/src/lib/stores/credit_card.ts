/**
 * Store de cartões de crédito Svelte.
 */
import { writable } from 'svelte/store';
import type { CreditCard } from '../../types';

function createCreditCardStore() {
  const { subscribe, set, update } = writable<CreditCard[]>([]);

  return {
    subscribe,

    /**
     * Define os cartões de crédito.
     */
    set: (cards: CreditCard[]) => {
      set(cards);
    },

    /**
     * Adiciona um cartão à lista.
     */
    add: (card: CreditCard) => {
      update((cards) => [...cards, card]);
    },

    /**
     * Atualiza um cartão na lista.
     */
    update: (updatedCard: CreditCard) => {
      update((cards) =>
        cards.map((card) => (card.id === updatedCard.id ? updatedCard : card))
      );
    },

    /**
     * Remove um cartão da lista.
     */
    remove: (cardId: string) => {
      update((cards) => cards.filter((card) => card.id !== cardId));
    },

    /**
     * Limpa a lista de cartões.
     */
    clear: () => {
      set([]);
    },
  };
}

export const creditCardStore = createCreditCardStore();

