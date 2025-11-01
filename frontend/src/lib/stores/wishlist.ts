/**
 * Store de wishlist Svelte.
 */
import { writable } from 'svelte/store';
import type { WishlistItem } from '../../types';

function createWishlistStore() {
  const { subscribe, set, update } = writable<WishlistItem[]>([]);

  return {
    subscribe,

    /**
     * Define os itens da wishlist.
     */
    set: (items: WishlistItem[]) => {
      set(items);
    },

    /**
     * Adiciona um item à lista.
     */
    add: (item: WishlistItem) => {
      update((items) => [...items, item]);
    },

    /**
     * Atualiza um item na lista.
     */
    update: (updatedItem: WishlistItem) => {
      update((items) =>
        items.map((item) => (item.id === updatedItem.id ? updatedItem : item))
      );
    },

    /**
     * Remove um item da lista.
     */
    remove: (itemId: string) => {
      update((items) => items.filter((item) => item.id !== itemId));
    },

    /**
     * Limpa a lista de itens.
     */
    clear: () => {
      set([]);
    },
  };
}

export const wishlistStore = createWishlistStore();

