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

export interface ExportState {
  wallet_id?: string;
  start_date?: string;
  end_date?: string;
  transaction_type?: 'income' | 'expense';
  chart_selections: Set<ChartSelection>;
  format: 'pdf' | 'xlsx' | 'csv' | 'google-sheets';
  file_type?: 'transactions' | 'summary' | 'all';
}

function createExportStore() {
  const initialState: ExportState = {
    chart_selections: new Set(),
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
        format: state.format,
        file_type: state.file_type,
      };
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

