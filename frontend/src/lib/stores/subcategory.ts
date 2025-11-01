/**
 * Store de subcategorias Svelte.
 */
import { writable } from 'svelte/store';
import type { Subcategory } from '../../types';

function createSubcategoryStore() {
  const { subscribe: subscribeList, set: setSubcategories, update: updateSubcategories } = writable<Subcategory[]>([]);

  return {
    // Subcategories list store
    subscribe: subscribeList,

    /**
     * Define a lista de subcategorias.
     */
    set: (subcategories: Subcategory[]) => {
      setSubcategories(subcategories);
    },

    /**
     * Adiciona uma subcategoria à lista.
     */
    add: (subcategory: Subcategory) => {
      updateSubcategories((subcategories) => [...subcategories, subcategory]);
    },

    /**
     * Atualiza uma subcategoria na lista.
     */
    update: (updatedSubcategory: Subcategory) => {
      updateSubcategories((subcategories) =>
        subcategories.map((subcategory) =>
          subcategory.id === updatedSubcategory.id ? updatedSubcategory : subcategory
        )
      );
    },

    /**
     * Remove uma subcategoria da lista.
     */
    remove: (subcategoryId: string) => {
      updateSubcategories((subcategories) =>
        subcategories.filter((subcategory) => subcategory.id !== subcategoryId)
      );
    },

    /**
     * Busca uma subcategoria por ID.
     */
    get: (subcategoryId: string): Subcategory | undefined => {
      let found: Subcategory | undefined;
      updateSubcategories((subcategories) => {
        found = subcategories.find((subcategory) => subcategory.id === subcategoryId);
        return subcategories;
      });
      return found;
    },

    /**
     * Limpa a lista de subcategorias.
     */
    clearList: () => {
      setSubcategories([]);
    },
  };
}

export const subcategoryStore = createSubcategoryStore();

