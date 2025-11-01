<!-- Savings Goal Detail Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Card, Button, Loading, Badge } from '$lib/components/ui';
  import SavingsForm from '$lib/components/forms/SavingsForm.svelte';
  import { getSavingsGoal, updateSavingsGoal, deleteSavingsGoal, getSavingsProgress, getSavingsRemaining } from '$lib/api/savings';
  import { savingsStore } from '$lib/stores';
  import type { SavingsGoal } from '../../../types';
  import type { SavingsGoalUpdate } from '../../../lib/api/savings';

  interface Props {
    params: Promise<{ id: string }>;
  }

  let { params }: Props = $props();
  let id = $state<string>('');
  let goal = $state<SavingsGoal | null>(null);
  let progress = $state<{ progress_percentage: number; current_amount: number; remaining_amount: number } | null>(null);
  let loading = $state(true);
  let editing = $state(false);
  let error = $state('');

  $effect(() => {
    params.then((p) => {
      id = p.id;
      loadGoal();
    });
  });

  async function loadGoal() {
    if (!id) return;
    
    try {
      loading = true;
      goal = await getSavingsGoal(id);
      
      try {
        const [progressData, remainingData] = await Promise.all([
          getSavingsProgress(id),
          getSavingsRemaining(id),
        ]);
        progress = {
          progress_percentage: progressData.progress_percentage,
          current_amount: progressData.current_amount,
          remaining_amount: remainingData.remaining_amount,
        };
      } catch {
        // If API fails, calculate manually
        if (goal) {
          const remaining = Math.max(0, goal.target_amount - goal.current_amount);
          const progressPercentage = goal.target_amount === 0 ? 0 : Math.round((goal.current_amount / goal.target_amount) * 100);
          progress = {
            progress_percentage: progressPercentage,
            current_amount: goal.current_amount,
            remaining_amount: remaining,
          };
        }
      }
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao carregar meta';
    } finally {
      loading = false;
    }
  }

  async function handleUpdate(data: SavingsGoalUpdate) {
    if (!id) return;
    
    try {
      const updated = await updateSavingsGoal(id, data);
      savingsStore.update(updated);
      goal = updated;
      editing = false;
      
      // Reload progress
      try {
        const [progressData, remainingData] = await Promise.all([
          getSavingsProgress(id),
          getSavingsRemaining(id),
        ]);
        progress = {
          progress_percentage: progressData.progress_percentage,
          current_amount: progressData.current_amount,
          remaining_amount: remainingData.remaining_amount,
        };
      } catch {
        if (goal) {
          const remaining = Math.max(0, goal.target_amount - goal.current_amount);
          const progressPercentage = goal.target_amount === 0 ? 0 : Math.round((goal.current_amount / goal.target_amount) * 100);
          progress = {
            progress_percentage: progressPercentage,
            current_amount: goal.current_amount,
            remaining_amount: remaining,
          };
        }
      }
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao atualizar meta';
      throw err;
    }
  }

  async function handleDelete() {
    if (!id || !confirm('Tem certeza que deseja excluir esta meta?')) {
      return;
    }

    try {
      await deleteSavingsGoal(id);
      savingsStore.remove(id);
      window.location.href = '/savings';
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao excluir meta';
    }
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
</script>

{#if loading}
  <div class="flex items-center justify-center py-12">
    <Loading size="lg" />
  </div>
{:else if error && !goal}
  <Card>
    <p class="text-dark-accent-red">{error}</p>
  </Card>
{:else if goal}
  {#if editing}
    <SavingsForm
      savingsGoal={goal}
      onSubmit={handleUpdate}
      onCancel={() => editing = false}
    />
  {:else}
    <div class="space-y-6">
      <div class="flex justify-between items-center">
        <div>
          <h1 class="text-3xl font-bold text-dark-text-primary mb-2">{goal.name}</h1>
          <p class="text-dark-text-secondary">Detalhes da meta de economia</p>
        </div>
        <div class="flex space-x-2">
          <Button variant="secondary" onclick={() => editing = true}>
            Editar
          </Button>
          <Button variant="danger" onclick={handleDelete}>
            Excluir
          </Button>
        </div>
      </div>

      {#if error}
        <Card>
          <p class="text-dark-accent-red">{error}</p>
        </Card>
      {/if}

      <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
        <Card>
          <h2 class="text-xl font-bold text-dark-text-primary mb-4">Informações da Meta</h2>
          <div class="space-y-3">
            <div>
              <p class="text-sm text-dark-text-secondary">Nome</p>
              <p class="text-lg font-medium text-dark-text-primary">{goal.name}</p>
            </div>
            {#if goal.description}
              <div>
                <p class="text-sm text-dark-text-secondary">Descrição</p>
                <p class="text-lg font-medium text-dark-text-primary">{goal.description}</p>
              </div>
            {/if}
            <div>
              <p class="text-sm text-dark-text-secondary">Prioridade</p>
              <Badge class={getPriorityColor(goal.priority)}>
                {getPriorityLabel(goal.priority)}
              </Badge>
            </div>
            <div>
              <p class="text-sm text-dark-text-secondary">Status</p>
              <Badge class={getStatusColor(goal.status)}>
                {getStatusLabel(goal.status)}
              </Badge>
            </div>
            {#if goal.target_date}
              <div>
                <p class="text-sm text-dark-text-secondary">Data Alvo</p>
                <p class="text-lg font-medium text-dark-text-primary">
                  {formatDate(goal.target_date)}
                </p>
              </div>
            {/if}
          </div>
        </Card>

        <Card>
          <h2 class="text-xl font-bold text-dark-text-primary mb-4">Valores e Progresso</h2>
          <div class="space-y-3">
            <div class="flex justify-between">
              <span class="text-sm text-dark-text-secondary">Valor Alvo</span>
              <span class="text-lg font-bold text-dark-text-primary">
                {formatCurrency(goal.target_amount)}
              </span>
            </div>
            <div class="flex justify-between">
              <span class="text-sm text-dark-text-secondary">Valor Atual</span>
              <span class="text-lg font-bold text-dark-accent-green">
                {formatCurrency(goal.current_amount)}
              </span>
            </div>
            {#if progress}
              <div class="pt-3 border-t border-dark-bg-tertiary">
                <div class="flex justify-between mb-2">
                  <span class="text-sm text-dark-text-secondary">Valor Restante</span>
                  <span class="text-lg font-bold text-dark-text-primary">
                    {formatCurrency(progress.remaining_amount)}
                  </span>
                </div>
                <div class="flex justify-between">
                  <span class="text-sm text-dark-text-secondary">Progresso</span>
                  <span class="text-lg font-bold text-dark-text-primary">
                    {progress.progress_percentage}%
                  </span>
                </div>
              </div>
            {/if}
          </div>
        </Card>
      </div>

      {#if progress}
        <Card>
          <h2 class="text-xl font-bold text-dark-text-primary mb-4">Progresso de Economia</h2>
          <div class="space-y-4">
            <div>
              <div class="flex justify-between mb-2">
                <span class="text-sm text-dark-text-secondary">Progresso</span>
                <span class="text-lg font-bold text-dark-text-primary">
                  {progress.progress_percentage}%
                </span>
              </div>
              <div class="w-full bg-dark-bg-tertiary rounded-full h-3">
                <div
                  class="bg-dark-accent-green h-3 rounded-full transition-all duration-300"
                  style="width: {progress.progress_percentage}%"
                ></div>
              </div>
            </div>
            <div class="grid grid-cols-1 md:grid-cols-3 gap-4 pt-4 border-t border-dark-bg-tertiary">
              <div>
                <p class="text-sm text-dark-text-secondary">Valor Atual</p>
                <p class="text-2xl font-bold text-dark-accent-green">
                  {formatCurrency(progress.current_amount)}
                </p>
              </div>
              <div>
                <p class="text-sm text-dark-text-secondary">Valor Restante</p>
                <p class="text-2xl font-bold text-dark-text-primary">
                  {formatCurrency(progress.remaining_amount)}
                </p>
              </div>
              <div>
                <p class="text-sm text-dark-text-secondary">Valor Alvo</p>
                <p class="text-2xl font-bold text-dark-text-primary">
                  {formatCurrency(goal.target_amount)}
                </p>
              </div>
            </div>
          </div>
        </Card>
      {/if}

      <Card>
        <h2 class="text-xl font-bold text-dark-text-primary mb-4">Informações Adicionais</h2>
        <div class="grid grid-cols-2 gap-4 text-sm">
          <div>
            <p class="text-dark-text-secondary">Criado em</p>
            <p class="text-dark-text-primary">
              {formatDate(goal.created_at)}
            </p>
          </div>
          <div>
            <p class="text-dark-text-secondary">Atualizado em</p>
            <p class="text-dark-text-primary">
              {formatDate(goal.updated_at)}
            </p>
          </div>
        </div>
      </Card>
    </div>
  {/if}
{/if}

