<!-- Export Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Card, Button, Loading, Input, Select } from '$lib/components/ui';
  import { exportStore, type ChartSelection } from '$lib/stores/export';
  import { walletStore } from '$lib/stores';
  import { getWallets } from '$lib/api/wallets';
  import {
    exportToPDF,
    exportToXLSX,
    exportToCSV,
    exportToGoogleSheets,
    downloadBlob,
    type ExportOptions,
  } from '$lib/api/exports';
  import type { Wallet } from '../../types';

  let wallets = $state<Wallet[]>([]);
  let loading = $state(true);
  let exporting = $state(false);
  let error = $state('');
  let exportState = $state(exportStore);

  $effect(() => {
    exportStore.subscribe((state) => {
      exportState = state;
    });
  });

  $effect(() => {
    walletStore.subscribeList((walletsList) => {
      wallets = walletsList;
    });
  });

  onMount(async () => {
    try {
      loading = true;
      const walletsList = await getWallets();
      walletStore.set(walletsList);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao carregar carteiras';
    } finally {
      loading = false;
    }
  });

  const chartOptions: Array<{ value: ChartSelection; label: string }> = [
    { value: 'top_income_categories', label: 'Top 10 Categorias de Receitas' },
    { value: 'top_expense_categories', label: 'Top 10 Categorias de Despesas' },
    { value: 'top_debt_categories', label: 'Top 10 Tipos de Dívidas' },
    { value: 'transaction_evolution', label: 'Evolução de Transações' },
    { value: 'category_distribution_pie', label: 'Distribuição por Categoria (Pizza)' },
    { value: 'balance_evolution', label: 'Evolução do Saldo' },
  ];

  const formatOptions = [
    { value: 'pdf', label: 'PDF' },
    { value: 'xlsx', label: 'Excel (XLSX)' },
    { value: 'csv', label: 'CSV' },
    { value: 'google-sheets', label: 'Google Sheets' },
  ];

  const fileTypeOptions = [
    { value: 'transactions', label: 'Transações' },
    { value: 'summary', label: 'Resumo' },
    { value: 'all', label: 'Todos' },
  ];

  function toggleChart(chart: ChartSelection) {
    exportStore.toggleChartSelection(chart);
  }

  async function handleExport() {
    try {
      exporting = true;
      error = '';
      
      const options: ExportOptions = exportStore.toExportOptions(exportState);
      
      let blob: Blob;
      let filename: string;
      
      const timestamp = new Date().toISOString().slice(0, 19).replace(/[:-]/g, '').replace('T', '_');
      
      switch (options.format) {
        case 'pdf':
          blob = await exportToPDF(options);
          filename = `extrato_${timestamp}.pdf`;
          break;
        case 'xlsx':
          blob = await exportToXLSX(options);
          filename = `extrato_${timestamp}.xlsx`;
          break;
        case 'csv':
          blob = await exportToCSV(options);
          const fileType = options.file_type || 'transactions';
          filename = `${fileType}_${timestamp}.csv`;
          break;
        case 'google-sheets':
          blob = await exportToGoogleSheets(options);
          filename = `extrato_google_sheets_${timestamp}.xlsx`;
          break;
        default:
          throw new Error('Formato inválido');
      }
      
      downloadBlob(blob, filename);
    } catch (err: any) {
      error = err.response?.data?.detail || err.message || 'Erro ao exportar dados';
      console.error('Export error:', err);
    } finally {
      exporting = false;
    }
  }

  function formatDate(dateString: string): string {
    if (!dateString) return '';
    const date = new Date(dateString);
    return date.toISOString().split('T')[0];
  }

  function getTodayDate(): string {
    return formatDate(new Date().toISOString());
  }

  function getFirstDayOfMonth(): string {
    const now = new Date();
    return formatDate(new Date(now.getFullYear(), now.getMonth(), 1).toISOString());
  }
</script>

