<!-- Export Page with Advanced Section Filtering -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Card, Button, Loading, Input, Select } from '$lib/components/ui';
  import { exportStore, type ChartSelection, type SectionType, type SectionFilters } from '$lib/stores/export';
  import { walletStore } from '$lib/stores';
  import { getWallets } from '$lib/api/wallets';
  import { getCategories } from '$lib/api/categories';
  import type { Category } from '../../types';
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
  let categories = $state<Category[]>([]);
  let loading = $state(true);
  let exporting = $state(false);
  let error = $state('');
  let exportState = $state(exportStore);
  let expandedSections = $state<Set<string>>(new Set());
  let expandedFilters = $state<Set<string>>(new Set());

  $effect(() => {
    const unsubscribe = exportStore.subscribe((state) => {
      exportState = state;
    });
    return () => unsubscribe();
  });

  $effect(() => {
    const unsubscribe = walletStore.subscribeList((walletsList) => {
      wallets = walletsList;
    });
    return () => unsubscribe();
  });

  onMount(async () => {
    try {
      loading = true;
      const [walletsList, categoriesList] = await Promise.all([
        getWallets(),
        getCategories('both', true)
      ]);
      walletStore.set(walletsList);
      categories = categoriesList;
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao carregar dados';
    } finally {
      loading = false;
    }
  });

  // Section definitions grouped by category
  const sectionGroups = [
    {
      name: 'Visão Geral Financeira',
      sections: [
        { id: 'summary', label: 'Resumo Financeiro', icon: '📊' },
        { id: 'charts', label: 'Gráficos e Análises', icon: '📈' },
      ],
    },
    {
      name: 'Transações',
      sections: [
        { id: 'transactions', label: 'Transações', icon: '💳' },
        { id: 'recurring_transactions', label: 'Transações Recorrentes', icon: '🔄' },
      ],
    },
    {
      name: 'Passivos',
      sections: [
        { id: 'debts', label: 'Dívidas', icon: '📉' },
        { id: 'credit_cards', label: 'Cartões de Crédito', icon: '💳' },
        { id: 'loans', label: 'Empréstimos', icon: '🏦' },
        { id: 'bills', label: 'Contas a Pagar', icon: '📄' },
        { id: 'subscriptions', label: 'Assinaturas', icon: '📺' },
      ],
    },
    {
      name: 'Ativos',
      sections: [
        { id: 'investments', label: 'Investimentos', icon: '📈' },
        { id: 'savings', label: 'Metas de Poupança', icon: '💰' },
      ],
    },
    {
      name: 'Planejamento',
      sections: [
        { id: 'budgets', label: 'Orçamentos', icon: '📋' },
        { id: 'income_sources', label: 'Fontes de Renda', icon: '💵' },
        { id: 'wishlist', label: 'Lista de Desejos', icon: '🎁' },
      ],
    },
    {
      name: 'Calendário e Lembretes',
      sections: [
        { id: 'calendar_events', label: 'Eventos do Calendário', icon: '📅' },
        { id: 'reminders', label: 'Lembretes', icon: '⏰' },
      ],
    },
  ];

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

  // Status options for various sections
  const statusOptions = (section: string) => {
    const statusMap: Record<string, string[]> = {
      transactions: ['pending', 'paid', 'cancelled'],
      debts: ['active', 'paid', 'overdue'],
      credit_cards: ['active', 'inactive'],
      investments: ['active', 'cancelled'],
      savings: ['in_progress', 'completed', 'cancelled'],
      budgets: ['active', 'completed', 'cancelled'],
      bills: ['pending', 'paid', 'overdue'],
      loans: ['active', 'paid', 'cancelled'],
      subscriptions: ['active', 'cancelled', 'expired'],
      income_sources: ['active', 'inactive', 'cancelled'],
      recurring_transactions: ['active', 'paused', 'cancelled'],
      wishlist: ['pending', 'purchased', 'cancelled'],
      calendar_events: ['scheduled', 'completed', 'cancelled'],
      reminders: ['pending', 'completed', 'cancelled'],
    };
    return statusMap[section] || [];
  };

  function toggleSection(section: SectionType) {
    exportStore.toggleSection(section);
    if (!exportState.section_selections.has(section)) {
      expandedFilters.delete(section);
    } else {
      expandedFilters.add(section);
    }
  }

  function toggleSectionExpand(groupName: string) {
    if (expandedSections.has(groupName)) {
      expandedSections.delete(groupName);
    } else {
      expandedSections.add(groupName);
    }
  }

  function toggleFilterExpand(section: string) {
    if (expandedFilters.has(section)) {
      expandedFilters.delete(section);
    } else {
      expandedFilters.add(section);
    }
  }

  function getSectionFilters(section: SectionType): SectionFilters {
    return exportState.section_filters[section] || {};
  }

  function updateSectionFilter(section: SectionType, key: string, value: any) {
    const currentFilters = getSectionFilters(section);
    const newFilters = { ...currentFilters, [key]: value };
    exportStore.setSectionFilters(section, newFilters);
  }

  function updateSectionFilterArray(section: SectionType, key: string, value: string, checked: boolean) {
    const currentFilters = getSectionFilters(section);
    const currentArray = (currentFilters[key] as string[]) || [];
    let newArray: string[];
    if (checked) {
      newArray = [...currentArray, value];
    } else {
      newArray = currentArray.filter((v) => v !== value);
    }
    const newFilters = { ...currentFilters, [key]: newArray };
    exportStore.setSectionFilters(section, newFilters);
  }

  function clearSectionFilters(section: SectionType) {
    exportStore.clearSectionFilters(section);
  }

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

  function applyCommonFilters() {
    // Apply common date range to all selected sections
    exportState.section_selections.forEach((section) => {
      const filters = getSectionFilters(section);
      const newFilters = {
        ...filters,
        start_date: exportState.start_date,
        end_date: exportState.end_date,
      };
      exportStore.setSectionFilters(section, newFilters);
    });
  }

  function getFilterSummary(section: SectionType): string {
    const filters = getSectionFilters(section);
    const activeFilters: string[] = [];
    if (filters.start_date) activeFilters.push(`De: ${filters.start_date}`);
    if (filters.end_date) activeFilters.push(`Até: ${filters.end_date}`);
    if (filters.status && filters.status.length > 0) activeFilters.push(`Status: ${filters.status.length}`);
    if (filters.type && filters.type.length > 0) activeFilters.push(`Tipos: ${filters.type.length}`);
    if (filters.min_amount || filters.max_amount) activeFilters.push('Faixa de valores');
    return activeFilters.length > 0 ? activeFilters.join(', ') : 'Sem filtros';
  }
