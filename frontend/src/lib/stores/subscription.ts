/**
 * Store de assinaturas (Subscriptions) Svelte.
 */
import { writable } from 'svelte/store';
import type { Subscription } from '../../types';

function createSubscriptionStore() {
  const { subscribe, set, update } = writable<Subscription[]>([]);

  return {
    subscribe,

    /**
     * Define as assinaturas.
     */
    set: (subscriptions: Subscription[]) => {
      set(subscriptions);
    },

    /**
     * Adiciona uma assinatura à lista.
     */
    add: (subscription: Subscription) => {
      update((subscriptions) => [...subscriptions, subscription]);
    },

    /**
     * Atualiza uma assinatura na lista.
     */
    update: (updatedSubscription: Subscription) => {
      update((subscriptions) =>
        subscriptions.map((subscription) =>
          subscription.id === updatedSubscription.id ? updatedSubscription : subscription
        )
      );
    },

    /**
     * Remove uma assinatura da lista.
     */
    remove: (subscriptionId: string) => {
      update((subscriptions) =>
        subscriptions.filter((subscription) => subscription.id !== subscriptionId)
      );
    },

    /**
     * Limpa a lista de assinaturas.
     */
    clear: () => {
      set([]);
    },
  };
}

export const subscriptionStore = createSubscriptionStore();

