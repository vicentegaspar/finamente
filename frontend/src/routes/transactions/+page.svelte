<!-- Transactions List Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Card, Button, Loading, Badge, Select, Input } from '$lib/components/ui';
  import { getTransactions, deleteTransaction, markTransactionPaid } from '$lib/api/transactions';
  import { apiClient } from '$lib/api/client';
  import { transactionStore } from '$lib/stores';
  import type { Transaction, Wallet } from '../../types';

  let transactions = $state<Transaction[]>([]);
  let loading = $state(true);
  let error = $state('');

  // Filters
  let typeFilter = $state<string>('');
  let statusFilter = $state<string>('');
  let walletFilter = $state<string>('');
  let startDate = $state<string>('');
  let endDate = $state<string>('');
  let wallets = $state<Wallet[]>([]);

  $effect(() => {
    transactionStore.subscribe((trans) => {
      transactions = trans;
    });
  });

  onMount(async () => {
    await Promise.all([loadTransactions(), loadWallets()]);
  });

  async function loadWallets() {
    try {
      const response = await apiClient.get<Wallet[]>('/wallets');
      wallets = response.data;
    } catch (err) {
      console.error('Erro ao carregar carteiras:', err);
    }
  }

  async function loadTransactions() {
    try {
      loading = true;
      const filters: any = {};
      if (typeFilter) filters.type = typeFilter;
      if (statusFilter) filters.status = statusFilter;
      if (walletFilter) filters.wallet_id = walletFilter;
      if (startDate) filters.start_date = startDate;
      if (endDate) filters.end_date = endDate;

      const trans = await getTransactions(filters);
      transactionStore.set(trans);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao carregar transações';
    } finally {
      loading = false;
    }
  }

  function applyFilters() {
    loadTransactions();
  }

  async function handleDelete(id: string) {
    if (!confirm('Tem certeza que deseja excluir esta transação?')) {
      return;
    }

    try {
      await deleteTransaction(id);
      transactionStore.remove(id);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao excluir transação';
    }
  }

  async function handleMarkPaid(id: string) {
    try {
      const updated = await markTransactionPaid(id);
      transactionStore.update(updated);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao marcar transação como paga';
    }
  }

  function formatCurrency(value: number) {
    return new Intl.NumberFormat('pt-BR', {
      style: 'currency',
      currency: 'BRL',
    }).format(value);
  }

  function formatDate(dateString: string) {
    return new Date(dateString).toLocaleDateString('pt-BR');
  }

  function getTypeColor(type: string) {
    return type === 'income' ? 'bg-green-500' : 'bg-red-500';
  }

  function getStatusColor(status: string) {
    const colors: Record<string, string> = {
      pending: 'bg-yellow-500',
      paid: 'bg-green-500',
      overdue: 'bg-red-500',
      cancelled: 'bg-gray-500',
    };
    return colors[status] || 'bg-gray-500';
  }

  function getStatusLabel(status: string) {
    const labels: Record<string, string> = {
      pending: 'Pendente',
      paid: 'Paga',
      overdue: 'Vencida',
      cancelled: 'Cancelada',
    };
    return labels[status] || status;
  }

  const typeOptions = [
    { value: '', label: 'Todos' },
    { value: 'income', label: 'Receita' },
    { value: 'expense', label: 'Despesa' },
  ];

  const statusOptions = [
    { value: '', label: 'Todos' },
    { value: 'pending', label: 'Pendente' },
    { value: 'paid', label: 'Paga' },
    { value: 'overdue', label: 'Vencida' },
    { value: 'cancelled', label: 'Cancelada' },
  ];

  const walletOptions = [
    { value: '', label: 'Todas' },
    ...wallets.map((w) => ({ value: w.id, label: w.name })),
  ];
</script>

