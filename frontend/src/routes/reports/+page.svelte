<!-- Reports Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Card, Button, Loading, Select, Badge } from '$lib/components/ui';
  import {
    getSummary,
    getEvolution,
    getCategoryDistribution,
    getUpcomingDue,
    getOverdue,
  } from '$lib/api/reports';
  import { reportStore } from '$lib/stores';
  import { getWallets } from '$lib/api/wallets';
  import type {
    SummaryResponse,
    EvolutionResponse,
    CategoryDistributionResponse,
    UpcomingDueResponse,
    OverdueResponse,
    Wallet,
  } from '../../types';

  // State
  let loading = $state(true);
  let error = $state('');
  let wallets = $state<Wallet[]>([]);

  // Store subscriptions
  let summary = $state<SummaryResponse | null>(null);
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
  let upcomingDays = $state<number>(7);

  // Loading states for each section
  let loadingSummary = $state(false);
  let loadingEvolution = $state(false);
  let loadingCategoryDistribution = $state(false);
  let loadingUpcomingDue = $state(false);
  let loadingOverdue = $state(false);

  $effect(() => {
    reportStore.subscribeSummary((data) => {
      summary = data;
    });
  });

  $effect(() => {
    reportStore.subscribeEvolution((data) => {
      evolution = data;
    });
  });

  $effect(() => {
    reportStore.subscribeCategoryDistribution((data) => {
      categoryDistribution = data;
    });
  });

  $effect(() => {
    reportStore.subscribeUpcomingDue((data) => {
      upcomingDue = data;
    });
  });

  $effect(() => {
    reportStore.subscribeOverdue((data) => {
      overdue = data;
    });
  });

  onMount(async () => {
    try {
      loading = true;
      wallets = await getWallets();
      await loadAllReports();
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao carregar dados';
    } finally {
      loading = false;
    }
  });

  async function loadAllReports() {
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
      const data = await getSummary({
        wallet_id: walletId || undefined,
        start_date: startDate || undefined,
        end_date: endDate || undefined,
      });
      reportStore.setSummary(data);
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
      reportStore.setEvolution(data);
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
      reportStore.setCategoryDistribution(data);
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
        days: upcomingDays,
      });
      reportStore.setUpcomingDue(data);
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
      reportStore.setOverdue(data);
    } catch (err: any) {
      console.error('Erro ao carregar vencidos:', err);
    } finally {
      loadingOverdue = false;
    }
  }

  function applyFilters() {
    loadAllReports();
  }

  function formatDate(dateString: string): string {
    if (!dateString) return '';
    const date = new Date(dateString);
    return date.toLocaleDateString('pt-BR');
  }

  function formatCurrency(value: number): string {
    return new Intl.NumberFormat('pt-BR', {
      style: 'currency',
      currency: 'BRL',
    }).format(value);
  }

  function getTodayDate(): string {
    return new Date().toISOString().split('T')[0];
  }

  function getFirstDayOfMonth(): string {
    const now = new Date();
    return new Date(now.getFullYear(), now.getMonth(), 1).toISOString().split('T')[0];
  }
</script>

