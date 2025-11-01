<!-- Dashboard Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Card, Loading } from '$lib/components/ui';
  import { apiClient } from '$lib/api/client';

  let summary = $state<any>(null);
  let loading = $state(true);
  let error = $state('');

  onMount(async () => {
    try {
      const response = await apiClient.get('/reports/summary');
      summary = response.data;
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao carregar dashboard';
    } finally {
      loading = false;
    }
  });
</script>

<div class="space-y-6">
  <div>
    <h1 class="text-3xl font-bold text-dark-text-primary mb-2">Dashboard</h1>
    <p class="text-dark-text-secondary">Visão geral das suas finanças</p>
  </div>

  {#if loading}
    <div class="flex items-center justify-center py-12">
      <Loading size="lg" />
    </div>
  {:else if error}
    <Card>
      <p class="text-dark-accent-red">{error}</p>
    </Card>
  {:else if summary}
    <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
      <Card hover>
        <div class="flex items-center justify-between mb-2">
          <p class="text-sm text-dark-text-secondary">Receitas</p>
          <span class="text-2xl">💰</span>
        </div>
        <p class="text-3xl font-bold text-dark-accent-green">
          R$ {summary.total_income?.toFixed(2) || '0.00'}
        </p>
      </Card>

      <Card hover>
        <div class="flex items-center justify-between mb-2">
          <p class="text-sm text-dark-text-secondary">Despesas</p>
          <span class="text-2xl">💸</span>
        </div>
        <p class="text-3xl font-bold text-dark-accent-red">
          R$ {summary.total_expense?.toFixed(2) || '0.00'}
        </p>
      </Card>

      <Card hover>
        <div class="flex items-center justify-between mb-2">
          <p class="text-sm text-dark-text-secondary">Saldo</p>
          <span class="text-2xl">💵</span>
        </div>
        <p
          class="text-3xl font-bold {summary.balance >= 0
            ? 'text-dark-accent-green'
            : 'text-dark-accent-red'}"
        >
          R$ {summary.balance?.toFixed(2) || '0.00'}
        </p>
      </Card>
    </div>
  {/if}
</div>

