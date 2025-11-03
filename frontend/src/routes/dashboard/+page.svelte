<!-- Dashboard Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { fade, fly } from 'svelte/transition';
  import { Card, Loading, Badge, Button } from '$lib/components/ui';
  import { LineChart, DoughnutChart, BarChart } from '$lib/components/charts';
  import DashboardFilters, { type DashboardFilters as FilterType } from '$lib/components/features/Dashboard/DashboardFilters.svelte';
  import {
    getSummary,
    getEvolution,
    getCategoryDistribution,
    getUpcomingDue,
    getOverdue,
  } from '$lib/api/reports';
  import { getWallets } from '$lib/api/wallets';
  import {
    formatCurrency,
    formatDate,
    calculatePercentageChange,
    transformEvolutionData,
    transformCategoryDistributionData,
    getDateRangePreset,
    debounce,
    generateChartColors,
  } from '$lib/utils/dashboardHelpers';
  import type {
    SummaryResponse,
    EvolutionResponse,
    CategoryDistributionResponse,
    UpcomingDueResponse,
    OverdueResponse,
    Wallet,
  } from '../../types';

  interface Props {
    params?: Promise<Record<string, string>>;
  }

  let { params }: Props = $props();

  // State
  let loading = $state(true);
  let error = $state('');
  let wallets = $state<Wallet[]>([]);

  // Data
  let summary = $state<SummaryResponse | null>(null);
  let previousSummary = $state<SummaryResponse | null>(null);
  let evolution = $state<EvolutionResponse[]>([]);
  let categoryDistribution = $state<CategoryDistributionResponse[]>([]);
  let upcomingDue = $state<UpcomingDueResponse[]>([]);
  let overdue = $state<OverdueResponse[]>([]);

  // Filters
  let walletId = $state<string>('');
  let startDate = $state<string>('');
  let endDate = $state<string>('');
  let groupBy = $state<'day' | 'week' | 'month' | 'year'>('month');
  let transactionType = $state<'income' | 'expense' | ''>('');

  // Loading states
  let loadingSummary = $state(false);
  let loadingEvolution = $state(false);
  let loadingCategoryDistribution = $state(false);
  let loadingUpcomingDue = $state(false);
  let loadingOverdue = $state(false);

  // Initialize with this month as default
  onMount(async () => {
    try {
      loading = true;
      wallets = await getWallets();
      const range = getDateRangePreset('thisMonth');
      startDate = range.startDate || '';
      endDate = range.endDate || '';
      await loadAllData();
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao carregar dashboard';
    } finally {
      loading = false;
    }
  });

  async function loadAllData() {
    await Promise.all([
      loadSummary(),
      loadEvolution(),
      loadCategoryDistribution(),
      loadUpcomingDue(),
      loadOverdue(),
    ]);
  }

  async function loadSummary() {
    try {
      loadingSummary = true;
      previousSummary = summary;
      const data = await getSummary({
        wallet_id: walletId || undefined,
        start_date: startDate || undefined,
        end_date: endDate || undefined,
      });
      summary = data;
    } catch (err: any) {
      console.error('Erro ao carregar resumo:', err);
    } finally {
      loadingSummary = false;
    }
  }

  async function loadEvolution() {
    try {
      loadingEvolution = true;
      const data = await getEvolution({
        wallet_id: walletId || undefined,
        start_date: startDate || undefined,
        end_date: endDate || undefined,
        group_by: groupBy,
      });
      evolution = data;
    } catch (err: any) {
      console.error('Erro ao carregar evolução:', err);
    } finally {
      loadingEvolution = false;
    }
  }

  async function loadCategoryDistribution() {
    try {
      loadingCategoryDistribution = true;
      const data = await getCategoryDistribution({
        wallet_id: walletId || undefined,
        start_date: startDate || undefined,
        end_date: endDate || undefined,
        type: transactionType ? (transactionType as 'income' | 'expense') : undefined,
      });
      categoryDistribution = data;
    } catch (err: any) {
      console.error('Erro ao carregar distribuição por categoria:', err);
    } finally {
      loadingCategoryDistribution = false;
    }
  }

  async function loadUpcomingDue() {
    try {
      loadingUpcomingDue = true;
      const data = await getUpcomingDue({
        wallet_id: walletId || undefined,
        days: 7,
      });
      upcomingDue = data;
    } catch (err: any) {
      console.error('Erro ao carregar próximos vencimentos:', err);
    } finally {
      loadingUpcomingDue = false;
    }
  }

  async function loadOverdue() {
    try {
      loadingOverdue = true;
      const data = await getOverdue(walletId || undefined);
      overdue = data;
    } catch (err: any) {
      console.error('Erro ao carregar vencidos:', err);
    } finally {
      loadingOverdue = false;
    }
  }

  function handleFiltersChange(filters: FilterType) {
    walletId = filters.walletId;
    startDate = filters.startDate;
    endDate = filters.endDate;
    groupBy = filters.groupBy;
    transactionType = filters.transactionType;
    debouncedLoadAll();
  }

  const debouncedLoadAll = debounce(() => {
    loadAllData();
  }, 300);

  // Computed values
  let averageMonthlyIncome = $derived(() => {
    if (!summary || !evolution.length) return 0;
    const totalMonths = evolution.length;
    return totalMonths > 0 ? summary.total_income / totalMonths : 0;
  });

  let averageMonthlyExpense = $derived(() => {
    if (!summary || !evolution.length) return 0;
    const totalMonths = evolution.length;
    return totalMonths > 0 ? summary.total_expense / totalMonths : 0;
  });

  let incomeGrowth = $derived(() => {
    if (!summary || !previousSummary) return 0;
    return calculatePercentageChange(summary.total_income, previousSummary.total_income);
  });

  let expenseGrowth = $derived(() => {
    if (!summary || !previousSummary) return 0;
    return calculatePercentageChange(summary.total_expense, previousSummary.total_expense);
  });

  let evolutionChartData = $derived(() => {
    if (evolution.length === 0) return null;
    return transformEvolutionData(evolution);
  });

  let categoryChartData = $derived(() => {
    if (categoryDistribution.length === 0) return null;
    return transformCategoryDistributionData(categoryDistribution, 10);
  });

  // New computed metrics for enhanced dashboard
  let cashFlow = $derived(() => {
    if (!summary) return 0;
    return summary.total_income - summary.total_expense;
  });

  let savingsRate = $derived(() => {
    if (!summary || summary.total_income === 0) return 0;
    return ((cashFlow / summary.total_income) * 100);
  });

  let transactionCount = $derived(() => {
    // Estimate from evolution data - in real app, would come from API
    return evolution.length * 10; // Placeholder
  });

  let topCategories = $derived(() => {
    return categoryDistribution
      .slice()
      .sort((a, b) => b.total - a.total)
      .slice(0, 5);
  });

  let totalCategoryAmount = $derived(() => {
    return topCategories.reduce((sum, cat) => sum + cat.total, 0);
  });

  // Sparkline data for mini charts in KPI cards
  let incomeSparkline = $derived(() => {
    if (evolution.length === 0) return [];
    return evolution.map((item) => item.income);
  });

  let expenseSparkline = $derived(() => {
    if (evolution.length === 0) return [];
    return evolution.map((item) => item.expense);
  });
