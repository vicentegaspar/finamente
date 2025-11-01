<!-- Savings Goals List Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Card, Button, Loading, Badge } from '$lib/components/ui';
  import { getSavingsGoals, deleteSavingsGoal } from '$lib/api/savings';
  import { savingsStore } from '$lib/stores';
  import type { SavingsGoal } from '../../types';

  let goals = $state<SavingsGoal[]>([]);
  let loading = $state(true);
  let error = $state('');
  let statusFilter = $state<string>('');
  let priorityFilter = $state<string>('');

  $effect(() => {
    savingsStore.subscribe((goalsList) => {
      goals = goalsList;
    });
  });

  onMount(async () => {
    await loadGoals();
  });

  async function loadGoals() {
    try {
      loading = true;
      const params: { status?: string; priority?: string } = {};
      if (statusFilter) {
        params.status = statusFilter;
      }
      if (priorityFilter) {
        params.priority = priorityFilter;
      }
      const goalsList = await getSavingsGoals(params);
      savingsStore.set(goalsList);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao carregar metas de economia';
    } finally {
      loading = false;
    }
  }

  async function handleDelete(id: string) {
    if (!confirm('Tem certeza que deseja excluir esta meta?')) {
      return;
    }

    try {
      await deleteSavingsGoal(id);
      savingsStore.remove(id);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao excluir meta';
    }
  }

  function getPriorityLabel(priority: string) {
    const labels: Record<string, string> = {
      high: 'Alta',
      medium: 'Média',
      low: 'Baixa',
    };
    return labels[priority] || priority;
  }

  function getPriorityColor(priority: string) {
    const colors: Record<string, string> = {
      high: 'bg-red-500',
      medium: 'bg-yellow-500',
      low: 'bg-green-500',
    };
    return colors[priority] || 'bg-gray-500';
  }

  function getStatusLabel(status: string) {
    const labels: Record<string, string> = {
      active: 'Ativa',
      completed: 'Concluída',
      cancelled: 'Cancelada',
      paused: 'Pausada',
    };
    return labels[status] || status;
  }

  function getStatusColor(status: string) {
    const colors: Record<string, string> = {
      active: 'bg-blue-500',
      completed: 'bg-green-500',
      cancelled: 'bg-gray-500',
      paused: 'bg-yellow-500',
    };
    return colors[status] || 'bg-gray-500';
  }

  function calculateRemainingAmount(goal: SavingsGoal) {
    return Math.max(0, goal.target_amount - goal.current_amount);
  }

  function calculateProgress(goal: SavingsGoal) {
    if (goal.target_amount === 0) return 0;
    return Math.round((goal.current_amount / goal.target_amount) * 100);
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
      <h1 class="text-3xl font-bold text-dark-text-primary mb-2">Metas de Economia</h1>
      <p class="text-dark-text-secondary">Gerencie seus cofrinhos e metas de poupança</p>
    </div>
    <Button variant="primary" onclick={() => window.location.href = '/savings/new'}>
      + Nova Meta
    </Button>
  </div>

  <!-- Filters -->
  <div class="flex gap-4 items-center flex-wrap">
    <div class="flex gap-2">
      <Button
        variant={statusFilter === '' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { statusFilter = ''; await loadGoals(); }}
      >
        Todos
      </Button>
      <Button
        variant={statusFilter === 'active' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { statusFilter = 'active'; await loadGoals(); }}
      >
        Ativas
      </Button>
      <Button
        variant={statusFilter === 'completed' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { statusFilter = 'completed'; await loadGoals(); }}
      >
        Concluídas
      </Button>
      <Button
        variant={statusFilter === 'paused' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { statusFilter = 'paused'; await loadGoals(); }}
      >
        Pausadas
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
  {:else if goals.length === 0}
    <Card>
      <div class="text-center py-12">
        <p class="text-dark-text-secondary mb-4">Nenhuma meta de economia criada</p>
        <Button variant="primary" onclick={() => window.location.href = '/savings/new'}>
          Criar Primeira Meta
        </Button>
      </div>
    </Card>
  {:else}
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      {#each goals as goal}
        <Card hover>
          <div class="space-y-4">
            <div class="flex justify-between items-start">
              <div>
                <h3 class="text-xl font-bold text-dark-text-primary">{goal.name}</h3>
                {#if goal.description}
                  <p class="text-sm text-dark-text-secondary mt-1">
                    {goal.description}
                  </p>
                {/if}
              </div>
              <div class="flex flex-col gap-2">
                <Badge class={getStatusColor(goal.status)}>
                  {getStatusLabel(goal.status)}
                </Badge>
                <Badge class={getPriorityColor(goal.priority)}>
                  {getPriorityLabel(goal.priority)}
                </Badge>
              </div>
            </div>

            <div class="space-y-2">
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Valor Alvo:</span>
                <span class="font-medium text-dark-text-primary">
                  {formatCurrency(goal.target_amount)}
                </span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Valor Atual:</span>
                <span class="font-medium text-dark-accent-green">
                  {formatCurrency(goal.current_amount)}
                </span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Restante:</span>
                <span class="font-medium text-dark-text-primary">
                  {formatCurrency(calculateRemainingAmount(goal))}
                </span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Progresso:</span>
                <span class="font-medium text-dark-text-primary">
                  {calculateProgress(goal)}%
                </span>
              </div>
              <div class="w-full bg-dark-bg-tertiary rounded-full h-2">
                <div
                  class="bg-dark-accent-green h-2 rounded-full transition-all duration-300"
                  style="width: {calculateProgress(goal)}%"
                ></div>
              </div>
              {#if goal.target_date}
                <div class="flex justify-between text-sm">
                  <span class="text-dark-text-secondary">Data Alvo:</span>
                  <span class="font-medium text-dark-text-primary">
                    {formatDate(goal.target_date)}
                  </span>
                </div>
              {/if}
            </div>

            <div class="flex items-center justify-between pt-4 border-t border-dark-bg-tertiary">
              <div class="flex space-x-2">
                <Button
                  variant="ghost"
                  size="sm"
                  onclick={() => window.location.href = `/savings/${goal.id}`}
                >
                  Ver
                </Button>
                <Button
                  variant="danger"
                  size="sm"
                  onclick={() => handleDelete(goal.id)}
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

