<!-- Budgets List Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Card, Button, Loading, Badge } from '$lib/components/ui';
  import { getBudgets, deleteBudget } from '$lib/api/budgets';
  import { budgetStore } from '$lib/stores';
  import type { Budget } from '$lib/api/budgets';

  let budgets = $state<Budget[]>([]);
  let loading = $state(true);
  let error = $state('');
  let periodFilter = $state<string>('');
  let statusFilter = $state<string>('');
  let activeFilter = $state<boolean | undefined>(undefined);

  $effect(() => {
    budgetStore.subscribe((budgetsList) => {
      budgets = budgetsList;
    });
  });

  onMount(async () => {
    await loadBudgets();
  });

  async function loadBudgets() {
    try {
      loading = true;
      const params: {
        period?: string;
        status?: string;
        is_active?: boolean;
      } = {};
      if (periodFilter) {
        params.period = periodFilter;
      }
      if (statusFilter) {
        params.status = statusFilter;
      }
      if (activeFilter !== undefined) {
        params.is_active = activeFilter;
      }
      const budgetsList = await getBudgets(params);
      budgetStore.set(budgetsList);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao carregar orçamentos';
    } finally {
      loading = false;
    }
  }

  async function handleDelete(id: string) {
    if (!confirm('Tem certeza que deseja excluir este orçamento?')) {
      return;
    }

    try {
      await deleteBudget(id);
      budgetStore.remove(id);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao excluir orçamento';
    }
  }

  function getPeriodLabel(period: string) {
    const labels: Record<string, string> = {
      monthly: 'Mensal',
      quarterly: 'Trimestral',
      yearly: 'Anual',
      custom: 'Personalizado',
    };
    return labels[period] || period;
  }

  function getStatusColor(status: string) {
    const colors: Record<string, string> = {
      active: 'bg-green-500',
      exceeded: 'bg-red-500',
      completed: 'bg-blue-500',
      cancelled: 'bg-gray-500',
    };
    return colors[status] || 'bg-gray-500';
  }

  function getStatusLabel(status: string) {
    const labels: Record<string, string> = {
      active: 'Ativo',
      exceeded: 'Excedido',
      completed: 'Concluído',
      cancelled: 'Cancelado',
    };
    return labels[status] || status;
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
      <h1 class="text-3xl font-bold text-dark-text-primary mb-2">Orçamentos</h1>
      <p class="text-dark-text-secondary">Gerencie seus limites de gastos</p>
    </div>
    <Button variant="primary" onclick={() => window.location.href = '/budgets/new'}>
      + Novo Orçamento
    </Button>
  </div>

  <!-- Filters -->
  <div class="flex flex-wrap gap-4 items-center">
    <div class="flex gap-2">
      <Button
        variant={periodFilter === '' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { periodFilter = ''; await loadBudgets(); }}
      >
        Todos
      </Button>
      <Button
        variant={periodFilter === 'monthly' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { periodFilter = 'monthly'; await loadBudgets(); }}
      >
        Mensal
      </Button>
      <Button
        variant={periodFilter === 'quarterly' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { periodFilter = 'quarterly'; await loadBudgets(); }}
      >
        Trimestral
      </Button>
      <Button
        variant={periodFilter === 'yearly' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { periodFilter = 'yearly'; await loadBudgets(); }}
      >
        Anual
      </Button>
    </div>
    <div class="flex gap-2">
      <Button
        variant={statusFilter === '' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { statusFilter = ''; await loadBudgets(); }}
      >
        Todos
      </Button>
      <Button
        variant={statusFilter === 'active' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { statusFilter = 'active'; await loadBudgets(); }}
      >
        Ativos
      </Button>
      <Button
        variant={statusFilter === 'exceeded' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { statusFilter = 'exceeded'; await loadBudgets(); }}
      >
        Excedidos
      </Button>
      <Button
        variant={statusFilter === 'completed' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { statusFilter = 'completed'; await loadBudgets(); }}
      >
        Concluídos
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
  {:else if budgets.length === 0}
    <Card>
      <div class="text-center py-12">
        <p class="text-dark-text-secondary mb-4">Nenhum orçamento cadastrado</p>
        <Button variant="primary" onclick={() => window.location.href = '/budgets/new'}>
          Criar Primeiro Orçamento
        </Button>
      </div>
    </Card>
  {:else}
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      {#each budgets as budget}
        <Card hover>
          <div class="space-y-4">
            <div class="flex justify-between items-start">
              <div>
                <h3 class="text-xl font-bold text-dark-text-primary">{budget.name}</h3>
                {#if budget.description}
                  <p class="text-sm text-dark-text-secondary mt-1">
                    {budget.description}
                  </p>
                {/if}
              </div>
              <Badge class={getStatusColor(budget.status)}>
                {getStatusLabel(budget.status)}
              </Badge>
            </div>

            <div class="space-y-2">
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Período:</span>
                <span class="font-medium text-dark-text-primary">
                  {getPeriodLabel(budget.period)}
                </span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Valor Orçado:</span>
                <span class="font-medium text-dark-text-primary">
                  {formatCurrency(budget.amount)}
                </span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Data Início:</span>
                <span class="font-medium text-dark-text-primary">
                  {formatDate(budget.start_date)}
                </span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Data Fim:</span>
                <span class="font-medium text-dark-text-primary">
                  {formatDate(budget.end_date)}
                </span>
              </div>
              {#if budget.alert_threshold}
                <div class="flex justify-between text-sm">
                  <span class="text-dark-text-secondary">Alerta em:</span>
                  <span class="font-medium text-dark-text-primary">
                    {budget.alert_threshold}%
                  </span>
                </div>
              {/if}
            </div>

            <div class="flex items-center justify-between pt-4 border-t border-dark-bg-tertiary">
              {#if budget.is_active}
                <Badge variant="success">Ativo</Badge>
              {:else}
                <Badge variant="default">Inativo</Badge>
              {/if}

              <div class="flex space-x-2">
                <Button
                  variant="ghost"
                  size="sm"
                  onclick={() => window.location.href = `/budgets/${budget.id}`}
                >
                  Ver
                </Button>
                <Button
                  variant="danger"
                  size="sm"
                  onclick={() => handleDelete(budget.id)}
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