<div class="space-y-6">
  <div>
    <h1 class="text-3xl font-bold text-dark-text-primary mb-2">Exportar Dados</h1>
    <p class="text-dark-text-secondary">Exporte seus dados financeiros em diferentes formatos</p>
  </div>

  {#if loading}
    <div class="flex items-center justify-center py-12">
      <Loading size="lg" />
    </div>
  {:else}
    <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
      <!-- Filtros -->
      <div class="lg:col-span-2 space-y-6">
        <Card>
          <h2 class="text-xl font-bold text-dark-text-primary mb-4">Filtros</h2>
          
          <div class="space-y-4">
            <Select
              label="Carteira"
              value={exportState.wallet_id || ''}
              options={[
                { value: '', label: 'Todas as carteiras' },
                ...wallets.map((w) => ({ value: w.id, label: w.name })),
              ]}
              placeholder="Selecione uma carteira"
              onchange={(e) => exportStore.setWalletId(e.target.value || undefined)}
            />

            <div class="grid grid-cols-2 gap-4">
              <div>
                <label class="block text-sm font-medium text-dark-text-secondary mb-1">Data Inicial</label>
                <input
                  type="date"
                  value={exportState.start_date || ''}
                  onchange={(e) => exportStore.setDateRange((e.target as HTMLInputElement).value || undefined, exportState.end_date)}
                  class="w-full px-4 py-2 bg-dark-bg-secondary border border-dark-bg-tertiary rounded-lg text-dark-text-primary focus:outline-none focus:ring-2 focus:ring-dark-accent-blue"
                />
              </div>
              <div>
                <label class="block text-sm font-medium text-dark-text-secondary mb-1">Data Final</label>
                <input
                  type="date"
                  value={exportState.end_date || ''}
                  onchange={(e) => exportStore.setDateRange(exportState.start_date, (e.target as HTMLInputElement).value || undefined)}
                  class="w-full px-4 py-2 bg-dark-bg-secondary border border-dark-bg-tertiary rounded-lg text-dark-text-primary focus:outline-none focus:ring-2 focus:ring-dark-accent-blue"
                />
              </div>
            </div>

            <div class="flex gap-4">
              <Button
                variant="secondary"
                onclick={() => exportStore.setDateRange(getFirstDayOfMonth(), getTodayDate())}
              >
                Este Mês
              </Button>
              <Button
                variant="secondary"
                onclick={() => {
                  const today = new Date();
                  const lastMonth = new Date(today.getFullYear(), today.getMonth() - 1, 1);
                  const lastMonthEnd = new Date(today.getFullYear(), today.getMonth(), 0);
                  exportStore.setDateRange(formatDate(lastMonth.toISOString()), formatDate(lastMonthEnd.toISOString()));
                }}
              >
                Mês Anterior
              </Button>
            </div>

            <Select
              label="Tipo de Transação"
              value={exportState.transaction_type || ''}
              options={[
                { value: '', label: 'Todos' },
                { value: 'income', label: 'Receitas' },
                { value: 'expense', label: 'Despesas' },
              ]}
              placeholder="Selecione o tipo"
              onchange={(e) => exportStore.setTransactionType(e.target.value ? (e.target.value as 'income' | 'expense') : undefined)}
            />
          </div>
        </Card>

        <Card>
          <h2 class="text-xl font-bold text-dark-text-primary mb-4">Gráficos e Visualizações</h2>
          <p class="text-sm text-dark-text-secondary mb-4">
            Selecione quais gráficos e visualizações incluir no relatório:
          </p>
          
          <div class="space-y-3">
            {#each chartOptions as chart}
              <label class="flex items-center gap-3 cursor-pointer">
                <input
                  type="checkbox"
                  checked={exportState.chart_selections.has(chart.value)}
                  onchange={() => toggleChart(chart.value)}
                  class="w-5 h-5 text-dark-accent-blue border-dark-bg-tertiary rounded focus:ring-dark-accent-blue"
                />
                <span class="text-dark-text-primary">{chart.label}</span>
              </label>
            {/each}
          </div>
        </Card>
      </div>

      <!-- Configurações de Exportação -->
      <div class="space-y-6">
        <Card>
          <h2 class="text-xl font-bold text-dark-text-primary mb-4">Configurações</h2>
          
          <div class="space-y-4">
            <Select
              label="Formato de Exportação"
              value={exportState.format}
              options={formatOptions}
              onchange={(e) => exportStore.setFormat(e.target.value as 'pdf' | 'xlsx' | 'csv' | 'google-sheets')}
            />

            {#if exportState.format === 'csv'}
              <Select
                label="Tipo de Arquivo"
                value={exportState.file_type || 'transactions'}
                options={fileTypeOptions}
                onchange={(e) => exportStore.setFileType(e.target.value as 'transactions' | 'summary' | 'all')}
              />
            {/if}
          </div>
        </Card>

        <Card>
          <h2 class="text-xl font-bold text-dark-text-primary mb-4">Preview</h2>
          
          <div class="space-y-2 text-sm text-dark-text-secondary">
            <p>
              <strong>Período:</strong> {exportState.start_date || 'Início'} a{' '}
              {exportState.end_date || 'Hoje'}
            </p>
            <p>
              <strong>Carteira:</strong>{' '}
              {exportState.wallet_id
                ? wallets.find((w) => w.id === exportState.wallet_id)?.name || 'Todas'
                : 'Todas'}
            </p>
            <p>
              <strong>Gráficos selecionados:</strong>{' '}
              {exportState.chart_selections.size}
            </p>
            <p>
              <strong>Formato:</strong> {exportState.format.toUpperCase()}
            </p>
          </div>
        </Card>

        {#if error}
          <Card>
            <p class="text-dark-accent-red">{error}</p>
          </Card>
        {/if}

        <Button
          variant="primary"
          onclick={handleExport}
          disabled={exporting}
          class="w-full"
        >
          {#if exporting}
            <span class="flex items-center gap-2">
              <Loading size="sm" />
              Exportando...
            </span>
          {:else}
            Exportar
          {/if}
        </Button>
      </div>
    </div>
  {/if}
</div>

