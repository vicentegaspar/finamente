/**
 * Store de autenticação Svelte.
 */
import { writable, get } from 'svelte/store';
import { browser } from '$app/environment';
import type { User } from '../../types';

interface AuthState {
  user: User | null;
  token: string | null;
  refreshToken: string | null;
  isAuthenticated: boolean;
}

const STORAGE_KEY_TOKEN = 'finamente_access_token';
const STORAGE_KEY_REFRESH_TOKEN = 'finamente_refresh_token';
const STORAGE_KEY_USER = 'finamente_user';

function createAuthStore() {
  // Estado inicial
  let initialState: AuthState = {
    user: null,
    token: null,
    refreshToken: null,
    isAuthenticated: false,
  };

  // Recuperar do localStorage se disponível
  if (browser) {
    const storedToken = localStorage.getItem(STORAGE_KEY_TOKEN);
    const storedRefreshToken = localStorage.getItem(STORAGE_KEY_REFRESH_TOKEN);
    const storedUser = localStorage.getItem(STORAGE_KEY_USER);

    if (storedToken && storedUser) {
      initialState = {
        token: storedToken,
        refreshToken: storedRefreshToken,
        user: JSON.parse(storedUser),
        isAuthenticated: true,
      };
    }
  }

  const { subscribe, set, update } = writable<AuthState>(initialState);

  return {
    subscribe,

    /**
     * Define o usuário e tokens após login.
     */
    setAuth: (user: User, token: string, refreshToken: string) => {
      if (browser) {
        localStorage.setItem(STORAGE_KEY_TOKEN, token);
        localStorage.setItem(STORAGE_KEY_REFRESH_TOKEN, refreshToken);
        localStorage.setItem(STORAGE_KEY_USER, JSON.stringify(user));
      }

      set({
        user,
        token,
        refreshToken,
        isAuthenticated: true,
      });
    },

    /**
     * Atualiza apenas o token (após refresh).
     */
    setToken: (token: string) => {
      if (browser) {
        localStorage.setItem(STORAGE_KEY_TOKEN, token);
      }

      update((state) => ({
        ...state,
        token,
      }));
    },

    /**
     * Retorna o token atual.
     */
    getToken: (): string | null => {
      const state = get({ subscribe });
      return state.token;
    },

    /**
     * Retorna o refresh token atual.
     */
    getRefreshToken: (): string | null => {
      const state = get({ subscribe });
      return state.refreshToken;
    },

    /**
     * Atualiza os dados do usuário.
     */
    setUser: (user: User) => {
      if (browser) {
        localStorage.setItem(STORAGE_KEY_USER, JSON.stringify(user));
      }

      update((state) => ({
        ...state,
        user,
      }));
    },

    /**
     * Faz logout e limpa os dados.
     */
    logout: () => {
      if (browser) {
        localStorage.removeItem(STORAGE_KEY_TOKEN);
        localStorage.removeItem(STORAGE_KEY_REFRESH_TOKEN);
        localStorage.removeItem(STORAGE_KEY_USER);
      }

      set({
        user: null,
        token: null,
        refreshToken: null,
        isAuthenticated: false,
      });
    },
  };
}

export const authStore = createAuthStore();

