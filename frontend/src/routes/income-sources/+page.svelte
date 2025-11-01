<!-- Income Sources List Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Card, Button, Loading, Badge } from '$lib/components/ui';
  import { getIncomeSources, deleteIncomeSource, getTotalMonthlyIncome } from '$lib/api/income_sources';
  import { incomeSourceStore } from '$lib/stores';
  import type { IncomeSource } from '../../types';

  let sources = $state<IncomeSource[]>([]);
  let totalIncome = $state<number | null>(null);
  let loading = $state(true);
  let error = $state('');
  let statusFilter = $state<string>('');
  let typeFilter = $state<string>('');

  $effect(() => {
    incomeSourceStore.subscribe((sourcesList) => {
      sources = sourcesList;
    });
  });

  onMount(async () => {
    await loadSources();
    await loadTotalIncome();
  });

  async function loadSources() {
    try {
      loading = true;
      const params: { status?: string; income_type?: string } = {};
      if (statusFilter) {
        params.status = statusFilter;
      }
      if (typeFilter) {
        params.income_type = typeFilter;
      }
      const sourcesList = await getIncomeSources(params);
      incomeSourceStore.set(sourcesList);
      await loadTotalIncome();
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao carregar fontes de renda';
    } finally {
      loading = false;
    }
  }

  async function loadTotalIncome() {
    try {
      const total = await getTotalMonthlyIncome();
      totalIncome = total.total_monthly_income;
    } catch {
      // Ignore errors for total income
    }
  }

  async function handleDelete(id: string) {
    if (!confirm('Tem certeza que deseja excluir esta fonte de renda?')) {
      return;
    }

    try {
      await deleteIncomeSource(id);
      incomeSourceStore.remove(id);
      await loadTotalIncome();
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao excluir fonte de renda';
    }
  }

  function getTypeLabel(type: string) {
    const labels: Record<string, string> = {
      salary: 'Salário',
      freelance: 'Freelance',
      business: 'Negócio',
      investment: 'Investimento',
      rental: 'Aluguel',
      pension: 'Pensão',
      other: 'Outro',
    };
    return labels[type] || type;
  }

  function getStatusLabel(status: string) {
    const labels: Record<string, string> = {
      active: 'Ativa',
      inactive: 'Inativa',
      on_hold: 'Em espera',
    };
    return labels[status] || status;
  }

  function getStatusColor(status: string) {
    const colors: Record<string, string> = {
      active: 'bg-green-500',
      inactive: 'bg-gray-500',
      on_hold: 'bg-yellow-500',
    };
    return colors[status] || 'bg-gray-500';
  }

  function getFrequencyLabel(frequency: string) {
    const labels: Record<string, string> = {
      daily: 'Diário',
      weekly: 'Semanal',
      biweekly: 'Quinzenal',
      monthly: 'Mensal',
      quarterly: 'Trimestral',
      yearly: 'Anual',
      irregular: 'Irregular',
    };
    return labels[frequency] || frequency;
  }

  function formatCurrency(value: number) {
    return new Intl.NumberFormat('pt-BR', {
      style: 'currency',
      currency: 'BRL',
    }).format(value);
  }

  function formatDate(dateString?: string) {
    if (!dateString) return '-';
    return new Date(dateString).toLocaleDateString('pt-BR');
  }
</script>

<div class="space-y-6">
  <div class="flex justify-between items-center">
    <div>
      <h1 class="text-3xl font-bold text-dark-text-primary mb-2">Fontes de Renda</h1>
      <p class="text-dark-text-secondary">Gerencie suas fontes de renda</p>
    </div>
    <Button variant="primary" onclick={() => window.location.href = '/income-sources/new'}>
      + Nova Fonte
    </Button>
  </div>

  {#if totalIncome !== null}
    <Card>
      <div class="flex justify-between items-center">
        <div>
          <p class="text-sm text-dark-text-secondary">Renda Mensal Total</p>
          <p class="text-3xl font-bold text-dark-accent-green">
            {formatCurrency(totalIncome)}
          </p>
        </div>
      </div>
    </Card>
  {/if}

  <!-- Filters -->
  <div class="flex gap-4 items-center flex-wrap">
    <div class="flex gap-2">
      <Button
        variant={statusFilter === '' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { statusFilter = ''; await loadSources(); }}
      >
        Todos Status
      </Button>
      <Button
        variant={statusFilter === 'active' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { statusFilter = 'active'; await loadSources(); }}
      >
        Ativas
      </Button>
      <Button
        variant={statusFilter === 'inactive' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { statusFilter = 'inactive'; await loadSources(); }}
      >
        Inativas
      </Button>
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
  {:else if sources.length === 0}
    <Card>
      <div class="text-center py-12">
        <p class="text-dark-text-secondary mb-4">Nenhuma fonte de renda criada</p>
        <Button variant="primary" onclick={() => window.location.href = '/income-sources/new'}>
          Criar Primeira Fonte
        </Button>
      </div>
    </Card>
  {:else}
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      {#each sources as source}
        <Card hover>
          <div class="space-y-4">
            <div class="flex justify-between items-start">
              <div>
                <h3 class="text-xl font-bold text-dark-text-primary">{source.name}</h3>
                {#if source.description}
                  <p class="text-sm text-dark-text-secondary mt-1">
                    {source.description}
                  </p>
                {/if}
              </div>
              <Badge class={getStatusColor(source.status)}>
                {getStatusLabel(source.status)}
              </Badge>
            </div>

            <div class="space-y-2">
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Tipo:</span>
                <span class="font-medium text-dark-text-primary">
                  {getTypeLabel(source.income_type)}
                </span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Renda Mensal:</span>
                <span class="font-medium text-dark-accent-green">
                  {formatCurrency(source.expected_monthly_amount)}
                </span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Frequência:</span>
                <span class="font-medium text-dark-text-primary">
                  {getFrequencyLabel(source.payment_frequency)}
                </span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Início:</span>
                <span class="font-medium text-dark-text-primary">
                  {formatDate(source.start_date)}
                </span>
              </div>
              {#if source.end_date}
                <div class="flex justify-between text-sm">
                  <span class="text-dark-text-secondary">Término:</span>
                  <span class="font-medium text-dark-text-primary">
                    {formatDate(source.end_date)}
                  </span>
                </div>
              {/if}
            </div>

            <div class="flex items-center justify-between pt-4 border-t border-dark-bg-tertiary">
              <div class="flex space-x-2">
                <Button
                  variant="ghost"
                  size="sm"
                  onclick={() => window.location.href = `/income-sources/${source.id}`}
                >
                  Ver
                </Button>
                <Button
                  variant="danger"
                  size="sm"
                  onclick={() => handleDelete(source.id)}
                >
                  Excluir
                </Button>
              </div>
            </div>
          </div>
        </Card>
      {/each}
    </div>
  {/if}
</div>

