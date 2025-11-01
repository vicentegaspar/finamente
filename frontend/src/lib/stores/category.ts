/**
 * Store de categorias Svelte.
 */
import { writable } from 'svelte/store';
import type { Category } from '../../types';

function createCategoryStore() {
  const { subscribe: subscribeList, set: setCategories, update: updateCategories } = writable<Category[]>([]);

  return {
    // Categories list store
    subscribe: subscribeList,

    /**
     * Define a lista de categorias.
     */
    set: (categories: Category[]) => {
      setCategories(categories);
    },

    /**
     * Adiciona uma categoria à lista.
     */
    add: (category: Category) => {
      updateCategories((categories) => [...categories, category]);
    },

    /**
     * Atualiza uma categoria na lista.
     */
    update: (updatedCategory: Category) => {
      updateCategories((categories) =>
        categories.map((category) => {
          if (category.id === updatedCategory.id) {
            return updatedCategory;
          }
          // Also update in subcategories if present
          if (category.subcategories) {
            return {
              ...category,
              subcategories: category.subcategories.map((sub) =>
                sub.id === updatedCategory.id ? updatedCategory : sub
              ),
            };
          }
          return category;
        })
      );
    },

    /**
     * Remove uma categoria da lista.
     */
    remove: (categoryId: string) => {
      updateCategories((categories) => {
        // Remove the category and also remove it from subcategories
        return categories
          .filter((category) => category.id !== categoryId)
          .map((category) => {
            if (category.subcategories) {
              return {
                ...category,
                subcategories: category.subcategories.filter((sub) => sub.id !== categoryId),
              };
            }
            return category;
          });
      });
    },

    /**
     * Limpa a lista de categorias.
     */
    clearList: () => {
      setCategories([]);
    },
  };
}

export const categoryStore = createCategoryStore();

