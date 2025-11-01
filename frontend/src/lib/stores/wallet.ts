/**
 * Store de carteira ativa e lista de carteiras Svelte.
 */
import { writable } from 'svelte/store';
import { browser } from '$app/environment';
import type { Wallet } from '../../types';

const STORAGE_KEY_ACTIVE_WALLET = 'finamente_active_wallet';

function createWalletStore() {
  let initialState: Wallet | null = null;

  // Recuperar do localStorage se disponível
  if (browser) {
    const stored = localStorage.getItem(STORAGE_KEY_ACTIVE_WALLET);
    if (stored) {
      initialState = JSON.parse(stored);
    }
  }

  const { subscribe: subscribeActive, set: setActiveWallet } = writable<Wallet | null>(initialState);
  const { subscribe: subscribeList, set: setWallets, update: updateWallets } = writable<Wallet[]>([]);

  return {
    // Active wallet store
    subscribe: subscribeActive,
    subscribeList,

    /**
     * Define a carteira ativa.
     */
    setActive: (wallet: Wallet) => {
      if (browser) {
        localStorage.setItem(STORAGE_KEY_ACTIVE_WALLET, JSON.stringify(wallet));
      }
      setActiveWallet(wallet);
    },

    /**
     * Limpa a carteira ativa.
     */
    clear: () => {
      if (browser) {
        localStorage.removeItem(STORAGE_KEY_ACTIVE_WALLET);
      }
      setActiveWallet(null);
    },

    /**
     * Define a lista de carteiras.
     */
    set: (wallets: Wallet[]) => {
      setWallets(wallets);
    },

    /**
     * Adiciona uma carteira à lista.
     */
    add: (wallet: Wallet) => {
      updateWallets((wallets) => [...wallets, wallet]);
    },

    /**
     * Atualiza uma carteira na lista.
     */
    update: (updatedWallet: Wallet) => {
      updateWallets((wallets) =>
        wallets.map((wallet) => (wallet.id === updatedWallet.id ? updatedWallet : wallet))
      );
    },

    /**
     * Remove uma carteira da lista.
     */
    remove: (walletId: string) => {
      updateWallets((wallets) => wallets.filter((wallet) => wallet.id !== walletId));
    },

    /**
     * Limpa a lista de carteiras.
     */
    clearList: () => {
      setWallets([]);
    },
  };
}

export const walletStore = createWalletStore();

