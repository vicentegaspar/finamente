/**
 * Store de tema (light/dark).
 */
import { writable } from 'svelte/store';
import { browser } from '$app/environment';

export type Theme = 'light' | 'dark';

const STORAGE_KEY_THEME = 'finamente_theme';

function getInitialTheme(): Theme {
  if (!browser) return 'dark';
  
  // Verifica se há preferência salva
  const savedTheme = localStorage.getItem(STORAGE_KEY_THEME) as Theme;
  if (savedTheme === 'light' || savedTheme === 'dark') {
    return savedTheme;
  }
  
  // Verifica preferência do sistema
  if (window.matchMedia && window.matchMedia('(prefers-color-scheme: light)').matches) {
    return 'light';
  }
  
  return 'dark';
}

function createThemeStore() {
  const initialTheme = getInitialTheme();
  const { subscribe, set, update } = writable<Theme>(initialTheme);

  // Aplica o tema no documento
  if (browser) {
    const root = document.documentElement;
    if (initialTheme === 'dark') {
      root.classList.add('dark');
    } else {
      root.classList.remove('dark');
    }
  }

  return {
    subscribe,
    
    /**
     * Define o tema e persiste no localStorage.
     */
    setTheme: (theme: Theme) => {
      if (browser) {
        localStorage.setItem(STORAGE_KEY_THEME, theme);
        const root = document.documentElement;
        if (theme === 'dark') {
          root.classList.add('dark');
        } else {
          root.classList.remove('dark');
        }
      }
      set(theme);
    },
    
    /**
     * Alterna entre light e dark.
     */
    toggle: () => {
      update((currentTheme) => {
        const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
        if (browser) {
          localStorage.setItem(STORAGE_KEY_THEME, newTheme);
          const root = document.documentElement;
          if (newTheme === 'dark') {
            root.classList.add('dark');
          } else {
            root.classList.remove('dark');
          }
        }
        return newTheme;
      });
    },
  };
}

export const themeStore = createThemeStore();