<div class="space-y-6">
  <div>
    <h1 class="text-3xl font-bold text-dark-text-primary mb-2">Relatórios</h1>
    <p class="text-dark-text-secondary">Análise detalhada das suas finanças</p>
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
    <Card>
      <h2 class="text-xl font-bold text-dark-text-primary mb-4">Filtros</h2>

      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-4">
        <Select
          label="Carteira"
          value={walletId}
          options={[
            { value: '', label: 'Todas as carteiras' },
            ...wallets.map((w) => ({ value: w.id, label: w.name })),
          ]}
          placeholder="Selecione uma carteira"
          onchange={(e) => (walletId = e.target.value)}
        />

        <div>
          <label class="block text-sm font-medium text-dark-text-secondary mb-1">Data Inicial</label>
          <input
            type="date"
            value={startDate}
            onchange={(e) => (startDate = (e.target as HTMLInputElement).value)}
            class="w-full px-4 py-2 bg-dark-bg-secondary border border-dark-bg-tertiary rounded-lg text-dark-text-primary focus:outline-none focus:ring-2 focus:ring-dark-accent-blue"
          />
        </div>

        <div>
          <label class="block text-sm font-medium text-dark-text-secondary mb-1">Data Final</label>
          <input
            type="date"
            value={endDate}
            onchange={(e) => (endDate = (e.target as HTMLInputElement).value)}
            class="w-full px-4 py-2 bg-dark-bg-secondary border border-dark-bg-tertiary rounded-lg text-dark-text-primary focus:outline-none focus:ring-2 focus:ring-dark-accent-blue"
          />
        </div>

        <Select
          label="Agrupar por"
          value={groupBy}
          options={[
            { value: 'day', label: 'Dia' },
            { value: 'week', label: 'Semana' },
            { value: 'month', label: 'Mês' },
            { value: 'year', label: 'Ano' },
          ]}
          onchange={(e) => (groupBy = e.target.value as 'day' | 'week' | 'month' | 'year')}
        />
      </div>

      <div class="flex gap-4">
        <Button variant="secondary" onclick={() => {
          startDate = getFirstDayOfMonth();
          endDate = getTodayDate();
        }}>
          Este Mês
        </Button>
        <Button variant="secondary" onclick={() => {
          const today = new Date();
          const lastMonth = new Date(today.getFullYear(), today.getMonth() - 1, 1);
          const lastMonthEnd = new Date(today.getFullYear(), today.getMonth(), 0);
          startDate = lastMonth.toISOString().split('T')[0];
          endDate = lastMonthEnd.toISOString().split('T')[0];
        }}>
          Mês Anterior
        </Button>
        <Button variant="primary" onclick={applyFilters}>Aplicar Filtros</Button>
      </div>
    </Card>

    <!-- Summary Cards -->
    {#if summary || loadingSummary}
      <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
        <Card hover>
          <div class="flex items-center justify-between mb-2">
            <p class="text-sm text-dark-text-secondary">Receitas</p>
            <span class="text-2xl">💰</span>
          </div>
          {#if loadingSummary}
            <Loading size="sm" />
          {:else}
            <p class="text-3xl font-bold text-dark-accent-green">
              {formatCurrency(summary?.total_income || 0)}
            </p>
          {/if}
        </Card>

        <Card hover>
          <div class="flex items-center justify-between mb-2">
            <p class="text-sm text-dark-text-secondary">Despesas</p>
            <span class="text-2xl">💸</span>
          </div>
          {#if loadingSummary}
            <Loading size="sm" />
          {:else}
            <p class="text-3xl font-bold text-dark-accent-red">
              {formatCurrency(summary?.total_expense || 0)}
            </p>
          {/if}
        </Card>

        <Card hover>
          <div class="flex items-center justify-between mb-2">
            <p class="text-sm text-dark-text-secondary">Saldo</p>
            <span class="text-2xl">💵</span>
          </div>
          {#if loadingSummary}
            <Loading size="sm" />
          {:else}
            <p
              class="text-3xl font-bold {summary && summary.balance >= 0
                ? 'text-dark-accent-green'
                : 'text-dark-accent-red'}"
            >
              {formatCurrency(summary?.balance || 0)}
            </p>
          {/if}
        </Card>
      </div>
    {/if}

    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <!-- Evolution Chart -->
      <Card>
        <h2 class="text-xl font-bold text-dark-text-primary mb-4">Evolução Temporal</h2>
        {#if loadingEvolution}
          <div class="flex items-center justify-center py-8">
            <Loading size="md" />
          </div>
        {:else if evolution.length === 0}
          <p class="text-dark-text-secondary text-center py-8">Nenhum dado disponível</p>
        {:else}
          <div class="space-y-2">
            {#each evolution as item}
              <div class="flex items-center justify-between p-3 bg-dark-bg-secondary rounded-lg">
                <span class="text-dark-text-primary">{formatDate(item.period)}</span>
                <div class="flex gap-4">
                  <span class="text-dark-accent-green">+{formatCurrency(item.income)}</span>
                  <span class="text-dark-accent-red">-{formatCurrency(item.expense)}</span>
                </div>
              </div>
            {/each}
          </div>
        {/if}
      </Card>

      <!-- Category Distribution -->
      <Card>
        <div class="flex items-center justify-between mb-4">
          <h2 class="text-xl font-bold text-dark-text-primary">Distribuição por Categoria</h2>
          <div class="w-32">
            <Select
              value={transactionType}
              options={[
                { value: '', label: 'Todos' },
                { value: 'income', label: 'Receitas' },
                { value: 'expense', label: 'Despesas' },
              ]}
              onchange={(e) => {
                transactionType = e.target.value as 'income' | 'expense' | '';
                loadCategoryDistribution();
              }}
            />
          </div>
        </div>
        {#if loadingCategoryDistribution}
          <div class="flex items-center justify-center py-8">
            <Loading size="md" />
          </div>
        {:else if categoryDistribution.length === 0}
          <p class="text-dark-text-secondary text-center py-8">Nenhum dado disponível</p>
        {:else}
          <div class="space-y-2">
            {#each categoryDistribution.slice(0, 10) as item}
              <div class="flex items-center justify-between p-3 bg-dark-bg-secondary rounded-lg">
                <span class="text-dark-text-primary">{item.category_name}</span>
                <span class="font-semibold text-dark-text-primary">{formatCurrency(item.total)}</span>
              </div>
            {/each}
          </div>
        {/if}
      </Card>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <!-- Upcoming Due -->
      <Card>
        <div class="flex items-center justify-between mb-4">
          <h2 class="text-xl font-bold text-dark-text-primary">Próximos Vencimentos</h2>
          <div class="flex items-center gap-2">
            <input
              type="number"
              value={upcomingDays}
              onchange={(e) => {
                upcomingDays = parseInt((e.target as HTMLInputElement).value) || 7;
                loadUpcomingDue();
              }}
              class="w-20 px-4 py-2 bg-dark-bg-secondary border border-dark-bg-tertiary rounded-lg text-dark-text-primary focus:outline-none focus:ring-2 focus:ring-dark-accent-blue"
              min="1"
              max="30"
            />
            <span class="text-sm text-dark-text-secondary">dias</span>
          </div>
        </div>
        {#if loadingUpcomingDue}
          <div class="flex items-center justify-center py-8">
            <Loading size="md" />
          </div>
        {:else if upcomingDue.length === 0}
          <p class="text-dark-text-secondary text-center py-8">Nenhum vencimento próximo</p>
        {:else}
          <div class="space-y-2">
            {#each upcomingDue as item}
              <div class="flex items-center justify-between p-3 bg-dark-bg-secondary rounded-lg">
                <div class="flex-1">
                  <p class="text-dark-text-primary font-medium">{item.description}</p>
                  <p class="text-sm text-dark-text-secondary">{formatDate(item.due_date)} • {item.wallet_name}</p>
                </div>
                <Badge variant={item.type === 'income' ? 'success' : 'danger'}>
                  {formatCurrency(item.value)}
                </Badge>
              </div>
            {/each}
          </div>
        {/if}
      </Card>

      <!-- Overdue -->
      <Card>
        <h2 class="text-xl font-bold text-dark-text-primary mb-4">Vencidas</h2>
        {#if loadingOverdue}
          <div class="flex items-center justify-center py-8">
            <Loading size="md" />
          </div>
        {:else if overdue.length === 0}
          <p class="text-dark-text-secondary text-center py-8">Nenhuma transação vencida</p>
        {:else}
          <div class="space-y-2">
            {#each overdue as item}
              <div class="flex items-center justify-between p-3 bg-dark-bg-secondary rounded-lg">
                <div class="flex-1">
                  <p class="text-dark-text-primary font-medium">{item.description}</p>
                  <p class="text-sm text-dark-text-secondary">
                    {formatDate(item.due_date)} • {item.wallet_name} • {item.days_overdue} dias
                  </p>
                </div>
                <Badge variant={item.type === 'income' ? 'success' : 'danger'}>
                  {formatCurrency(item.value)}
                </Badge>
              </div>
            {/each}
          </div>
        {/if}
      </Card>
    </div>
  {/if}
</div>

