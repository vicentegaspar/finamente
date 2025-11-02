/**
 * Store de configurações do usuário.
 */
import { writable, get } from 'svelte/store';
import { browser } from '$app/environment';
import type { UserSettings, UserSettingsUpdate } from '../../types';
import {
  getUserSettings as fetchUserSettings,
  updateUserSettings as updateUserSettingsApi,
} from '../api/users';

const STORAGE_KEY_SETTINGS = 'finamente_user_settings';

interface UserSettingsState {
  settings: UserSettings | null;
  loading: boolean;
  error: string | null;
}

function createUserSettingsStore() {
  // Estado inicial
  let initialState: UserSettingsState = {
    settings: null,
    loading: false,
    error: null,
  };

  // Recuperar do localStorage se disponível
  if (browser) {
    const storedSettings = localStorage.getItem(STORAGE_KEY_SETTINGS);
    if (storedSettings) {
      try {
        initialState.settings = JSON.parse(storedSettings);
      } catch (e) {
        console.error('Erro ao parsear configurações do localStorage:', e);
      }
    }
  }

  const { subscribe, set, update } = writable<UserSettingsState>(initialState);

  return {
    subscribe,

    /**
     * Carrega as configurações do backend.
     */
    loadSettings: async (): Promise<UserSettings | null> => {
      update((state) => ({ ...state, loading: true, error: null }));

      try {
        const settings = await fetchUserSettings();

        if (browser) {
          localStorage.setItem(STORAGE_KEY_SETTINGS, JSON.stringify(settings));
        }

        update((state) => ({
          ...state,
          settings,
          loading: false,
        }));

        return settings;
      } catch (error: any) {
        const errorMessage =
          error?.response?.data?.detail || error?.message || 'Erro ao carregar configurações';

        update((state) => ({
          ...state,
          loading: false,
          error: errorMessage,
        }));

        return null;
      }
    },

    /**
     * Atualiza as configurações no backend e no store.
     */
    updateSettings: async (
      settingsData: UserSettingsUpdate
    ): Promise<UserSettings | null> => {
      update((state) => ({ ...state, loading: true, error: null }));

      try {
        const updatedSettings = await updateUserSettingsApi(settingsData);

        if (browser) {
          localStorage.setItem(
            STORAGE_KEY_SETTINGS,
            JSON.stringify(updatedSettings)
          );
        }

        update((state) => ({
          ...state,
          settings: updatedSettings,
          loading: false,
        }));

        return updatedSettings;
      } catch (error: any) {
        const errorMessage =
          error?.response?.data?.detail || error?.message || 'Erro ao atualizar configurações';

        update((state) => ({
          ...state,
          loading: false,
          error: errorMessage,
        }));

        return null;
      }
    },

    /**
     * Define as configurações diretamente (útil para sincronização).
     */
    setSettings: (settings: UserSettings) => {
      if (browser) {
        localStorage.setItem(STORAGE_KEY_SETTINGS, JSON.stringify(settings));
      }

      update((state) => ({
        ...state,
        settings,
      }));
    },

    /**
     * Retorna as configurações atuais.
     */
    getSettings: (): UserSettings | null => {
      const state = get({ subscribe });
      return state.settings;
    },

    /**
     * Limpa as configurações (útil para logout).
     */
    clearSettings: () => {
      if (browser) {
        localStorage.removeItem(STORAGE_KEY_SETTINGS);
      }

      set({
        settings: null,
        loading: false,
        error: null,
      });
    },
  };
}

export const userSettingsStore = createUserSettingsStore();

