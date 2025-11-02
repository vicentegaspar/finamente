/**
 * Store de exportação Svelte.
 */
import { writable } from 'svelte/store';
import type { ExportOptions } from '../api/exports';

export type ChartSelection =
  | 'top_income_categories'
  | 'top_expense_categories'
  | 'top_debt_categories'
  | 'transaction_evolution'
  | 'category_distribution_pie'
  | 'balance_evolution';

export type SectionType =
  | 'summary'
  | 'transactions'
  | 'debts'
  | 'credit_cards'
  | 'investments'
  | 'savings'
  | 'budgets'
  | 'bills'
  | 'loans'
  | 'subscriptions'
  | 'income_sources'
  | 'recurring_transactions'
  | 'wishlist'
  | 'calendar_events'
  | 'reminders'
  | 'charts';

export interface SectionFilters {
  start_date?: string;
  end_date?: string;
  status?: string[];
  type?: string[];
  category?: string[];
  wallet_id?: string[];
  min_amount?: number;
  max_amount?: number;
  description_search?: string;
  debt_type?: string[];
  creditor_search?: string;
  min_balance?: number;
  max_balance?: number;
  min_interest_rate?: number;
  max_interest_rate?: number;
  brand?: string[];
  min_limit?: number;
  max_limit?: number;
  utilization_min?: number;
  utilization_max?: number;
  investment_type?: string[];
  broker_search?: string;
  currency?: string[];
  min_value?: number;
  max_value?: number;
  priority?: string[];
  min_target_amount?: number;
  max_target_amount?: number;
  min_current_amount?: number;
  max_current_amount?: number;
  progress_min?: number;
  progress_max?: number;
  period?: string[];
  spent_min?: number;
  spent_max?: number;
  bill_type?: string[];
  loan_type?: string[];
  loan_direction?: string;
  subscription_type?: string[];
  billing_frequency?: string[];
  min_cost?: number;
  max_cost?: number;
  income_source_type?: string[];
  payment_frequency?: string[];
  frequency?: string[];
  transaction_type?: string;
  min_price?: number;
  max_price?: number;
  event_type?: string[];
  reminder_type?: string[];
  [key: string]: any; // Allow additional filters
}

export interface ExportState {
  wallet_id?: string;
  start_date?: string;
  end_date?: string;
  transaction_type?: 'income' | 'expense';
  chart_selections: Set<ChartSelection>;
  section_selections: Set<SectionType>;
  section_filters: Record<string, SectionFilters>; // Use Record instead of Map for reactivity
  format: 'pdf' | 'xlsx' | 'csv' | 'google-sheets';
  file_type?: 'transactions' | 'summary' | 'all';
}

function createExportStore() {
  const initialState: ExportState = {
    chart_selections: new Set(),
    section_selections: new Set(['summary', 'transactions', 'charts']), // Default selections
    section_filters: {}, // Use object instead of Map for reactivity
    format: 'pdf',
    file_type: 'transactions',
  };

  const { subscribe, set, update } = writable<ExportState>(initialState);

  return {
    subscribe,
    set,

    /**
     * Define o ID da carteira.
     */
    setWalletId: (wallet_id: string | undefined) => {
      update((state) => ({ ...state, wallet_id }));
    },

    /**
     * Define as datas.
     */
    setDateRange: (start_date?: string, end_date?: string) => {
      update((state) => ({ ...state, start_date, end_date }));
    },

    /**
     * Define o tipo de transação.
     */
    setTransactionType: (transaction_type?: 'income' | 'expense') => {
      update((state) => ({ ...state, transaction_type }));
    },

    /**
     * Adiciona ou remove uma seleção de gráfico.
     */
    toggleChartSelection: (chart: ChartSelection) => {
      update((state) => {
        const newSelections = new Set(state.chart_selections);
        if (newSelections.has(chart)) {
          newSelections.delete(chart);
        } else {
          newSelections.add(chart);
        }
        return { ...state, chart_selections: newSelections };
      });
    },

    /**
     * Define todas as seleções de gráfico.
     */
    setChartSelections: (charts: ChartSelection[]) => {
      update((state) => ({
        ...state,
        chart_selections: new Set(charts),
      }));
    },

    /**
     * Define o formato de exportação.
     */
    setFormat: (format: 'pdf' | 'xlsx' | 'csv' | 'google-sheets') => {
      update((state) => ({ ...state, format }));
    },

    /**
     * Define o tipo de arquivo (para CSV).
     */
    setFileType: (file_type?: 'transactions' | 'summary' | 'all') => {
      update((state) => ({ ...state, file_type }));
    },

    /**
     * Converte o estado para ExportOptions.
     */
    toExportOptions: (state: ExportState): ExportOptions => {
      return {
        wallet_id: state.wallet_id,
        start_date: state.start_date,
        end_date: state.end_date,
        transaction_type: state.transaction_type,
        chart_selections: Array.from(state.chart_selections),
        section_selections: Array.from(state.section_selections),
        section_filters: state.section_filters, // Already a Record
        format: state.format,
        file_type: state.file_type,
      };
    },

    /**
     * Adiciona ou remove uma seção da seleção.
     */
    toggleSection: (section: SectionType) => {
      update((state) => {
        const newSelections = new Set(state.section_selections);
        if (newSelections.has(section)) {
          newSelections.delete(section);
          // Clear filters for deselected section
          const newFilters = { ...state.section_filters };
          delete newFilters[section];
          return { ...state, section_selections: newSelections, section_filters: newFilters };
        } else {
          newSelections.add(section);
          return { ...state, section_selections: newSelections };
        }
      });
    },

    /**
     * Define os filtros de uma seção.
     */
    setSectionFilters: (section: SectionType, filters: SectionFilters) => {
      update((state) => {
        const newFilters = { ...state.section_filters };
        newFilters[section] = filters;
        return { ...state, section_filters: newFilters };
      });
    },


    /**
     * Limpa os filtros de uma seção.
     */
    clearSectionFilters: (section: SectionType) => {
      update((state) => {
        const newFilters = { ...state.section_filters };
        delete newFilters[section];
        return { ...state, section_filters: newFilters };
      });
    },

    /**
     * Seleciona todas as seções.
     */
    selectAllSections: () => {
      update((state) => ({
        ...state,
        section_selections: new Set([
          'summary', 'transactions', 'debts', 'credit_cards', 'investments',
          'savings', 'budgets', 'bills', 'loans', 'subscriptions',
          'income_sources', 'recurring_transactions', 'wishlist',
          'calendar_events', 'reminders', 'charts'
        ] as SectionType[]),
      }));
    },

    /**
     * Deseleciona todas as seções.
     */
    deselectAllSections: () => {
      update((state) => ({
        ...state,
        section_selections: new Set(),
        section_filters: {},
      }));
    },

    /**
     * Limpa o estado.
     */
    reset: () => {
      set(initialState);
    },
  };
}

export const exportStore = createExportStore();