</script>

<div class="space-y-6">
  <div>
    <h1 class="text-3xl font-bold text-dark-text-primary mb-2">Exportar Dados Financeiros</h1>
    <p class="text-dark-text-secondary">Selecione seções e configure filtros avançados para personalizar seu relatório</p>
  </div>

  {#if loading}
    <div class="flex items-center justify-center py-12">
      <Loading size="lg" />
    </div>
  {:else}
    <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
      <!-- Seções e Filtros -->
      <div class="lg:col-span-2 space-y-6">
        <!-- Quick Actions -->
        <Card>
          <div class="flex gap-4 mb-4">
            <Button
              variant="secondary"
              onclick={() => exportStore.selectAllSections()}
              class="flex-1"
            >
              Selecionar Todas
            </Button>
            <Button
              variant="secondary"
              onclick={() => exportStore.deselectAllSections()}
              class="flex-1"
            >
              Desmarcar Todas
            </Button>
            <Button
              variant="secondary"
              onclick={applyCommonFilters}
              class="flex-1"
            >
              Aplicar Filtros Comuns
            </Button>
          </div>
        </Card>

        <!-- Filtros Básicos -->
        <Card>
          <h2 class="text-xl font-bold text-dark-text-primary mb-4">Filtros Básicos</h2>
          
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

            <div class="flex gap-4 flex-wrap">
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
              <Button
                variant="secondary"
                onclick={() => exportStore.setDateRange(undefined, undefined)}
              >
                Todo o Período
              </Button>
            </div>
          </div>
        </Card>

        <!-- Section Selection -->
        {#each sectionGroups as group}
          <Card>
            <button
              onclick={() => toggleSectionExpand(group.name)}
              class="w-full flex items-center justify-between text-left mb-4"
            >
              <h2 class="text-xl font-bold text-dark-text-primary">{group.name}</h2>
              <span class="text-dark-text-secondary">
                {expandedSections.has(group.name) ? '▼' : '▶'}
              </span>
            </button>

            {#if expandedSections.has(group.name)}
              <div class="space-y-4">
                {#each group.sections as section}
                  {@const sectionId = section.id as SectionType}
                  {@const isSelected = exportState.section_selections.has(sectionId)}
                  {@const filtersExpanded = expandedFilters.has(sectionId)}
                  
                  <div class="border border-dark-bg-tertiary rounded-lg p-4">
                    <div class="flex items-center justify-between mb-2">
                      <label class="flex items-center gap-3 cursor-pointer flex-1">
                        <input
                          type="checkbox"
                          checked={isSelected}
                          onchange={() => toggleSection(sectionId)}
                          class="w-5 h-5 text-dark-accent-blue border-dark-bg-tertiary rounded focus:ring-dark-accent-blue"
                        />
                        <span class="text-lg font-medium text-dark-text-primary">
                          {section.icon} {section.label}
                        </span>
                      </label>
                      {#if isSelected}
                        <Button
                          variant="secondary"
                          size="sm"
                          onclick={() => toggleFilterExpand(sectionId)}
                        >
                          {filtersExpanded ? 'Ocultar' : 'Filtros'} Filtros
                        </Button>
                      {/if}
                    </div>

                    {#if isSelected && filtersExpanded}
                      <div class="mt-4 pt-4 border-t border-dark-bg-tertiary space-y-4">
                        <!-- Section-specific filters will be added here -->
                        <div class="grid grid-cols-2 gap-4">
                          <div>
                            <label class="block text-sm font-medium text-dark-text-secondary mb-1">Data Inicial</label>
                            <input
                              type="date"
                              value={getSectionFilters(sectionId).start_date || ''}
                              onchange={(e) => updateSectionFilter(sectionId, 'start_date', (e.target as HTMLInputElement).value || undefined)}
                              class="w-full px-3 py-2 bg-dark-bg-secondary border border-dark-bg-tertiary rounded-lg text-dark-text-primary text-sm"
                            />
                          </div>
                          <div>
                            <label class="block text-sm font-medium text-dark-text-secondary mb-1">Data Final</label>
                            <input
                              type="date"
                              value={getSectionFilters(sectionId).end_date || ''}
                              onchange={(e) => updateSectionFilter(sectionId, 'end_date', (e.target as HTMLInputElement).value || undefined)}
                              class="w-full px-3 py-2 bg-dark-bg-secondary border border-dark-bg-tertiary rounded-lg text-dark-text-primary text-sm"
                            />
                          </div>
                        </div>

                        {#if statusOptions(sectionId).length > 0}
                          <div>
                            <label class="block text-sm font-medium text-dark-text-secondary mb-2">Status</label>
                            <div class="flex flex-wrap gap-3">
                              {#each statusOptions(sectionId) as status}
                                {@const statusFilters = getSectionFilters(sectionId).status as string[] || []}
                                <label class="flex items-center gap-2 cursor-pointer">
                                  <input
                                    type="checkbox"
                                    checked={statusFilters.includes(status)}
                                    onchange={(e) => updateSectionFilterArray(sectionId, 'status', status, (e.target as HTMLInputElement).checked)}
                                    class="w-4 h-4 text-dark-accent-blue border-dark-bg-tertiary rounded"
                                  />
                                  <span class="text-sm text-dark-text-primary capitalize">{status}</span>
                                </label>
                              {/each}
                            </div>
                          </div>
                        {/if}

                        <!-- Transaction-specific filters -->
                        {#if sectionId === 'transactions'}
                          <div>
                            <label class="block text-sm font-medium text-dark-text-secondary mb-2">Tipo de Transação</label>
                            <div class="flex flex-wrap gap-3">
                              <label class="flex items-center gap-2 cursor-pointer">
                                <input
                                  type="checkbox"
                                  checked={(getSectionFilters(sectionId).type as string[] || []).includes('income')}
                                  onchange={(e) => updateSectionFilterArray(sectionId, 'type', 'income', (e.target as HTMLInputElement).checked)}
                                  class="w-4 h-4 text-dark-accent-blue border-dark-bg-tertiary rounded"
                                />
                                <span class="text-sm text-dark-text-primary">Receita</span>
                              </label>
                              <label class="flex items-center gap-2 cursor-pointer">
                                <input
                                  type="checkbox"
                                  checked={(getSectionFilters(sectionId).type as string[] || []).includes('expense')}
                                  onchange={(e) => updateSectionFilterArray(sectionId, 'type', 'expense', (e.target as HTMLInputElement).checked)}
                                  class="w-4 h-4 text-dark-accent-blue border-dark-bg-tertiary rounded"
                                />
                                <span class="text-sm text-dark-text-primary">Despesa</span>
                              </label>
                            </div>
                          </div>

                          <div>
                            <label class="block text-sm font-medium text-dark-text-secondary mb-2">Categorias</label>
                            <div class="max-h-40 overflow-y-auto border border-dark-bg-tertiary rounded-lg p-2 space-y-2">
                              {#each categories.filter(c => !c.parent_id) as category}
                                {@const categoryFilters = getSectionFilters(sectionId).category as string[] || []}
                                <label class="flex items-center gap-2 cursor-pointer">
                                  <input
                                    type="checkbox"
                                    checked={categoryFilters.includes(category.id)}
                                    onchange={(e) => updateSectionFilterArray(sectionId, 'category', category.id, (e.target as HTMLInputElement).checked)}
                                    class="w-4 h-4 text-dark-accent-blue border-dark-bg-tertiary rounded"
                                  />
                                  <span class="text-sm text-dark-text-primary">{category.name}</span>
                                </label>
                              {/each}
                            </div>
                          </div>

                          <div>
                            <label class="block text-sm font-medium text-dark-text-secondary mb-2">Carteiras</label>
                            <div class="flex flex-wrap gap-3">
                              {#each wallets as wallet}
                                {@const walletFilters = getSectionFilters(sectionId).wallet_id as string[] || []}
                                <label class="flex items-center gap-2 cursor-pointer">
                                  <input
                                    type="checkbox"
                                    checked={walletFilters.includes(wallet.id)}
                                    onchange={(e) => updateSectionFilterArray(sectionId, 'wallet_id', wallet.id, (e.target as HTMLInputElement).checked)}
                                    class="w-4 h-4 text-dark-accent-blue border-dark-bg-tertiary rounded"
                                  />
                                  <span class="text-sm text-dark-text-primary">{wallet.name}</span>
                                </label>
                              {/each}
                            </div>
                          </div>

                          <div>
                            <label class="block text-sm font-medium text-dark-text-secondary mb-1">Buscar na Descrição</label>
                            <input
                              type="text"
                              value={getSectionFilters(sectionId).description_search || ''}
                              onchange={(e) => updateSectionFilter(sectionId, 'description_search', (e.target as HTMLInputElement).value || undefined)}
                              placeholder="Digite para buscar..."
                              class="w-full px-3 py-2 bg-dark-bg-secondary border border-dark-bg-tertiary rounded-lg text-dark-text-primary text-sm"
                            />
                          </div>
                        {/if}

                        <!-- Debt-specific filters -->
                        {#if sectionId === 'debts'}
                          <div>
                            <label class="block text-sm font-medium text-dark-text-secondary mb-2">Tipo de Dívida</label>
                            <div class="flex flex-wrap gap-3">
                              {#each ['loan', 'credit_card', 'personal', 'mortgage', 'student_loan', 'car_loan', 'other'] as debtType}
                                {@const debtTypeFilters = getSectionFilters(sectionId).debt_type as string[] || []}
                                <label class="flex items-center gap-2 cursor-pointer">
                                  <input
                                    type="checkbox"
                                    checked={debtTypeFilters.includes(debtType)}
                                    onchange={(e) => updateSectionFilterArray(sectionId, 'debt_type', debtType, (e.target as HTMLInputElement).checked)}
                                    class="w-4 h-4 text-dark-accent-blue border-dark-bg-tertiary rounded"
                                  />
                                  <span class="text-sm text-dark-text-primary capitalize">{debtType.replace('_', ' ')}</span>
                                </label>
                              {/each}
                            </div>
                          </div>

                          <div>
                            <label class="block text-sm font-medium text-dark-text-secondary mb-1">Buscar Credor</label>
                            <input
                              type="text"
                              value={getSectionFilters(sectionId).creditor_search || ''}
                              onchange={(e) => updateSectionFilter(sectionId, 'creditor_search', (e.target as HTMLInputElement).value || undefined)}
                              placeholder="Nome do credor..."
                              class="w-full px-3 py-2 bg-dark-bg-secondary border border-dark-bg-tertiary rounded-lg text-dark-text-primary text-sm"
                            />
                          </div>

                          <div class="grid grid-cols-2 gap-4">
                            <div>
                              <label class="block text-sm font-medium text-dark-text-secondary mb-1">Taxa Mínima (%)</label>
                              <input
                                type="number"
                                step="0.01"
                                value={getSectionFilters(sectionId).min_interest_rate || ''}
                                onchange={(e) => updateSectionFilter(sectionId, 'min_interest_rate', (e.target as HTMLInputElement).value ? parseFloat((e.target as HTMLInputElement).value) : undefined)}
                                class="w-full px-3 py-2 bg-dark-bg-secondary border border-dark-bg-tertiary rounded-lg text-dark-text-primary text-sm"
                              />
                            </div>
                            <div>
                              <label class="block text-sm font-medium text-dark-text-secondary mb-1">Taxa Máxima (%)</label>
                              <input
                                type="number"
                                step="0.01"
                                value={getSectionFilters(sectionId).max_interest_rate || ''}
                                onchange={(e) => updateSectionFilter(sectionId, 'max_interest_rate', (e.target as HTMLInputElement).value ? parseFloat((e.target as HTMLInputElement).value) : undefined)}
                                class="w-full px-3 py-2 bg-dark-bg-secondary border border-dark-bg-tertiary rounded-lg text-dark-text-primary text-sm"
                              />
                            </div>
                          </div>

                          <div class="grid grid-cols-2 gap-4">
                            <div>
                              <label class="block text-sm font-medium text-dark-text-secondary mb-1">Saldo Mínimo (R$)</label>
                              <input
                                type="number"
                                step="0.01"
                                value={getSectionFilters(sectionId).min_balance || ''}
                                onchange={(e) => updateSectionFilter(sectionId, 'min_balance', (e.target as HTMLInputElement).value ? parseFloat((e.target as HTMLInputElement).value) : undefined)}
                                class="w-full px-3 py-2 bg-dark-bg-secondary border border-dark-bg-tertiary rounded-lg text-dark-text-primary text-sm"
                              />
                            </div>
                            <div>
                              <label class="block text-sm font-medium text-dark-text-secondary mb-1">Saldo Máximo (R$)</label>
                              <input
                                type="number"
                                step="0.01"
                                value={getSectionFilters(sectionId).max_balance || ''}
                                onchange={(e) => updateSectionFilter(sectionId, 'max_balance', (e.target as HTMLInputElement).value ? parseFloat((e.target as HTMLInputElement).value) : undefined)}
                                class="w-full px-3 py-2 bg-dark-bg-secondary border border-dark-bg-tertiary rounded-lg text-dark-text-primary text-sm"
                              />
                            </div>
                          </div>
                        {/if}

                        <!-- Credit Card-specific filters -->
                        {#if sectionId === 'credit_cards'}
                          <div>
                            <label class="block text-sm font-medium text-dark-text-secondary mb-2">Bandeira</label>
                            <div class="flex flex-wrap gap-3">
                              {#each ['visa', 'mastercard', 'amex', 'elo', 'diners', 'discover', 'jcb', 'other'] as brand}
                                {@const brandFilters = getSectionFilters(sectionId).brand as string[] || []}
                                <label class="flex items-center gap-2 cursor-pointer">
                                  <input
                                    type="checkbox"
                                    checked={brandFilters.includes(brand)}
                                    onchange={(e) => updateSectionFilterArray(sectionId, 'brand', brand, (e.target as HTMLInputElement).checked)}
                                    class="w-4 h-4 text-dark-accent-blue border-dark-bg-tertiary rounded"
                                  />
                                  <span class="text-sm text-dark-text-primary capitalize">{brand}</span>
                                </label>
                              {/each}
                            </div>
                          </div>

                          <div>
                            <label class="block text-sm font-medium text-dark-text-secondary mb-2">Carteiras</label>
                            <div class="flex flex-wrap gap-3">
                              {#each wallets as wallet}
                                {@const walletFilters = getSectionFilters(sectionId).wallet_id as string[] || []}
                                <label class="flex items-center gap-2 cursor-pointer">
                                  <input
                                    type="checkbox"
                                    checked={walletFilters.includes(wallet.id)}
                                    onchange={(e) => updateSectionFilterArray(sectionId, 'wallet_id', wallet.id, (e.target as HTMLInputElement).checked)}
                                    class="w-4 h-4 text-dark-accent-blue border-dark-bg-tertiary rounded"
                                  />
                                  <span class="text-sm text-dark-text-primary">{wallet.name}</span>
                                </label>
                              {/each}
                            </div>
                          </div>

                          <div class="grid grid-cols-2 gap-4">
                            <div>
                              <label class="block text-sm font-medium text-dark-text-secondary mb-1">Utilização Mínima (%)</label>
                              <input
                                type="number"
                                step="0.1"
                                min="0"
                                max="100"
                                value={getSectionFilters(sectionId).utilization_min || ''}
                                onchange={(e) => updateSectionFilter(sectionId, 'utilization_min', (e.target as HTMLInputElement).value ? parseFloat((e.target as HTMLInputElement).value) : undefined)}
                                class="w-full px-3 py-2 bg-dark-bg-secondary border border-dark-bg-tertiary rounded-lg text-dark-text-primary text-sm"
                              />
                            </div>
                            <div>
                              <label class="block text-sm font-medium text-dark-text-secondary mb-1">Utilização Máxima (%)</label>
                              <input
                                type="number"
                                step="0.1"
                                min="0"
                                max="100"
                                value={getSectionFilters(sectionId).utilization_max || ''}
                                onchange={(e) => updateSectionFilter(sectionId, 'utilization_max', (e.target as HTMLInputElement).value ? parseFloat((e.target as HTMLInputElement).value) : undefined)}
                                class="w-full px-3 py-2 bg-dark-bg-secondary border border-dark-bg-tertiary rounded-lg text-dark-text-primary text-sm"
                              />
                            </div>
                          </div>
                        {/if}

                        <!-- Investment-specific filters -->
                        {#if sectionId === 'investments'}
                          <div>
                            <label class="block text-sm font-medium text-dark-text-secondary mb-2">Tipo de Investimento</label>
                            <div class="flex flex-wrap gap-3">
                              {#each ['stock', 'bond', 'mutual_fund', 'etf', 'crypto', 'real_estate', 'commodity', 'other'] as invType}
                                {@const invTypeFilters = getSectionFilters(sectionId).investment_type as string[] || []}
                                <label class="flex items-center gap-2 cursor-pointer">
                                  <input
                                    type="checkbox"
                                    checked={invTypeFilters.includes(invType)}
                                    onchange={(e) => updateSectionFilterArray(sectionId, 'investment_type', invType, (e.target as HTMLInputElement).checked)}
                                    class="w-4 h-4 text-dark-accent-blue border-dark-bg-tertiary rounded"
                                  />
                                  <span class="text-sm text-dark-text-primary capitalize">{invType.replace('_', ' ')}</span>
                                </label>
                              {/each}
                            </div>
                          </div>

                          <div>
                            <label class="block text-sm font-medium text-dark-text-secondary mb-1">Buscar Corretora</label>
                            <input
                              type="text"
                              value={getSectionFilters(sectionId).broker_search || ''}
                              onchange={(e) => updateSectionFilter(sectionId, 'broker_search', (e.target as HTMLInputElement).value || undefined)}
                              placeholder="Nome da corretora..."
                              class="w-full px-3 py-2 bg-dark-bg-secondary border border-dark-bg-tertiary rounded-lg text-dark-text-primary text-sm"
                            />
                          </div>

                          <div>
                            <label class="block text-sm font-medium text-dark-text-secondary mb-2">Moeda</label>
                            <div class="flex flex-wrap gap-3">
                              {#each ['BRL', 'USD', 'EUR', 'GBP', 'JPY'] as currency}
                                {@const currencyFilters = getSectionFilters(sectionId).currency as string[] || []}
                                <label class="flex items-center gap-2 cursor-pointer">
                                  <input
                                    type="checkbox"
                                    checked={currencyFilters.includes(currency)}
                                    onchange={(e) => updateSectionFilterArray(sectionId, 'currency', currency, (e.target as HTMLInputElement).checked)}
                                    class="w-4 h-4 text-dark-accent-blue border-dark-bg-tertiary rounded"
                                  />
                                  <span class="text-sm text-dark-text-primary">{currency}</span>
                                </label>
                              {/each}
                            </div>
                          </div>

                          <div class="grid grid-cols-2 gap-4">
                            <div>
                              <label class="block text-sm font-medium text-dark-text-secondary mb-1">Valor Mínimo (R$)</label>
                              <input
                                type="number"
                                step="0.01"
                                value={getSectionFilters(sectionId).min_value || ''}
                                onchange={(e) => updateSectionFilter(sectionId, 'min_value', (e.target as HTMLInputElement).value ? parseFloat((e.target as HTMLInputElement).value) : undefined)}
                                class="w-full px-3 py-2 bg-dark-bg-secondary border border-dark-bg-tertiary rounded-lg text-dark-text-primary text-sm"
                              />
                            </div>
                            <div>
                              <label class="block text-sm font-medium text-dark-text-secondary mb-1">Valor Máximo (R$)</label>
                              <input
                                type="number"
                                step="0.01"
                                value={getSectionFilters(sectionId).max_value || ''}
                                onchange={(e) => updateSectionFilter(sectionId, 'max_value', (e.target as HTMLInputElement).value ? parseFloat((e.target as HTMLInputElement).value) : undefined)}
                                class="w-full px-3 py-2 bg-dark-bg-secondary border border-dark-bg-tertiary rounded-lg text-dark-text-primary text-sm"
                              />
                            </div>
                          </div>
                        {/if}

                        <!-- Savings-specific filters -->
                        {#if sectionId === 'savings'}
                          <div>
                            <label class="block text-sm font-medium text-dark-text-secondary mb-2">Prioridade</label>
                            <div class="flex flex-wrap gap-3">
                              {#each ['high', 'medium', 'low'] as priority}
                                {@const priorityFilters = getSectionFilters(sectionId).priority as string[] || []}
                                <label class="flex items-center gap-2 cursor-pointer">
                                  <input
                                    type="checkbox"
                                    checked={priorityFilters.includes(priority)}
                                    onchange={(e) => updateSectionFilterArray(sectionId, 'priority', priority, (e.target as HTMLInputElement).checked)}
                                    class="w-4 h-4 text-dark-accent-blue border-dark-bg-tertiary rounded"
                                  />
                                  <span class="text-sm text-dark-text-primary capitalize">{priority}</span>
                                </label>
                              {/each}
                            </div>
                          </div>

                          <div>
                            <label class="block text-sm font-medium text-dark-text-secondary mb-2">Carteiras</label>
                            <div class="flex flex-wrap gap-3">
                              {#each wallets as wallet}
                                {@const walletFilters = getSectionFilters(sectionId).wallet_id as string[] || []}
                                <label class="flex items-center gap-2 cursor-pointer">
                                  <input
                                    type="checkbox"
                                    checked={walletFilters.includes(wallet.id)}
                                    onchange={(e) => updateSectionFilterArray(sectionId, 'wallet_id', wallet.id, (e.target as HTMLInputElement).checked)}
                                    class="w-4 h-4 text-dark-accent-blue border-dark-bg-tertiary rounded"
                                  />
                                  <span class="text-sm text-dark-text-primary">{wallet.name}</span>
                                </label>
                              {/each}
                            </div>
                          </div>

                          <div class="grid grid-cols-2 gap-4">
                            <div>
                              <label class="block text-sm font-medium text-dark-text-secondary mb-1">Progresso Mínimo (%)</label>
                              <input
                                type="number"
                                step="0.1"
                                min="0"
                                max="100"
                                value={getSectionFilters(sectionId).progress_min || ''}
                                onchange={(e) => updateSectionFilter(sectionId, 'progress_min', (e.target as HTMLInputElement).value ? parseFloat((e.target as HTMLInputElement).value) : undefined)}
                                class="w-full px-3 py-2 bg-dark-bg-secondary border border-dark-bg-tertiary rounded-lg text-dark-text-primary text-sm"
                              />
                            </div>
                            <div>
                              <label class="block text-sm font-medium text-dark-text-secondary mb-1">Progresso Máximo (%)</label>
                              <input
                                type="number"
                                step="0.1"
                                min="0"
                                max="100"
                                value={getSectionFilters(sectionId).progress_max || ''}
                                onchange={(e) => updateSectionFilter(sectionId, 'progress_max', (e.target as HTMLInputElement).value ? parseFloat((e.target as HTMLInputElement).value) : undefined)}
                                class="w-full px-3 py-2 bg-dark-bg-secondary border border-dark-bg-tertiary rounded-lg text-dark-text-primary text-sm"
                              />
                            </div>
                          </div>
                        {/if}

                        <!-- Budget-specific filters -->
                        {#if sectionId === 'budgets'}
                          <div>
                            <label class="block text-sm font-medium text-dark-text-secondary mb-2">Período</label>
                            <div class="flex flex-wrap gap-3">
                              {#each ['monthly', 'yearly', 'custom'] as period}
                                {@const periodFilters = getSectionFilters(sectionId).period as string[] || []}
                                <label class="flex items-center gap-2 cursor-pointer">
                                  <input
                                    type="checkbox"
                                    checked={periodFilters.includes(period)}
                                    onchange={(e) => updateSectionFilterArray(sectionId, 'period', period, (e.target as HTMLInputElement).checked)}
                                    class="w-4 h-4 text-dark-accent-blue border-dark-bg-tertiary rounded"
                                  />
                                  <span class="text-sm text-dark-text-primary capitalize">{period}</span>
                                </label>
                              {/each}
                            </div>
                          </div>

                          <div>
                            <label class="block text-sm font-medium text-dark-text-secondary mb-2">Categorias</label>
                            <div class="max-h-32 overflow-y-auto border border-dark-bg-tertiary rounded-lg p-2 space-y-2">
                              {#each categories.filter(c => !c.parent_id) as category}
                                {@const categoryFilters = getSectionFilters(sectionId).category as string[] || []}
                                <label class="flex items-center gap-2 cursor-pointer">
                                  <input
                                    type="checkbox"
                                    checked={categoryFilters.includes(category.id)}
                                    onchange={(e) => updateSectionFilterArray(sectionId, 'category', category.id, (e.target as HTMLInputElement).checked)}
                                    class="w-4 h-4 text-dark-accent-blue border-dark-bg-tertiary rounded"
                                  />
                                  <span class="text-sm text-dark-text-primary">{category.name}</span>
                                </label>
                              {/each}
                            </div>
                          </div>
                        {/if}

                        <!-- Bill-specific filters -->
                        {#if sectionId === 'bills'}
                          <div>
                            <label class="block text-sm font-medium text-dark-text-secondary mb-2">Tipo de Conta</label>
                            <div class="flex flex-wrap gap-3">
                              {#each ['utility', 'rent', 'insurance', 'subscription', 'loan', 'credit_card', 'tax', 'other'] as billType}
                                {@const billTypeFilters = getSectionFilters(sectionId).bill_type as string[] || []}
                                <label class="flex items-center gap-2 cursor-pointer">
                                  <input
                                    type="checkbox"
                                    checked={billTypeFilters.includes(billType)}
                                    onchange={(e) => updateSectionFilterArray(sectionId, 'bill_type', billType, (e.target as HTMLInputElement).checked)}
                                    class="w-4 h-4 text-dark-accent-blue border-dark-bg-tertiary rounded"
                                  />
                                  <span class="text-sm text-dark-text-primary capitalize">{billType.replace('_', ' ')}</span>
                                </label>
                              {/each}
                            </div>
                          </div>
                        {/if}

                        <!-- Loan-specific filters -->
                        {#if sectionId === 'loans'}
                          <div>
                            <label class="block text-sm font-medium text-dark-text-secondary mb-2">Tipo de Empréstimo</label>
                            <div class="flex flex-wrap gap-3">
                              {#each ['personal', 'mortgage', 'auto', 'student', 'business', 'other'] as loanType}
                                {@const loanTypeFilters = getSectionFilters(sectionId).loan_type as string[] || []}
                                <label class="flex items-center gap-2 cursor-pointer">
                                  <input
                                    type="checkbox"
                                    checked={loanTypeFilters.includes(loanType)}
                                    onchange={(e) => updateSectionFilterArray(sectionId, 'loan_type', loanType, (e.target as HTMLInputElement).checked)}
                                    class="w-4 h-4 text-dark-accent-blue border-dark-bg-tertiary rounded"
                                  />
                                  <span class="text-sm text-dark-text-primary capitalize">{loanType}</span>
                                </label>
                              {/each}
                            </div>
                          </div>

                          <div>
                            <label class="block text-sm font-medium text-dark-text-secondary mb-2">Direção</label>
                            <select
                              value={getSectionFilters(sectionId).loan_direction || ''}
                              onchange={(e) => updateSectionFilter(sectionId, 'loan_direction', (e.target as HTMLSelectElement).value || undefined)}
                              class="w-full px-3 py-2 bg-dark-bg-secondary border border-dark-bg-tertiary rounded-lg text-dark-text-primary text-sm"
                            >
                              <option value="">Todas</option>
                              <option value="borrowed">Recebido</option>
                              <option value="lent">Emprestado</option>
                            </select>
                          </div>

                          <div class="grid grid-cols-2 gap-4">
                            <div>
                              <label class="block text-sm font-medium text-dark-text-secondary mb-1">Taxa Mínima (%)</label>
                              <input
                                type="number"
                                step="0.01"
                                value={getSectionFilters(sectionId).min_interest_rate || ''}
                                onchange={(e) => updateSectionFilter(sectionId, 'min_interest_rate', (e.target as HTMLInputElement).value ? parseFloat((e.target as HTMLInputElement).value) : undefined)}
                                class="w-full px-3 py-2 bg-dark-bg-secondary border border-dark-bg-tertiary rounded-lg text-dark-text-primary text-sm"
                              />
                            </div>
                            <div>
                              <label class="block text-sm font-medium text-dark-text-secondary mb-1">Taxa Máxima (%)</label>
                              <input
                                type="number"
                                step="0.01"
                                value={getSectionFilters(sectionId).max_interest_rate || ''}
                                onchange={(e) => updateSectionFilter(sectionId, 'max_interest_rate', (e.target as HTMLInputElement).value ? parseFloat((e.target as HTMLInputElement).value) : undefined)}
                                class="w-full px-3 py-2 bg-dark-bg-secondary border border-dark-bg-tertiary rounded-lg text-dark-text-primary text-sm"
                              />
                            </div>
                          </div>
                        {/if}

                        <!-- Subscription-specific filters -->
                        {#if sectionId === 'subscriptions'}
                          <div>
                            <label class="block text-sm font-medium text-dark-text-secondary mb-2">Tipo de Assinatura</label>
                            <div class="flex flex-wrap gap-3">
                              {#each ['streaming', 'software', 'membership', 'magazine', 'newsletter', 'other'] as subType}
                                {@const subTypeFilters = getSectionFilters(sectionId).subscription_type as string[] || []}
                                <label class="flex items-center gap-2 cursor-pointer">
                                  <input
                                    type="checkbox"
                                    checked={subTypeFilters.includes(subType)}
                                    onchange={(e) => updateSectionFilterArray(sectionId, 'subscription_type', subType, (e.target as HTMLInputElement).checked)}
                                    class="w-4 h-4 text-dark-accent-blue border-dark-bg-tertiary rounded"
                                  />
                                  <span class="text-sm text-dark-text-primary capitalize">{subType}</span>
                                </label>
                              {/each}
                            </div>
                          </div>

                          <div>
                            <label class="block text-sm font-medium text-dark-text-secondary mb-2">Frequência de Cobrança</label>
                            <div class="flex flex-wrap gap-3">
                              {#each ['monthly', 'yearly', 'quarterly', 'weekly', 'one_time'] as billingFreq}
                                {@const billingFilters = getSectionFilters(sectionId).billing_frequency as string[] || []}
                                <label class="flex items-center gap-2 cursor-pointer">
                                  <input
                                    type="checkbox"
                                    checked={billingFilters.includes(billingFreq)}
                                    onchange={(e) => updateSectionFilterArray(sectionId, 'billing_frequency', billingFreq, (e.target as HTMLInputElement).checked)}
                                    class="w-4 h-4 text-dark-accent-blue border-dark-bg-tertiary rounded"
                                  />
                                  <span class="text-sm text-dark-text-primary capitalize">{billingFreq.replace('_', ' ')}</span>
                                </label>
                              {/each}
                            </div>
                          </div>

                          <div class="grid grid-cols-2 gap-4">
                            <div>
                              <label class="block text-sm font-medium text-dark-text-secondary mb-1">Custo Mínimo (R$)</label>
                              <input
                                type="number"
                                step="0.01"
                                value={getSectionFilters(sectionId).min_cost || ''}
                                onchange={(e) => updateSectionFilter(sectionId, 'min_cost', (e.target as HTMLInputElement).value ? parseFloat((e.target as HTMLInputElement).value) : undefined)}
                                class="w-full px-3 py-2 bg-dark-bg-secondary border border-dark-bg-tertiary rounded-lg text-dark-text-primary text-sm"
                              />
                            </div>
                            <div>
                              <label class="block text-sm font-medium text-dark-text-secondary mb-1">Custo Máximo (R$)</label>
                              <input
                                type="number"
                                step="0.01"
                                value={getSectionFilters(sectionId).max_cost || ''}
                                onchange={(e) => updateSectionFilter(sectionId, 'max_cost', (e.target as HTMLInputElement).value ? parseFloat((e.target as HTMLInputElement).value) : undefined)}
                                class="w-full px-3 py-2 bg-dark-bg-secondary border border-dark-bg-tertiary rounded-lg text-dark-text-primary text-sm"
                              />
                            </div>
                          </div>
                        {/if}

                        <!-- Income Source-specific filters -->
                        {#if sectionId === 'income_sources'}
                          <div>
                            <label class="block text-sm font-medium text-dark-text-secondary mb-2">Tipo de Fonte</label>
                            <div class="flex flex-wrap gap-3">
                              {#each ['salary', 'freelance', 'business', 'investment', 'rental', 'pension', 'other'] as incomeType}
                                {@const incomeTypeFilters = getSectionFilters(sectionId).income_source_type as string[] || []}
                                <label class="flex items-center gap-2 cursor-pointer">
                                  <input
                                    type="checkbox"
                                    checked={incomeTypeFilters.includes(incomeType)}
                                    onchange={(e) => updateSectionFilterArray(sectionId, 'income_source_type', incomeType, (e.target as HTMLInputElement).checked)}
                                    class="w-4 h-4 text-dark-accent-blue border-dark-bg-tertiary rounded"
                                  />
                                  <span class="text-sm text-dark-text-primary capitalize">{incomeType}</span>
                                </label>
                              {/each}
                            </div>
                          </div>

                          <div>
                            <label class="block text-sm font-medium text-dark-text-secondary mb-2">Frequência de Pagamento</label>
                            <div class="flex flex-wrap gap-3">
                              {#each ['monthly', 'weekly', 'biweekly', 'quarterly', 'yearly', 'irregular'] as paymentFreq}
                                {@const paymentFilters = getSectionFilters(sectionId).payment_frequency as string[] || []}
                                <label class="flex items-center gap-2 cursor-pointer">
                                  <input
                                    type="checkbox"
                                    checked={paymentFilters.includes(paymentFreq)}
                                    onchange={(e) => updateSectionFilterArray(sectionId, 'payment_frequency', paymentFreq, (e.target as HTMLInputElement).checked)}
                                    class="w-4 h-4 text-dark-accent-blue border-dark-bg-tertiary rounded"
                                  />
                                  <span class="text-sm text-dark-text-primary capitalize">{paymentFreq}</span>
                                </label>
                              {/each}
                            </div>
                          </div>
                        {/if}

                        <!-- Recurring Transaction-specific filters -->
                        {#if sectionId === 'recurring_transactions'}
                          <div>
                            <label class="block text-sm font-medium text-dark-text-secondary mb-2">Frequência</label>
                            <div class="flex flex-wrap gap-3">
                              {#each ['daily', 'weekly', 'monthly', 'yearly'] as freq}
                                {@const freqFilters = getSectionFilters(sectionId).frequency as string[] || []}
                                <label class="flex items-center gap-2 cursor-pointer">
                                  <input
                                    type="checkbox"
                                    checked={freqFilters.includes(freq)}
                                    onchange={(e) => updateSectionFilterArray(sectionId, 'frequency', freq, (e.target as HTMLInputElement).checked)}
                                    class="w-4 h-4 text-dark-accent-blue border-dark-bg-tertiary rounded"
                                  />
                                  <span class="text-sm text-dark-text-primary capitalize">{freq}</span>
                                </label>
                              {/each}
                            </div>
                          </div>

                          <div>
                            <label class="block text-sm font-medium text-dark-text-secondary mb-2">Tipo de Transação</label>
                            <select
                              value={getSectionFilters(sectionId).transaction_type || ''}
                              onchange={(e) => updateSectionFilter(sectionId, 'transaction_type', (e.target as HTMLSelectElement).value || undefined)}
                              class="w-full px-3 py-2 bg-dark-bg-secondary border border-dark-bg-tertiary rounded-lg text-dark-text-primary text-sm"
                            >
                              <option value="">Todos</option>
                              <option value="income">Receita</option>
                              <option value="expense">Despesa</option>
                            </select>
                          </div>
                        {/if}

                        <!-- Wishlist-specific filters -->
                        {#if sectionId === 'wishlist'}
                          <div>
                            <label class="block text-sm font-medium text-dark-text-secondary mb-2">Prioridade</label>
                            <div class="flex flex-wrap gap-3">
                              {#each ['high', 'medium', 'low'] as priority}
                                {@const priorityFilters = getSectionFilters(sectionId).priority as string[] || []}
                                <label class="flex items-center gap-2 cursor-pointer">
                                  <input
                                    type="checkbox"
                                    checked={priorityFilters.includes(priority)}
                                    onchange={(e) => updateSectionFilterArray(sectionId, 'priority', priority, (e.target as HTMLInputElement).checked)}
                                    class="w-4 h-4 text-dark-accent-blue border-dark-bg-tertiary rounded"
                                  />
                                  <span class="text-sm text-dark-text-primary capitalize">{priority}</span>
                                </label>
                              {/each}
                            </div>
                          </div>

                          <div class="grid grid-cols-2 gap-4">
                            <div>
                              <label class="block text-sm font-medium text-dark-text-secondary mb-1">Preço Mínimo (R$)</label>
                              <input
                                type="number"
                                step="0.01"
                                value={getSectionFilters(sectionId).min_price || ''}
                                onchange={(e) => updateSectionFilter(sectionId, 'min_price', (e.target as HTMLInputElement).value ? parseFloat((e.target as HTMLInputElement).value) : undefined)}
                                class="w-full px-3 py-2 bg-dark-bg-secondary border border-dark-bg-tertiary rounded-lg text-dark-text-primary text-sm"
                              />
                            </div>
                            <div>
                              <label class="block text-sm font-medium text-dark-text-secondary mb-1">Preço Máximo (R$)</label>
                              <input
                                type="number"
                                step="0.01"
                                value={getSectionFilters(sectionId).max_price || ''}
                                onchange={(e) => updateSectionFilter(sectionId, 'max_price', (e.target as HTMLInputElement).value ? parseFloat((e.target as HTMLInputElement).value) : undefined)}
                                class="w-full px-3 py-2 bg-dark-bg-secondary border border-dark-bg-tertiary rounded-lg text-dark-text-primary text-sm"
                              />
                            </div>
                          </div>
                        {/if}

                        <!-- Amount range for applicable sections (general fallback) -->
                        {#if !['debts', 'credit_cards', 'investments', 'savings', 'subscriptions'].includes(sectionId) && ['transactions', 'bills', 'loans', 'income_sources', 'recurring_transactions', 'wishlist'].includes(sectionId)}
                          <div class="grid grid-cols-2 gap-4">
                            <div>
                              <label class="block text-sm font-medium text-dark-text-secondary mb-1">Valor Mínimo (R$)</label>
                              <input
                                type="number"
                                step="0.01"
                                value={getSectionFilters(sectionId).min_amount || ''}
                                onchange={(e) => updateSectionFilter(sectionId, 'min_amount', (e.target as HTMLInputElement).value ? parseFloat((e.target as HTMLInputElement).value) : undefined)}
                                class="w-full px-3 py-2 bg-dark-bg-secondary border border-dark-bg-tertiary rounded-lg text-dark-text-primary text-sm"
                              />
                            </div>
                            <div>
                              <label class="block text-sm font-medium text-dark-text-secondary mb-1">Valor Máximo (R$)</label>
                              <input
                                type="number"
                                step="0.01"
                                value={getSectionFilters(sectionId).max_amount || ''}
                                onchange={(e) => updateSectionFilter(sectionId, 'max_amount', (e.target as HTMLInputElement).value ? parseFloat((e.target as HTMLInputElement).value) : undefined)}
                                class="w-full px-3 py-2 bg-dark-bg-secondary border border-dark-bg-tertiary rounded-lg text-dark-text-primary text-sm"
                              />
                            </div>
                          </div>
                        {/if}

                        <Button
                          variant="secondary"
                          size="sm"
                          onclick={() => clearSectionFilters(sectionId)}
                        >
                          Limpar Filtros
                        </Button>

                        {#if Object.keys(getSectionFilters(sectionId)).length > 0}
                          <div class="text-xs text-dark-text-secondary p-2 bg-dark-bg-secondary rounded">
                            Filtros ativos: {getFilterSummary(sectionId)}
                          </div>
                        {/if}
                      </div>
                    {/if}
                  </div>
                {/each}
              </div>
            {/if}
          </Card>
        {/each}

        <!-- Charts Section (Special handling) -->
        {#if exportState.section_selections.has('charts')}
          <Card>
            <h2 class="text-xl font-bold text-dark-text-primary mb-4">Gráficos e Visualizações</h2>
            <p class="text-sm text-dark-text-secondary mb-4">
              Selecione quais gráficos incluir no relatório:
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
        {/if}
      </div>

      <!-- Configurações e Preview -->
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
          <h2 class="text-xl font-bold text-dark-text-primary mb-4">Preview do Relatório</h2>
          
          <div class="space-y-3 text-sm">
            <div class="flex items-center justify-between">
              <span class="text-dark-text-secondary">Seções Selecionadas:</span>
              <span class="font-medium text-dark-text-primary">{exportState.section_selections.size} / 16</span>
            </div>
            <div class="flex items-center justify-between">
              <span class="text-dark-text-secondary">Gráficos Selecionados:</span>
              <span class="font-medium text-dark-text-primary">{exportState.chart_selections.size}</span>
            </div>
            <div class="pt-3 border-t border-dark-bg-tertiary">
              <p class="text-dark-text-secondary mb-2"><strong>Período:</strong></p>
              <p class="text-dark-text-primary">{exportState.start_date || 'Início'} a {exportState.end_date || 'Hoje'}</p>
            </div>
            <div class="pt-3 border-t border-dark-bg-tertiary">
              <p class="text-dark-text-secondary mb-2"><strong>Carteira:</strong></p>
              <p class="text-dark-text-primary">
                {exportState.wallet_id
                  ? wallets.find((w) => w.id === exportState.wallet_id)?.name || 'Todas'
                  : 'Todas'}
              </p>
            </div>
            <div class="pt-3 border-t border-dark-bg-tertiary">
              <p class="text-dark-text-secondary mb-2"><strong>Formato:</strong></p>
              <p class="text-dark-text-primary font-medium">{exportState.format.toUpperCase()}</p>
            </div>
            {#if Object.keys(exportState.section_filters).length > 0}
              <div class="pt-3 border-t border-dark-bg-tertiary">
                <p class="text-dark-text-secondary mb-2"><strong>Filtros Aplicados:</strong></p>
                <div class="space-y-1">
                  {#each Array.from(exportState.section_selections) as section}
                    {@const filters = getSectionFilters(section as SectionType)}
                    {#if Object.keys(filters).length > 0}
                      <p class="text-xs text-dark-text-primary">
                        • {sectionGroups.flatMap(g => g.sections).find(s => s.id === section)?.label || section}: {getFilterSummary(section as SectionType)}
                      </p>
                    {/if}
                  {/each}
                </div>
              </div>
            {/if}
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
          disabled={exporting || exportState.section_selections.size === 0}
          class="w-full"
        >
          {#if exporting}
            <span class="flex items-center gap-2">
              <Loading size="sm" />
              Exportando...
            </span>
          {:else}
            Exportar ({exportState.section_selections.size} {exportState.section_selections.size === 1 ? 'seção' : 'seções'})
          {/if}
        </Button>
      </div>
    </div>
  {/if}
</div>
