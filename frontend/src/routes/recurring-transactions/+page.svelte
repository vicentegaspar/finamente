<!-- Recurring Transactions List Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Card, Button, Loading, Badge } from '$lib/components/ui';
  import {
    getRecurringTransactions,
    deleteRecurringTransaction,
    pauseRecurringTransaction,
    resumeRecurringTransaction,
  } from '$lib/api/recurring_transactions';
  import { recurringTransactionStore } from '$lib/stores';
  import type { RecurringTransaction } from '../../types';

  let recurringTransactions = $state<RecurringTransaction[]>([]);
  let loading = $state(true);
  let error = $state('');
  let statusFilter = $state<string>('');
  let walletFilter = $state<string>('');

  $effect(() => {
    recurringTransactionStore.subscribe((recurringTransactionsList) => {
      recurringTransactions = recurringTransactionsList;
    });
  });

  onMount(async () => {
    await loadRecurringTransactions();
  });

  async function loadRecurringTransactions() {
    try {
      loading = true;
      const params: { status?: string; wallet_id?: string } = {};
      if (statusFilter) {
        params.status = statusFilter;
      }
      if (walletFilter) {
        params.wallet_id = walletFilter;
      }
      const recurringTransactionsList = await getRecurringTransactions(params);
      recurringTransactionStore.set(recurringTransactionsList);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao carregar transações recorrentes';
    } finally {
      loading = false;
    }
  }

  async function handleDelete(id: string) {
    if (!confirm('Tem certeza que deseja excluir esta transação recorrente?')) {
      return;
    }

    try {
      await deleteRecurringTransaction(id);
      recurringTransactionStore.remove(id);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao excluir transação recorrente';
    }
  }

  async function handlePause(id: string) {
    try {
      const updated = await pauseRecurringTransaction(id);
      recurringTransactionStore.update(updated);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao pausar transação recorrente';
    }
  }

  async function handleResume(id: string) {
    try {
      const updated = await resumeRecurringTransaction(id);
      recurringTransactionStore.update(updated);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao retomar transação recorrente';
    }
  }

  function getFrequencyLabel(frequency: string) {
    const labels: Record<string, string> = {
      daily: 'Diária',
      weekly: 'Semanal',
      monthly: 'Mensal',
      yearly: 'Anual',
    };
    return labels[frequency] || frequency;
  }

  function getStatusLabel(status: string) {
    const labels: Record<string, string> = {
      active: 'Ativa',
      paused: 'Pausada',
      cancelled: 'Cancelada',
    };
    return labels[status] || status;
  }

  function getStatusColor(status: string) {
    const colors: Record<string, string> = {
      active: 'bg-green-500',
      paused: 'bg-yellow-500',
      cancelled: 'bg-red-500',
    };
    return colors[status] || 'bg-gray-500';
  }

  function getTypeLabel(type: string) {
    const labels: Record<string, string> = {
      income: 'Receita',
      expense: 'Despesa',
    };
    return labels[type] || type;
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
      <h1 class="text-3xl font-bold text-dark-text-primary mb-2">Transações Recorrentes</h1>
      <p class="text-dark-text-secondary">Gerencie suas transações que se repetem automaticamente</p>
    </div>
    <Button
      variant="primary"
      onclick={() => (window.location.href = '/recurring-transactions/new')}
    >
      + Nova Transação Recorrente
    </Button>
  </div>

  <!-- Filters -->
  <div class="flex gap-4 items-center flex-wrap">
    <div class="flex gap-2">
      <Button
        variant={statusFilter === '' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => {
          statusFilter = '';
          await loadRecurringTransactions();
        }}
      >
        Todas
      </Button>
      <Button
        variant={statusFilter === 'active' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => {
          statusFilter = 'active';
          await loadRecurringTransactions();
        }}
      >
        Ativas
      </Button>
      <Button
        variant={statusFilter === 'paused' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => {
          statusFilter = 'paused';
          await loadRecurringTransactions();
        }}
      >
        Pausadas
      </Button>
      <Button
        variant={statusFilter === 'cancelled' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => {
          statusFilter = 'cancelled';
          await loadRecurringTransactions();
        }}
      >
        Canceladas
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
  {:else if recurringTransactions.length === 0}
    <Card>
      <div class="text-center py-12">
        <p class="text-dark-text-secondary mb-4">Nenhuma transação recorrente cadastrada</p>
        <Button
          variant="primary"
          onclick={() => (window.location.href = '/recurring-transactions/new')}
        >
          Criar Primeira Transação Recorrente
        </Button>
      </div>
    </Card>
  {:else}
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      {#each recurringTransactions as recurringTransaction}
        <Card hover>
          <div class="space-y-4">
            <div class="flex justify-between items-start">
              <div>
                <h3 class="text-xl font-bold text-dark-text-primary">
                  {recurringTransaction.description}
                </h3>
                <p class="text-sm text-dark-text-secondary mt-1">
                  {getTypeLabel(recurringTransaction.type)}
                </p>
              </div>
              <div class="flex flex-col gap-2">
                <Badge class={getStatusColor(recurringTransaction.status)}>
                  {getStatusLabel(recurringTransaction.status)}
                </Badge>
                <Badge class="bg-blue-500">{getFrequencyLabel(recurringTransaction.frequency)}</Badge>
              </div>
            </div>

            <div class="space-y-2">
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Valor:</span>
                <span class="font-medium text-dark-text-primary">
                  {formatCurrency(recurringTransaction.value)}
                </span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Início:</span>
                <span class="font-medium text-dark-text-primary">
                  {formatDate(recurringTransaction.start_date)}
                </span>
              </div>
              {#if recurringTransaction.end_date}
                <div class="flex justify-between text-sm">
                  <span class="text-dark-text-secondary">Término:</span>
                  <span class="font-medium text-dark-text-primary">
                    {formatDate(recurringTransaction.end_date)}
                  </span>
                </div>
              {/if}
              {#if recurringTransaction.next_due_date}
                <div class="flex justify-between text-sm">
                  <span class="text-dark-text-secondary">Próxima Ocorrência:</span>
                  <span class="font-medium text-dark-text-primary">
                    {formatDate(recurringTransaction.next_due_date)}
                  </span>
                </div>
              {/if}
              {#if recurringTransaction.last_generated_date}
                <div class="flex justify-between text-sm">
                  <span class="text-dark-text-secondary">Última Geração:</span>
                  <span class="font-medium text-dark-text-primary">
                    {formatDate(recurringTransaction.last_generated_date)}
                  </span>
                </div>
              {/if}
            </div>

            <div class="flex items-center justify-between pt-4 border-t border-dark-bg-tertiary">
              <div class="flex space-x-2 flex-wrap gap-2">
                <Button
                  variant="ghost"
                  size="sm"
                  onclick={() =>
                    (window.location.href = `/recurring-transactions/${recurringTransaction.id}`)
                  }
                >
                  Ver
                </Button>
                {#if recurringTransaction.status === 'active'}
                  <Button
                    variant="ghost"
                    size="sm"
                    onclick={() => handlePause(recurringTransaction.id)}
                  >
                    Pausar
                  </Button>
                {:else if recurringTransaction.status === 'paused'}
                  <Button
                    variant="ghost"
                    size="sm"
                    onclick={() => handleResume(recurringTransaction.id)}
                  >
                    Retomar
                  </Button>
                {/if}
                <Button
                  variant="danger"
                  size="sm"
                  onclick={() => handleDelete(recurringTransaction.id)}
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