</script>

<div class="space-y-6 pb-8">
  <!-- Header -->
  <div class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4" transition:fade={{ duration: 300 }}>
    <div>
      <h1 class="text-4xl font-bold text-dark-text-primary mb-2">Dashboard Financeiro</h1>
      <p class="text-dark-text-secondary text-lg">Visão geral completa das suas finanças</p>
    </div>
    <div class="flex items-center gap-2 text-sm text-dark-text-secondary">
      <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
      </svg>
      <span>Atualizado agora</span>
    </div>
  </div>

  {#if loading}
    <div class="flex items-center justify-center py-12">
      <Loading size="lg" />
    </div>
  {:else if error}
    <Card>
      <p class="text-dark-accent-red">{error}</p>
    </Card>
  {:else}
    <!-- Filters -->
    <DashboardFilters
      {wallets}
      bind:walletId
      bind:startDate
      bind:endDate
      bind:groupBy
      bind:transactionType
      onFiltersChange={handleFiltersChange}
    />

    <!-- Primary KPI Cards - Main Metrics -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 lg:gap-6">
      <!-- Total Income -->
      <Card hover class="relative overflow-hidden bg-gradient-to-br from-green-500/10 via-green-600/5 to-green-700/5 border-green-500/30 transition-all duration-300 hover:scale-[1.02] hover:shadow-lg hover:shadow-green-500/20">
        <div class="relative z-10">
          <div class="flex items-center justify-between mb-3" transition:fly={{ y: -20, duration: 300 }}>
            <p class="text-sm font-semibold text-dark-text-secondary uppercase tracking-wide">Receitas</p>
            <div class="w-10 h-10 rounded-lg bg-green-500/20 flex items-center justify-center">
              <svg class="w-6 h-6 text-green-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
          </div>
          {#if loadingSummary}
            <Loading size="sm" />
          {:else}
            <p class="text-3xl font-bold text-dark-accent-green mb-2 transition-all duration-300" transition:fade={{ duration: 300 }}>
              {formatCurrency(summary?.total_income || 0)}
            </p>
            {#if incomeGrowth !== 0 && previousSummary}
              <div class="flex items-center gap-2 mt-2">
                <span class="inline-flex items-center px-2 py-1 rounded-md text-xs font-medium {incomeGrowth >= 0 ? 'bg-green-500/20 text-green-400' : 'bg-red-500/20 text-red-400'}">
                  {incomeGrowth >= 0 ? '↑' : '↓'} {Math.abs(incomeGrowth).toFixed(1)}%
                </span>
                <span class="text-xs text-dark-text-secondary">vs. período anterior</span>
              </div>
            {/if}
            <!-- Mini sparkline chart -->
            {#if incomeSparkline.length > 1}
              <div class="mt-4 h-12 opacity-60">
                <svg class="w-full h-full" viewBox="0 0 100 40" preserveAspectRatio="none">
                  <polyline
                    fill="none"
                    stroke="currentColor"
                    stroke-width="2"
                    points={incomeSparkline.map((val, i) => {
                      const max = Math.max(...incomeSparkline);
                      const min = Math.min(...incomeSparkline);
                      const range = max - min || 1;
                      const x = incomeSparkline.length > 1 ? (i / (incomeSparkline.length - 1)) * 100 : 0;
                      const y = 40 - ((val - min) / range) * 35;
                      return `${x},${y}`;
                    }).join(' ')}
                    class="text-green-400"
                  />
                </svg>
              </div>
            {/if}
          {/if}
        </div>
        <div class="absolute top-0 right-0 w-32 h-32 bg-green-500/5 rounded-full blur-3xl"></div>
      </Card>

      <!-- Total Expense -->
      <Card hover class="relative overflow-hidden bg-gradient-to-br from-red-500/10 via-red-600/5 to-red-700/5 border-red-500/30 transition-all duration-300 hover:scale-[1.02] hover:shadow-lg hover:shadow-red-500/20">
        <div class="relative z-10">
          <div class="flex items-center justify-between mb-3" transition:fly={{ y: -20, duration: 300 }}>
            <p class="text-sm font-semibold text-dark-text-secondary uppercase tracking-wide">Despesas</p>
            <div class="w-10 h-10 rounded-lg bg-red-500/20 flex items-center justify-center">
              <svg class="w-6 h-6 text-red-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 9V7a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2m2 4h10a2 2 0 002-2v-6a2 2 0 00-2-2H9a2 2 0 00-2 2v6a2 2 0 002 2zm7-5a2 2 0 11-4 0 2 2 0 014 0z" />
              </svg>
            </div>
          </div>
          {#if loadingSummary}
            <Loading size="sm" />
          {:else}
            <p class="text-3xl font-bold text-dark-accent-red mb-2 transition-all duration-300" transition:fade={{ duration: 300 }}>
              {formatCurrency(summary?.total_expense || 0)}
            </p>
            {#if expenseGrowth !== 0 && previousSummary}
              <div class="flex items-center gap-2 mt-2">
                <span class="inline-flex items-center px-2 py-1 rounded-md text-xs font-medium {expenseGrowth >= 0 ? 'bg-red-500/20 text-red-400' : 'bg-green-500/20 text-green-400'}">
                  {expenseGrowth >= 0 ? '↑' : '↓'} {Math.abs(expenseGrowth).toFixed(1)}%
                </span>
                <span class="text-xs text-dark-text-secondary">vs. período anterior</span>
              </div>
            {/if}
            <!-- Mini sparkline chart -->
            {#if expenseSparkline.length > 1}
              <div class="mt-4 h-12 opacity-60">
                <svg class="w-full h-full" viewBox="0 0 100 40" preserveAspectRatio="none">
                  <polyline
                    fill="none"
                    stroke="currentColor"
                    stroke-width="2"
                    points={expenseSparkline.map((val, i) => {
                      const max = Math.max(...expenseSparkline);
                      const min = Math.min(...expenseSparkline);
                      const range = max - min || 1;
                      const x = expenseSparkline.length > 1 ? (i / (expenseSparkline.length - 1)) * 100 : 0;
                      const y = 40 - ((val - min) / range) * 35;
                      return `${x},${y}`;
                    }).join(' ')}
                    class="text-red-400"
                  />
                </svg>
              </div>
            {/if}
          {/if}
        </div>
        <div class="absolute top-0 right-0 w-32 h-32 bg-red-500/5 rounded-full blur-3xl"></div>
      </Card>

      <!-- Balance -->
      <Card hover class="relative overflow-hidden bg-gradient-to-br from-blue-500/10 via-blue-600/5 to-blue-700/5 border-blue-500/30 transition-all duration-300 hover:scale-[1.02] hover:shadow-lg hover:shadow-blue-500/20">
        <div class="relative z-10">
          <div class="flex items-center justify-between mb-3" transition:fly={{ y: -20, duration: 300 }}>
            <p class="text-sm font-semibold text-dark-text-secondary uppercase tracking-wide">Saldo</p>
            <div class="w-10 h-10 rounded-lg bg-blue-500/20 flex items-center justify-center">
              <svg class="w-6 h-6 text-blue-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 7h6m0 10v-3m-3 3h.01M9 17h.01M9 14h.01M12 14h.01M15 11h.01M12 11h.01M9 11h.01M7 21h10a2 2 0 002-2V5a2 2 0 00-2-2H7a2 2 0 00-2 2v14a2 2 0 002 2z" />
              </svg>
            </div>
          </div>
          {#if loadingSummary}
            <Loading size="sm" />
          {:else}
            <p
              class="text-3xl font-bold mb-2 transition-all duration-300 {summary && summary.balance >= 0
                ? 'text-dark-accent-green'
                : 'text-dark-accent-red'}"
              transition:fade={{ duration: 300 }}
            >
              {formatCurrency(summary?.balance || 0)}
            </p>
            <p class="text-xs text-dark-text-secondary mt-2">Resultado do período</p>
          {/if}
        </div>
        <div class="absolute top-0 right-0 w-32 h-32 bg-blue-500/5 rounded-full blur-3xl"></div>
      </Card>

      <!-- Cash Flow -->
      <Card hover class="relative overflow-hidden bg-gradient-to-br from-purple-500/10 via-purple-600/5 to-purple-700/5 border-purple-500/30 transition-all duration-300 hover:scale-[1.02] hover:shadow-lg hover:shadow-purple-500/20">
        <div class="relative z-10">
          <div class="flex items-center justify-between mb-3" transition:fly={{ y: -20, duration: 300 }}>
            <p class="text-sm font-semibold text-dark-text-secondary uppercase tracking-wide">Fluxo de Caixa</p>
            <div class="w-10 h-10 rounded-lg bg-purple-500/20 flex items-center justify-center">
              <svg class="w-6 h-6 text-purple-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6" />
              </svg>
            </div>
          </div>
          {#if loadingSummary}
            <Loading size="sm" />
          {:else}
            <p
              class="text-3xl font-bold mb-2 transition-all duration-300 {cashFlow >= 0
                ? 'text-dark-accent-green'
                : 'text-dark-accent-red'}"
              transition:fade={{ duration: 300 }}
            >
              {formatCurrency(cashFlow)}
            </p>
            <div class="flex items-center gap-2 mt-2">
              <span class="text-xs text-dark-text-secondary">Taxa de poupança:</span>
              <span class="text-xs font-semibold {savingsRate >= 0 ? 'text-green-400' : 'text-red-400'}">
                {savingsRate.toFixed(1)}%
              </span>
            </div>
          {/if}
        </div>
        <div class="absolute top-0 right-0 w-32 h-32 bg-purple-500/5 rounded-full blur-3xl"></div>
      </Card>
    </div>

    <!-- Secondary Metrics Cards -->
    <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
      <!-- Average Monthly Income -->
      <Card class="relative overflow-hidden bg-gradient-to-br from-emerald-500/5 to-emerald-600/5 border-emerald-500/20">
        <div class="flex items-center gap-3">
          <div class="w-8 h-8 rounded-lg bg-emerald-500/20 flex items-center justify-center">
            <svg class="w-5 h-5 text-emerald-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6" />
            </svg>
          </div>
          <div class="flex-1 min-w-0">
            <p class="text-xs text-dark-text-secondary mb-1">Média Mensal</p>
            <p class="text-lg font-bold text-emerald-400">
              {#if loadingSummary}
                <Loading size="sm" />
              {:else}
                {formatCurrency(averageMonthlyIncome)}
              {/if}
            </p>
          </div>
        </div>
      </Card>

      <!-- Average Monthly Expense -->
      <Card class="relative overflow-hidden bg-gradient-to-br from-orange-500/5 to-orange-600/5 border-orange-500/20">
        <div class="flex items-center gap-3">
          <div class="w-8 h-8 rounded-lg bg-orange-500/20 flex items-center justify-center">
            <svg class="w-5 h-5 text-orange-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
            </svg>
          </div>
          <div class="flex-1 min-w-0">
            <p class="text-xs text-dark-text-secondary mb-1">Média Mensal</p>
            <p class="text-lg font-bold text-orange-400">
              {#if loadingSummary}
                <Loading size="sm" />
              {:else}
                {formatCurrency(averageMonthlyExpense)}
              {/if}
            </p>
          </div>
        </div>
      </Card>

      <!-- Transaction Count -->
      <Card class="relative overflow-hidden bg-gradient-to-br from-cyan-500/5 to-cyan-600/5 border-cyan-500/20">
        <div class="flex items-center gap-3">
          <div class="w-8 h-8 rounded-lg bg-cyan-500/20 flex items-center justify-center">
            <svg class="w-5 h-5 text-cyan-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
            </svg>
          </div>
          <div class="flex-1 min-w-0">
            <p class="text-xs text-dark-text-secondary mb-1">Transações</p>
            <p class="text-lg font-bold text-cyan-400">{transactionCount}</p>
          </div>
        </div>
      </Card>

      <!-- Savings Rate -->
      <Card class="relative overflow-hidden bg-gradient-to-br from-violet-500/5 to-violet-600/5 border-violet-500/20">
        <div class="flex items-center gap-3">
          <div class="w-8 h-8 rounded-lg bg-violet-500/20 flex items-center justify-center">
            <svg class="w-5 h-5 text-violet-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
            </svg>
          </div>
          <div class="flex-1 min-w-0">
            <p class="text-xs text-dark-text-secondary mb-1">Taxa de Poupança</p>
            <p class="text-lg font-bold {savingsRate >= 0 ? 'text-green-400' : 'text-red-400'}">
              {savingsRate.toFixed(1)}%
            </p>
          </div>
        </div>
      </Card>
    </div>

    <!-- Main Chart - Full Width -->
    <Card class="transition-all duration-300 hover:shadow-2xl border-2 border-dark-bg-tertiary">
      <div class="flex flex-col sm:flex-row sm:items-center sm:justify-between mb-6">
        <div>
          <h2 class="text-2xl font-bold text-dark-text-primary mb-1">Evolução Financeira</h2>
          <p class="text-sm text-dark-text-secondary">Análise temporal de receitas e despesas</p>
        </div>
        {#if loadingEvolution}
          <Loading size="sm" />
        {/if}
      </div>
      {#if loadingEvolution}
        <div class="flex items-center justify-center py-12">
          <Loading size="md" />
        </div>
      {:else if !evolutionChartData || evolution.length === 0}
        <div class="flex flex-col items-center justify-center py-12">
          <svg class="w-16 h-16 text-dark-text-secondary mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
          </svg>
          <p class="text-dark-text-secondary">Nenhum dado disponível</p>
        </div>
      {:else}
        <div transition:fade={{ duration: 500 }}>
          <LineChart data={evolutionChartData} height={400} />
        </div>
      {/if}
    </Card>

    <!-- Charts and Data Visualization Section -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <!-- Category Distribution -->
      <Card class="transition-all duration-300 hover:shadow-2xl">
        <div class="flex items-center justify-between mb-4">
          <div>
            <h2 class="text-xl font-bold text-dark-text-primary">Distribuição por Categoria</h2>
            <p class="text-xs text-dark-text-secondary mt-1">Top categorias de gastos</p>
          </div>
          {#if loadingCategoryDistribution}
            <Loading size="sm" />
          {/if}
        </div>
        {#if loadingCategoryDistribution}
          <div class="flex items-center justify-center py-8">
            <Loading size="md" />
          </div>
        {:else if !categoryChartData || categoryDistribution.length === 0}
          <div class="flex flex-col items-center justify-center py-8">
            <p class="text-dark-text-secondary">Nenhum dado disponível</p>
          </div>
        {:else}
          <div transition:fade={{ duration: 500 }}>
            <DoughnutChart data={categoryChartData} height={300} />
          </div>
        {/if}
      </Card>

      <!-- Top Categories Table -->
      <Card class="transition-all duration-300 hover:shadow-2xl">
        <div class="flex items-center justify-between mb-4">
          <div>
            <h2 class="text-xl font-bold text-dark-text-primary">Top Categorias</h2>
            <p class="text-xs text-dark-text-secondary mt-1">Principais gastos do período</p>
          </div>
          {#if loadingCategoryDistribution}
            <Loading size="sm" />
          {/if}
        </div>
        {#if loadingCategoryDistribution}
          <div class="flex items-center justify-center py-8">
            <Loading size="md" />
          </div>
        {:else if topCategories.length === 0}
          <div class="flex flex-col items-center justify-center py-8">
            <p class="text-dark-text-secondary">Nenhuma categoria disponível</p>
          </div>
        {:else}
          <div class="space-y-4">
            {#each topCategories as category, i}
              <div class="space-y-2">
                <div class="flex items-center justify-between text-sm">
                  <div class="flex items-center gap-2 flex-1 min-w-0">
                    <div class="w-2 h-2 rounded-full flex-shrink-0" style="background-color: {generateChartColors(topCategories.length).background[i]}"></div>
                    <span class="font-medium text-dark-text-primary truncate">{category.category_name}</span>
                  </div>
                  <span class="font-bold text-dark-text-primary ml-4">{formatCurrency(category.total)}</span>
                </div>
                <div class="w-full bg-dark-bg-tertiary rounded-full h-2 overflow-hidden">
                  <div
                    class="h-2 rounded-full transition-all duration-500"
                    style="width: {((category.total / totalCategoryAmount) * 100)}%; background-color: {generateChartColors(topCategories.length).background[i]}"
                    transition:fly={{ x: -20, duration: 300, delay: i * 100 }}
                  ></div>
                </div>
                <div class="text-xs text-dark-text-secondary">
                  {((category.total / totalCategoryAmount) * 100).toFixed(1)}% do total
                </div>
              </div>
            {/each}
          </div>
        {/if}
      </Card>
    </div>

    <!-- Action Items Section -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <!-- Upcoming Due -->
      <Card class="transition-all duration-300 hover:shadow-2xl border-2 border-yellow-500/20">
        <div class="flex items-center justify-between mb-4">
          <div>
            <h2 class="text-xl font-bold text-dark-text-primary">Próximos Vencimentos</h2>
            <p class="text-xs text-dark-text-secondary mt-1">Últimos 7 dias</p>
          </div>
          {#if loadingUpcomingDue}
            <Loading size="sm" />
          {:else if upcomingDue.length > 0}
            <Badge variant="warning" class="text-xs">{upcomingDue.length}</Badge>
          {/if}
        </div>
        {#if loadingUpcomingDue}
          <div class="flex items-center justify-center py-8">
            <Loading size="md" />
          </div>
        {:else if upcomingDue.length === 0}
          <p class="text-dark-text-secondary text-center py-8">Nenhum vencimento próximo</p>
        {:else}
          <div class="space-y-2 max-h-96 overflow-y-auto scrollbar-hide">
            {#each upcomingDue.slice(0, 5) as item, i}
              <div
                class="flex items-center justify-between p-3 bg-dark-bg-tertiary rounded-lg hover:bg-dark-bg-primary transition-all duration-200"
                transition:fly={{ x: -20, duration: 300, delay: i * 50 }}
              >
                <div class="flex-1 min-w-0">
                  <p class="text-dark-text-primary font-medium truncate">{item.description}</p>
                  <p class="text-sm text-dark-text-secondary">{formatDate(item.due_date)} • {item.wallet_name}</p>
                </div>
                <Badge variant={item.type === 'income' ? 'success' : 'danger'} class="ml-4">
                  {formatCurrency(item.value)}
                </Badge>
              </div>
            {/each}
          </div>
          {#if upcomingDue.length > 5}
            <Button variant="ghost" size="sm" class="w-full mt-2">
              Ver todos ({upcomingDue.length})
            </Button>
          {/if}
        {/if}
      </Card>

      <!-- Overdue -->
      <Card class="transition-all duration-300 hover:shadow-2xl border-2 border-red-500/30 bg-red-500/5">
        <div class="flex items-center justify-between mb-4">
          <div>
            <h2 class="text-xl font-bold text-dark-text-primary">Transações Vencidas</h2>
            <p class="text-xs text-dark-text-secondary mt-1">Requerem atenção</p>
          </div>
          {#if loadingOverdue}
            <Loading size="sm" />
          {:else if overdue.length > 0}
            <Badge variant="danger" class="text-xs animate-pulse">{overdue.length}</Badge>
          {/if}
        </div>
        {#if loadingOverdue}
          <div class="flex items-center justify-center py-8">
            <Loading size="md" />
          </div>
        {:else if overdue.length === 0}
          <p class="text-dark-text-secondary text-center py-8">Nenhuma transação vencida</p>
        {:else}
          <div class="space-y-2 max-h-96 overflow-y-auto scrollbar-hide">
            {#each overdue.slice(0, 5) as item, i}
              <div
                class="flex items-center justify-between p-3 bg-red-500/10 rounded-lg hover:bg-red-500/20 transition-all duration-200 border border-red-500/20"
                transition:fly={{ x: -20, duration: 300, delay: i * 50 }}
              >
                <div class="flex-1 min-w-0">
                  <p class="text-dark-text-primary font-medium truncate">{item.description}</p>
                  <p class="text-sm text-dark-text-secondary">
                    {formatDate(item.due_date)} • {item.wallet_name} • {item.days_overdue} dias
                  </p>
                </div>
                <Badge variant="danger" class="ml-4">
                  {formatCurrency(item.value)}
                </Badge>
              </div>
            {/each}
          </div>
          {#if overdue.length > 5}
            <Button variant="danger" size="sm" class="w-full mt-2">
              Ver todos ({overdue.length})
            </Button>
          {/if}
        {/if}
      </Card>
    </div>
  {/if}
</div>
