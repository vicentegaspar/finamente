/**
 * API client para exportação de dados financeiros.
 */
import { apiClient } from './client';

export interface ExportOptions {
  wallet_id?: string;
  start_date?: string;
  end_date?: string;
  transaction_type?: 'income' | 'expense';
  chart_selections?: string[];
  section_selections?: string[];
  section_filters?: Record<string, any>;
  format?: 'pdf' | 'xlsx' | 'csv' | 'google-sheets';
  file_type?: 'transactions' | 'summary' | 'all'; // Para CSV
}

/**
 * Exporta dados como PDF.
 */
export async function exportToPDF(options: ExportOptions): Promise<Blob> {
  const params = new URLSearchParams();
  
  if (options.wallet_id) params.append('wallet_id', options.wallet_id);
  if (options.start_date) params.append('start_date', options.start_date);
  if (options.end_date) params.append('end_date', options.end_date);
  if (options.transaction_type) params.append('transaction_type', options.transaction_type);
  if (options.chart_selections && options.chart_selections.length > 0) {
    params.append('chart_selections', options.chart_selections.join(','));
  }
  if (options.section_selections && options.section_selections.length > 0) {
    params.append('section_selections', options.section_selections.join(','));
  }
  if (options.section_filters && Object.keys(options.section_filters).length > 0) {
    params.append('section_filters', JSON.stringify(options.section_filters));
  }

  const url = `/exports/pdf${params.toString() ? '?' + params.toString() : ''}`;
  const response = await apiClient.post(
    url,
    {},
    { responseType: 'blob' }
  );
  
  return response.data;
}

/**
 * Exporta dados como XLSX.
 */
export async function exportToXLSX(options: ExportOptions): Promise<Blob> {
  const params = new URLSearchParams();
  
  if (options.wallet_id) params.append('wallet_id', options.wallet_id);
  if (options.start_date) params.append('start_date', options.start_date);
  if (options.end_date) params.append('end_date', options.end_date);
  if (options.transaction_type) params.append('transaction_type', options.transaction_type);
  if (options.chart_selections && options.chart_selections.length > 0) {
    params.append('chart_selections', options.chart_selections.join(','));
  }
  if (options.section_selections && options.section_selections.length > 0) {
    params.append('section_selections', options.section_selections.join(','));
  }
  if (options.section_filters && Object.keys(options.section_filters).length > 0) {
    params.append('section_filters', JSON.stringify(options.section_filters));
  }

  const response = await apiClient.get(
    `/exports/xlsx?${params.toString()}`,
    { responseType: 'blob' }
  );
  
  return response.data;
}

/**
 * Exporta dados como CSV.
 */
export async function exportToCSV(options: ExportOptions): Promise<Blob> {
  const params = new URLSearchParams();
  
  if (options.wallet_id) params.append('wallet_id', options.wallet_id);
  if (options.start_date) params.append('start_date', options.start_date);
  if (options.end_date) params.append('end_date', options.end_date);
  if (options.transaction_type) params.append('transaction_type', options.transaction_type);
  if (options.chart_selections && options.chart_selections.length > 0) {
    params.append('chart_selections', options.chart_selections.join(','));
  }
  if (options.section_selections && options.section_selections.length > 0) {
    params.append('section_selections', options.section_selections.join(','));
  }
  if (options.section_filters && Object.keys(options.section_filters).length > 0) {
    params.append('section_filters', JSON.stringify(options.section_filters));
  }
  if (options.file_type) {
    params.append('file_type', options.file_type);
  }

  const response = await apiClient.get(
    `/exports/csv?${params.toString()}`,
    { responseType: 'blob' }
  );
  
  return response.data;
}

/**
 * Exporta dados para Google Sheets (retorna XLSX compatível).
 */
export async function exportToGoogleSheets(options: ExportOptions): Promise<Blob> {
  const params = new URLSearchParams();
  
  if (options.wallet_id) params.append('wallet_id', options.wallet_id);
  if (options.start_date) params.append('start_date', options.start_date);
  if (options.end_date) params.append('end_date', options.end_date);
  if (options.transaction_type) params.append('transaction_type', options.transaction_type);
  if (options.chart_selections && options.chart_selections.length > 0) {
    params.append('chart_selections', options.chart_selections.join(','));
  }
  if (options.section_selections && options.section_selections.length > 0) {
    params.append('section_selections', options.section_selections.join(','));
  }
  if (options.section_filters && Object.keys(options.section_filters).length > 0) {
    params.append('section_filters', JSON.stringify(options.section_filters));
  }

  const response = await apiClient.get(
    `/exports/google-sheets?${params.toString()}`,
    { responseType: 'blob' }
  );
  
  return response.data;
}

/**
 * Helper para baixar um blob como arquivo.
 */
export function downloadBlob(blob: Blob, filename: string): void {
  const url = window.URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  window.URL.revokeObjectURL(url);
}