<div class="space-y-6">
  <div class="flex justify-between items-center">
    <div>
      <h1 class="text-3xl font-bold text-dark-text-primary mb-2">Transações</h1>
      <p class="text-dark-text-secondary">Gerencie suas transações financeiras</p>
    </div>
    <Button variant="primary" onclick={() => window.location.href = '/transactions/new'}>
      + Nova Transação
    </Button>
  </div>

  <!-- Filters -->
  <Card>
    <div class="space-y-4">
      <div class="grid grid-cols-1 md:grid-cols-5 gap-4">
        <Select
          label="Tipo"
          bind:value={typeFilter}
          options={typeOptions}
        />
        <Select
          label="Status"
          bind:value={statusFilter}
          options={statusOptions}
        />
        <Select
          label="Carteira"
          bind:value={walletFilter}
          options={walletOptions}
        />
        <Input
          label="Data Inicial"
          bind:value={startDate}
          type="date"
        />
        <Input
          label="Data Final"
          bind:value={endDate}
          type="date"
        />
      </div>
      <div class="flex justify-end">
        <Button variant="secondary" onclick={applyFilters} disabled={loading}>
          Aplicar Filtros
        </Button>
      </div>
    </div>
  </Card>

  {#if loading}
    <div class="flex items-center justify-center py-12">
      <Loading size="lg" />
    </div>
  {:else if error}
    <Card>
      <p class="text-dark-accent-red">{error}</p>
    </Card>
  {:else if transactions.length === 0}
    <Card>
      <div class="text-center py-12">
        <p class="text-dark-text-secondary mb-4">Nenhuma transação encontrada</p>
        <Button variant="primary" onclick={() => window.location.href = '/transactions/new'}>
          Criar Primeira Transação
        </Button>
      </div>
    </Card>
  {:else}
    <div class="space-y-4">
      {#each transactions as transaction}
        <Card hover>
          <div class="flex justify-between items-start">
            <div class="flex-1">
              <div class="flex items-center gap-3 mb-2">
                <Badge class={getTypeColor(transaction.type)}>
                  {transaction.type === 'income' ? 'Receita' : 'Despesa'}
                </Badge>
                <Badge class={getStatusColor(transaction.status)}>
                  {getStatusLabel(transaction.status)}
                </Badge>
                {#if transaction.is_recurring}
                  <Badge variant="default">Recorrente</Badge>
                {/if}
              </div>
              <h3 class="text-xl font-bold text-dark-text-primary mb-1">
                {transaction.description}
              </h3>
              <div class="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm mt-3">
                <div>
                  <span class="text-dark-text-secondary">Valor:</span>
                  <p class="font-medium text-dark-text-primary {transaction.type === 'income' ? 'text-green-500' : 'text-red-500'}">
                    {transaction.type === 'income' ? '+' : '-'} {formatCurrency(transaction.value)}
                  </p>
                </div>
                <div>
                  <span class="text-dark-text-secondary">Vencimento:</span>
                  <p class="font-medium text-dark-text-primary">
                    {formatDate(transaction.due_date)}
                  </p>
                </div>
                {#if transaction.paid_date}
                  <div>
                    <span class="text-dark-text-secondary">Pagamento:</span>
                    <p class="font-medium text-dark-text-primary">
                      {formatDate(transaction.paid_date)}
                    </p>
                  </div>
                {/if}
                <div>
                  <span class="text-dark-text-secondary">Classificação:</span>
                  <p class="font-medium text-dark-text-primary">
                    {transaction.classification === 'fixed' ? 'Fixa' : 'Variável'}
                  </p>
                </div>
              </div>
              {#if transaction.notes}
                <p class="text-sm text-dark-text-secondary mt-2">{transaction.notes}</p>
              {/if}
              {#if transaction.recurrence_frequency}
                <p class="text-xs text-dark-text-secondary mt-2">
                  Recorrência: {transaction.recurrence_frequency === 'daily' ? 'Diária' : 
                    transaction.recurrence_frequency === 'weekly' ? 'Semanal' :
                    transaction.recurrence_frequency === 'monthly' ? 'Mensal' : 'Anual'}
                </p>
              {/if}
            </div>
            <div class="flex flex-col space-y-2 ml-4">
              <Button
                variant="ghost"
                size="sm"
                onclick={() => window.location.href = `/transactions/${transaction.id}`}
              >
                Ver
              </Button>
              {#if transaction.status === 'pending'}
                <Button
                  variant="secondary"
                  size="sm"
                  onclick={() => handleMarkPaid(transaction.id)}
                  class="!bg-green-500 hover:!bg-green-600"
                >
                  Marcar Paga
                </Button>
              {/if}
              <Button
                variant="danger"
                size="sm"
                onclick={() => handleDelete(transaction.id)}
              >
                Excluir
              </Button>
            </div>
          </div>
        </Card>
      {/each}
    </div>
  {/if}
</div>

