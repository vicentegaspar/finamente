<!-- Budget Detail Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Card, Button, Loading, Badge } from '$lib/components/ui';
  import { getBudget, updateBudget, deleteBudget } from '$lib/api/budgets';
  import { budgetStore, budgetWithSpentStore } from '$lib/stores';
  import BudgetForm from '$lib/components/forms/BudgetForm.svelte';
  import type { BudgetWithSpent, BudgetUpdate } from '$lib/api/budgets';

  interface Props {
    data: { params: { id: string } };
  }

  let { data }: Props = $props();

  let budget = $state<BudgetWithSpent | null>(null);
  let loading = $state(true);
  let error = $state('');
  let editing = $state(false);

  $effect(() => {
    budgetWithSpentStore.subscribe((budgetData) => {
      budget = budgetData;
    });
  });

  onMount(async () => {
    await loadBudget();
  });

  async function loadBudget() {
    try {
      loading = true;
      const budgetData = await getBudget(data.params.id);
      budgetWithSpentStore.set(budgetData);
      budget = budgetData;
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao carregar orçamento';
    } finally {
      loading = false;
    }
  }

  async function handleUpdate(updateData: BudgetUpdate) {
    try {
      const updatedBudget = await updateBudget(data.params.id, updateData);
      budgetWithSpentStore.set(updatedBudget as any);
      editing = false;
      await loadBudget();
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao atualizar orçamento';
    }
  }

  async function handleDelete() {
    if (!confirm('Tem certeza que deseja excluir este orçamento?')) {
      return;
    }

    try {
      await deleteBudget(data.params.id);
      window.location.href = '/budgets';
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

  function getPercentageColor(percentage: number) {
    if (percentage >= 100) return 'text-red-500';
    if (percentage >= 80) return 'text-yellow-500';
    return 'text-green-500';
  }
</script>

<div class="space-y-6">
  <div class="flex justify-between items-center">
    <div>
      <h1 class="text-3xl font-bold text-dark-text-primary mb-2">Detalhes do Orçamento</h1>
      <p class="text-dark-text-secondary">Visualize e gerencie seu orçamento</p>
    </div>
    {#if !editing}
      <div class="flex gap-2">
        <Button variant="primary" onclick={() => editing = true}>
          Editar
        </Button>
        <Button variant="danger" onclick={handleDelete}>
          Excluir
        </Button>
      </div>
    {/if}
  </div>

  {#if loading}
    <div class="flex items-center justify-center py-12">
      <Loading size="lg" />
    </div>
  {:else if error}
    <Card>
      <p class="text-dark-accent-red">{error}</p>
    </Card>
  {:else if !budget}
    <Card>
      <p class="text-dark-text-secondary">Orçamento não encontrado</p>
    </Card>
  {:else if editing}
    <BudgetForm
      budget={budget}
      onSubmit={handleUpdate}
      onCancel={() => editing = false}
    />
  {:else}
    <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
      <!-- Main Info -->
      <div class="lg:col-span-2 space-y-6">
        <Card>
          <div class="space-y-4">
            <div class="flex justify-between items-start">
              <div>
                <h2 class="text-2xl font-bold text-dark-text-primary">{budget.name}</h2>
                {#if budget.description}
                  <p class="text-dark-text-secondary mt-2">{budget.description}</p>
                {/if}
              </div>
              <Badge class={getStatusColor(budget.status)}>
                {getStatusLabel(budget.status)}
              </Badge>
            </div>

            <div class="grid grid-cols-2 gap-4 pt-4 border-t border-dark-bg-tertiary">
              <div>
                <p class="text-sm text-dark-text-secondary mb-1">Período</p>
                <p class="font-medium text-dark-text-primary">
                  {getPeriodLabel(budget.period)}
                </p>
              </div>
              <div>
                <p class="text-sm text-dark-text-secondary mb-1">Valor Orçado</p>
                <p class="font-medium text-dark-text-primary">
                  {formatCurrency(budget.amount)}
                </p>
              </div>
              <div>
                <p class="text-sm text-dark-text-secondary mb-1">Data Início</p>
                <p class="font-medium text-dark-text-primary">
                  {formatDate(budget.start_date)}
                </p>
              </div>
              <div>
                <p class="text-sm text-dark-text-secondary mb-1">Data Fim</p>
                <p class="font-medium text-dark-text-primary">
                  {formatDate(budget.end_date)}
                </p>
              </div>
              {#if budget.alert_threshold}
                <div>
                  <p class="text-sm text-dark-text-secondary mb-1">Alerta em</p>
                  <p class="font-medium text-dark-text-primary">
                    {budget.alert_threshold}%
                  </p>
                </div>
              {/if}
            </div>
          </div>
        </Card>
      </div>

      <!-- Spending Info -->
      <div class="space-y-6">
        <Card>
          <h3 class="text-lg font-bold text-dark-text-primary mb-4">Gastos</h3>
          <div class="space-y-4">
            <div>
              <div class="flex justify-between mb-2">
                <span class="text-sm text-dark-text-secondary">Valor Gasto</span>
                <span class="font-medium text-dark-text-primary">
                  {formatCurrency(budget.spent_amount)}
                </span>
              </div>
              <div class="w-full bg-dark-bg-tertiary rounded-full h-2">
                <div
                  class="bg-blue-500 h-2 rounded-full transition-all"
                  style="width: {Math.min(budget.percentage_used, 100)}%"
                ></div>
              </div>
              <p class="text-xs text-dark-text-secondary mt-1">
                {budget.percentage_used.toFixed(1)}% utilizado
              </p>
            </div>

            <div class="pt-4 border-t border-dark-bg-tertiary space-y-2">
              <div class="flex justify-between">
                <span class="text-sm text-dark-text-secondary">Restante</span>
                <span class="font-medium {getPercentageColor(budget.percentage_used)}">
                  {formatCurrency(budget.remaining_amount)}
                </span>
              </div>
              {#if budget.is_exceeded}
                <Badge variant="danger" class="w-full justify-center">
                  Orçamento Excedido
                </Badge>
              {:else if budget.should_alert}
                <Badge variant="warning" class="w-full justify-center">
                  Alerta de Limite
                </Badge>
              {/if}
            </div>
          </div>
        </Card>
      </div>
    </div>
  {/if}
</div>

