<!-- Dashboard Filters Component -->
<script lang="ts">
  import { slide } from 'svelte/transition';
  import { Button, Select } from '$lib/components/ui';
  import { getDateRangePreset } from '$lib/utils/dashboardHelpers';
  import type { Wallet } from '../../../types';

  interface Props {
    wallets?: Wallet[];
    walletId?: string;
    startDate?: string;
    endDate?: string;
    groupBy?: 'day' | 'week' | 'month' | 'year';
    transactionType?: 'income' | 'expense' | '';
    onFiltersChange?: (filters: DashboardFilters) => void;
  }

  export interface DashboardFilters {
    walletId: string;
    startDate: string;
    endDate: string;
    groupBy: 'day' | 'week' | 'month' | 'year';
    transactionType: 'income' | 'expense' | '';
  }

  let {
    wallets = [],
    walletId = $bindable(''),
    startDate = $bindable(''),
    endDate = $bindable(''),
    groupBy = $bindable<'day' | 'week' | 'month' | 'year'>('month'),
    transactionType = $bindable<'income' | 'expense' | ''>(''),
    onFiltersChange,
  }: Props = $props();

  let isExpanded = $state(true);

  function applyPreset(preset: 'thisMonth' | 'lastMonth' | 'thisYear' | 'lastYear' | 'allTime') {
    const range = getDateRangePreset(preset);
    startDate = range.startDate || '';
    endDate = range.endDate || '';
    notifyChange();
  }

  function notifyChange() {
    onFiltersChange?.({
      walletId,
      startDate,
      endDate,
      groupBy,
      transactionType,
    });
  }

  function handleWalletChange(e: Event) {
    walletId = (e.target as HTMLSelectElement).value;
    notifyChange();
  }

  function handleGroupByChange(e: Event) {
    groupBy = (e.target as HTMLSelectElement).value as 'day' | 'week' | 'month' | 'year';
    notifyChange();
  }

  function handleTransactionTypeChange(e: Event) {
    transactionType = (e.target as HTMLSelectElement).value as 'income' | 'expense' | '';
    notifyChange();
  }

  function handleDateChange(type: 'start' | 'end', value: string) {
    if (type === 'start') {
      startDate = value;
    } else {
      endDate = value;
    }
    notifyChange();
  }
</script>

<div class="bg-dark-bg-secondary rounded-lg border border-dark-bg-tertiary overflow-hidden transition-all duration-300">
  <!-- Header with Toggle -->
  <div
    class="flex items-center justify-between p-4 cursor-pointer hover:bg-dark-bg-tertiary transition-colors duration-200"
    onclick={() => (isExpanded = !isExpanded)}
  >
    <div class="flex items-center gap-2">
      <svg
        class="w-5 h-5 text-dark-text-secondary transition-transform duration-200 {isExpanded ? 'rotate-180' : ''}"
        fill="none"
        stroke="currentColor"
        viewBox="0 0 24 24"
      >
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
      </svg>
      <h2 class="text-xl font-bold text-dark-text-primary">Filtros</h2>
    </div>
    <span class="text-sm text-dark-text-secondary">Clique para {isExpanded ? 'recolher' : 'expandir'}</span>
  </div>

  {#if isExpanded}
    <div class="p-6 space-y-6" transition:slide={{ duration: 300 }}>
      <!-- Main Filters -->
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        <Select
          label="Carteira"
          bind:value={walletId}
          options={[
            { value: '', label: 'Todas as carteiras' },
            ...wallets.map((w) => ({ value: w.id, label: w.name })),
          ]}
          placeholder="Selecione uma carteira"
          onchange={handleWalletChange}
        />

        <div>
          <label class="block text-sm font-medium text-dark-text-secondary mb-1">Data Inicial</label>
          <input
            type="date"
            bind:value={startDate}
            onchange={(e) => handleDateChange('start', (e.target as HTMLInputElement).value)}
            class="w-full px-4 py-2 bg-dark-bg-tertiary border border-dark-bg-tertiary rounded-lg text-dark-text-primary focus:outline-none focus:ring-2 focus:ring-dark-accent-blue transition-all duration-200"
          />
        </div>

        <div>
          <label class="block text-sm font-medium text-dark-text-secondary mb-1">Data Final</label>
          <input
            type="date"
            bind:value={endDate}
            onchange={(e) => handleDateChange('end', (e.target as HTMLInputElement).value)}
            class="w-full px-4 py-2 bg-dark-bg-tertiary border border-dark-bg-tertiary rounded-lg text-dark-text-primary focus:outline-none focus:ring-2 focus:ring-dark-accent-blue transition-all duration-200"
          />
        </div>

        <Select
          label="Agrupar por"
          bind:value={groupBy}
          options={[
            { value: 'day', label: 'Dia' },
            { value: 'week', label: 'Semana' },
            { value: 'month', label: 'Mês' },
            { value: 'year', label: 'Ano' },
          ]}
          onchange={handleGroupByChange}
        />

        <Select
          label="Tipo de Transação"
          bind:value={transactionType}
          options={[
            { value: '', label: 'Todas' },
            { value: 'income', label: 'Receitas' },
            { value: 'expense', label: 'Despesas' },
          ]}
          onchange={handleTransactionTypeChange}
        />
      </div>

      <!-- Quick Preset Buttons -->
      <div class="flex flex-wrap gap-2">
        <Button variant="secondary" size="sm" onclick={() => applyPreset('thisMonth')}>
          Este Mês
        </Button>
        <Button variant="secondary" size="sm" onclick={() => applyPreset('lastMonth')}>
          Mês Anterior
        </Button>
        <Button variant="secondary" size="sm" onclick={() => applyPreset('thisYear')}>
          Este Ano
        </Button>
        <Button variant="secondary" size="sm" onclick={() => applyPreset('lastYear')}>
          Ano Anterior
        </Button>
        <Button variant="secondary" size="sm" onclick={() => applyPreset('allTime')}>
          Todo o Período
        </Button>
      </div>
    </div>
  {/if}
</div>

