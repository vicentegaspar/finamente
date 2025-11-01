<!-- Transaction Detail Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Card, Button, Loading, Badge } from '$lib/components/ui';
  import TransactionForm from '$lib/components/forms/TransactionForm.svelte';
  import { getTransaction, updateTransaction, deleteTransaction, markTransactionPaid } from '$lib/api/transactions';
  import { transactionStore } from '$lib/stores';
  import type { Transaction } from '../../../types';
  import type { TransactionUpdate } from '../../../lib/api/transactions';

  interface Props {
    params: Promise<{ id: string }>;
  }

  let { params }: Props = $props();
  let id = $state<string>('');
  let transaction = $state<Transaction | null>(null);
  let loading = $state(true);
  let editing = $state(false);
  let error = $state('');

  $effect(() => {
    params.then((p) => {
      id = p.id;
      loadTransaction();
    });
  });

  async function loadTransaction() {
    if (!id) return;
    
    try {
      loading = true;
      transaction = await getTransaction(id);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao carregar transação';
    } finally {
      loading = false;
    }
  }

  async function handleUpdate(data: TransactionUpdate) {
    if (!id) return;
    
    try {
      const updated = await updateTransaction(id, data);
      transactionStore.update(updated);
      transaction = updated;
      editing = false;
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao atualizar transação';
      throw err;
    }
  }

  async function handleDelete() {
    if (!id || !confirm('Tem certeza que deseja excluir esta transação?')) {
      return;
    }

    try {
      await deleteTransaction(id);
      transactionStore.remove(id);
      window.location.href = '/transactions';
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao excluir transação';
    }
  }

  async function handleMarkPaid() {
    if (!id) return;

    try {
      const updated = await markTransactionPaid(id);
      transactionStore.update(updated);
      transaction = updated;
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
    return new Date(dateString).toLocaleDateString('pt-BR', {
      day: '2-digit',
      month: '2-digit',
      year: 'numeric',
    });
  }

  function formatDateTime(dateString: string) {
    return new Date(dateString).toLocaleString('pt-BR', {
      day: '2-digit',
      month: '2-digit',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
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

  function getRecurrenceLabel(frequency?: string) {
    if (!frequency) return '';
    const labels: Record<string, string> = {
      daily: 'Diária',
      weekly: 'Semanal',
      monthly: 'Mensal',
      yearly: 'Anual',
    };
    return labels[frequency] || frequency;
  }
</script>

{#if loading}
  <div class="flex items-center justify-center py-12">
    <Loading size="lg" />
  </div>
{:else if error && !transaction}
  <Card>
    <p class="text-dark-accent-red">{error}</p>
  </Card>
{:else if transaction}
  {#if editing}
    <TransactionForm
      transaction={transaction}
      onSubmit={handleUpdate}
      onCancel={() => editing = false}
    />
  {:else}
    <div class="space-y-6">
      <div class="flex justify-between items-center">
        <div>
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
          <h1 class="text-3xl font-bold text-dark-text-primary mb-2">
            {transaction.description}
          </h1>
          <p class="text-dark-text-secondary">Detalhes da transação</p>
        </div>
        <div class="flex space-x-2">
          <Button variant="secondary" onclick={() => editing = true}>
            Editar
          </Button>
          {#if transaction.status === 'pending'}
            <Button
              variant="secondary"
              onclick={handleMarkPaid}
              class="!bg-green-500 hover:!bg-green-600"
            >
              Marcar Paga
            </Button>
          {/if}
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
          <h2 class="text-xl font-bold text-dark-text-primary mb-4">Informações Financeiras</h2>
          <div class="space-y-3">
            <div>
              <p class="text-sm text-dark-text-secondary">Valor</p>
              <p class="text-2xl font-bold text-dark-text-primary {transaction.type === 'income' ? 'text-green-500' : 'text-red-500'}">
                {transaction.type === 'income' ? '+' : '-'} {formatCurrency(transaction.value)}
              </p>
            </div>
            <div>
              <p class="text-sm text-dark-text-secondary">Classificação</p>
              <p class="text-lg font-medium text-dark-text-primary">
                {transaction.classification === 'fixed' ? 'Fixa' : 'Variável'}
              </p>
            </div>
            <div>
              <p class="text-sm text-dark-text-secondary">Status</p>
              <Badge class={getStatusColor(transaction.status)}>
                {getStatusLabel(transaction.status)}
              </Badge>
            </div>
          </div>
        </Card>

        <Card>
          <h2 class="text-xl font-bold text-dark-text-primary mb-4">Datas</h2>
          <div class="space-y-3">
            <div>
              <p class="text-sm text-dark-text-secondary">Data de Vencimento</p>
              <p class="text-lg font-medium text-dark-text-primary">
                {formatDate(transaction.due_date)}
              </p>
            </div>
            {#if transaction.paid_date}
              <div>
                <p class="text-sm text-dark-text-secondary">Data de Pagamento</p>
                <p class="text-lg font-medium text-dark-text-primary">
                  {formatDate(transaction.paid_date)}
                </p>
              </div>
            {:else if transaction.status === 'pending'}
              <div>
                <p class="text-sm text-dark-text-secondary">Data de Pagamento</p>
                <p class="text-sm text-dark-text-secondary italic">Ainda não paga</p>
              </div>
            {/if}
          </div>
        </Card>
      </div>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
        <Card>
          <h2 class="text-xl font-bold text-dark-text-primary mb-4">Categoria</h2>
          <div class="space-y-3">
            <div>
              <p class="text-sm text-dark-text-secondary">Categoria</p>
              <p class="text-lg font-medium text-dark-text-primary">
                {transaction.category_id}
              </p>
            </div>
            {#if transaction.subcategory_id}
              <div>
                <p class="text-sm text-dark-text-secondary">Subcategoria</p>
                <p class="text-lg font-medium text-dark-text-primary">
                  {transaction.subcategory_id}
                </p>
              </div>
            {/if}
          </div>
        </Card>

        {#if transaction.is_recurring || transaction.notes || transaction.tags?.length}
          <Card>
            <h2 class="text-xl font-bold text-dark-text-primary mb-4">Informações Adicionais</h2>
            <div class="space-y-3">
              {#if transaction.is_recurring}
                <div>
                  <p class="text-sm text-dark-text-secondary">Recorrência</p>
                  <p class="text-lg font-medium text-dark-text-primary">
                    {getRecurrenceLabel(transaction.recurrence_frequency)}
                  </p>
                </div>
              {/if}
              {#if transaction.notes}
                <div>
                  <p class="text-sm text-dark-text-secondary">Observações</p>
                  <p class="text-lg font-medium text-dark-text-primary whitespace-pre-wrap">
                    {transaction.notes}
                  </p>
                </div>
              {/if}
              {#if transaction.tags && transaction.tags.length > 0}
                <div>
                  <p class="text-sm text-dark-text-secondary mb-2">Tags</p>
                  <div class="flex flex-wrap gap-2">
                    {#each transaction.tags as tag}
                      <Badge variant="info">{tag}</Badge>
                    {/each}
                  </div>
                </div>
              {/if}
            </div>
          </Card>
        {/if}
      </div>

      <Card>
        <h2 class="text-xl font-bold text-dark-text-primary mb-4">Informações do Sistema</h2>
        <div class="grid grid-cols-2 gap-4 text-sm">
          <div>
            <p class="text-dark-text-secondary">Criado em</p>
            <p class="text-dark-text-primary">
              {formatDateTime(transaction.created_at)}
            </p>
          </div>
          <div>
            <p class="text-dark-text-secondary">Atualizado em</p>
            <p class="text-dark-text-primary">
              {formatDateTime(transaction.updated_at)}
            </p>
          </div>
        </div>
      </Card>
    </div>
  {/if}
{/if}

