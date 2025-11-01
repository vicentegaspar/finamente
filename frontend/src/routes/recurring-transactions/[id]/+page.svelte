<!-- Recurring Transaction Detail Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Card, Button, Loading, Badge } from '$lib/components/ui';
  import RecurringTransactionForm from '$lib/components/forms/RecurringTransactionForm.svelte';
  import {
    getRecurringTransaction,
    updateRecurringTransaction,
    deleteRecurringTransaction,
    pauseRecurringTransaction,
    resumeRecurringTransaction,
    getRecurringTransactionOccurrences,
    generateRecurringTransactions,
  } from '$lib/api/recurring_transactions';
  import { recurringTransactionStore } from '$lib/stores';
  import type { RecurringTransaction } from '../../../types';
  import type { RecurringTransactionUpdate } from '../../../lib/api/recurring_transactions';
  import type { RecurringTransactionOccurrencesResponse } from '../../../types';

  interface Props {
    params: Promise<{ id: string }>;
  }

  let { params }: Props = $props();
  let id = $state<string>('');
  let recurringTransaction = $state<RecurringTransaction | null>(null);
  let occurrences = $state<RecurringTransactionOccurrencesResponse | null>(null);
  let loading = $state(true);
  let loadingOccurrences = $state(false);
  let generating = $state(false);
  let editing = $state(false);
  let error = $state('');

  $effect(() => {
    params.then((p) => {
      id = p.id;
      loadRecurringTransaction();
      loadOccurrences();
    });
  });

  async function loadRecurringTransaction() {
    if (!id) return;

    try {
      loading = true;
      recurringTransaction = await getRecurringTransaction(id);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao carregar transação recorrente';
    } finally {
      loading = false;
    }
  }

  async function loadOccurrences() {
    if (!id) return;

    try {
      loadingOccurrences = true;
      occurrences = await getRecurringTransactionOccurrences(id, { limit: 10 });
    } catch (err: any) {
      console.error('Erro ao carregar ocorrências:', err);
    } finally {
      loadingOccurrences = false;
    }
  }

  async function handleUpdate(data: RecurringTransactionUpdate) {
    if (!id) return;

    try {
      const updated = await updateRecurringTransaction(id, data);
      recurringTransactionStore.update(updated);
      recurringTransaction = updated;
      editing = false;
      await loadOccurrences();
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao atualizar transação recorrente';
      throw err;
    }
  }

  async function handleDelete() {
    if (!id || !confirm('Tem certeza que deseja excluir esta transação recorrente?')) {
      return;
    }

    try {
      await deleteRecurringTransaction(id);
      recurringTransactionStore.remove(id);
      window.location.href = '/recurring-transactions';
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao excluir transação recorrente';
    }
  }

  async function handlePause() {
    if (!id) return;

    try {
      const updated = await pauseRecurringTransaction(id);
      recurringTransactionStore.update(updated);
      recurringTransaction = updated;
      await loadOccurrences();
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao pausar transação recorrente';
    }
  }

  async function handleResume() {
    if (!id) return;

    try {
      const updated = await resumeRecurringTransaction(id);
      recurringTransactionStore.update(updated);
      recurringTransaction = updated;
      await loadOccurrences();
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao retomar transação recorrente';
    }
  }

  async function handleGenerate() {
    if (!id) return;

    try {
      generating = true;
      await generateRecurringTransactions(id, { months_ahead: 3 });
      await loadOccurrences();
      await loadRecurringTransaction();
      alert('Transações geradas com sucesso!');
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao gerar transações';
    } finally {
      generating = false;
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

  function getClassificationLabel(classification: string) {
    const labels: Record<string, string> = {
      fixed: 'Fixa',
      variable: 'Variável',
    };
    return labels[classification] || classification;
  }
</script>

<div class="space-y-6">
  {#if loading}
    <div class="flex items-center justify-center py-12">
      <Loading size="lg" />
    </div>
  {:else if error}
    <Card>
      <p class="text-dark-accent-red">{error}</p>
    </Card>
  {:else if !recurringTransaction}
    <Card>
      <p class="text-dark-text-secondary">Transação recorrente não encontrada</p>
    </Card>
  {:else if editing}
    <div>
      <Button variant="ghost" onclick={() => (editing = false)} class="mb-4">
        ← Voltar
      </Button>
      <RecurringTransactionForm
        recurringTransaction={recurringTransaction}
        onSubmit={handleUpdate}
        onCancel={() => (editing = false)}
      />
    </div>
  {:else}
    <div class="flex justify-between items-center mb-6">
      <div>
        <h1 class="text-3xl font-bold text-dark-text-primary mb-2">
          {recurringTransaction.description}
        </h1>
        <div class="flex gap-2">
          <Badge class={getStatusColor(recurringTransaction.status)}>
            {getStatusLabel(recurringTransaction.status)}
          </Badge>
          <Badge class="bg-blue-500">
            {getFrequencyLabel(recurringTransaction.frequency)}
          </Badge>
          <Badge>{getTypeLabel(recurringTransaction.type)}</Badge>
          <Badge>{getClassificationLabel(recurringTransaction.classification)}</Badge>
        </div>
      </div>
      <div class="flex gap-2">
        {#if recurringTransaction.status === 'active'}
          <Button variant="ghost" onclick={handlePause}>Pausar</Button>
        {:else if recurringTransaction.status === 'paused'}
          <Button variant="ghost" onclick={handleResume}>Retomar</Button>
        {/if}
        <Button variant="ghost" onclick={() => (editing = true)}>Editar</Button>
        <Button variant="danger" onclick={handleDelete}>Excluir</Button>
      </div>
    </div>

    <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
      <Card>
        <h2 class="text-xl font-bold text-dark-text-primary mb-4">Informações Gerais</h2>
        <div class="space-y-3">
          <div class="flex justify-between">
            <span class="text-dark-text-secondary">Valor:</span>
            <span class="font-medium text-dark-text-primary">
              {formatCurrency(recurringTransaction.value)}
            </span>
          </div>
          <div class="flex justify-between">
            <span class="text-dark-text-secondary">Data de Início:</span>
            <span class="font-medium text-dark-text-primary">
              {formatDate(recurringTransaction.start_date)}
            </span>
          </div>
          {#if recurringTransaction.end_date}
            <div class="flex justify-between">
              <span class="text-dark-text-secondary">Data de Término:</span>
              <span class="font-medium text-dark-text-primary">
                {formatDate(recurringTransaction.end_date)}
              </span>
            </div>
          {/if}
          {#if recurringTransaction.next_due_date}
            <div class="flex justify-between">
              <span class="text-dark-text-secondary">Próxima Ocorrência:</span>
              <span class="font-medium text-dark-text-primary">
                {formatDate(recurringTransaction.next_due_date)}
              </span>
            </div>
          {/if}
          {#if recurringTransaction.last_generated_date}
            <div class="flex justify-between">
              <span class="text-dark-text-secondary">Última Geração:</span>
              <span class="font-medium text-dark-text-primary">
                {formatDate(recurringTransaction.last_generated_date)}
              </span>
            </div>
          {/if}
          {#if recurringTransaction.day_of_month}
            <div class="flex justify-between">
              <span class="text-dark-text-secondary">Dia do Mês:</span>
              <span class="font-medium text-dark-text-primary">
                {recurringTransaction.day_of_month}
              </span>
            </div>
          {/if}
          {#if recurringTransaction.day_of_week !== undefined}
            <div class="flex justify-between">
              <span class="text-dark-text-secondary">Dia da Semana:</span>
              <span class="font-medium text-dark-text-primary">
                {['Segunda', 'Terça', 'Quarta', 'Quinta', 'Sexta', 'Sábado', 'Domingo'][
                  recurringTransaction.day_of_week
                ]}
              </span>
            </div>
          {/if}
        </div>
      </Card>

      <Card>
        <h2 class="text-xl font-bold text-dark-text-primary mb-4">Ações</h2>
        <div class="space-y-3">
          <Button variant="primary" onclick={handleGenerate} disabled={generating}>
            {generating ? 'Gerando...' : 'Gerar Transações (3 meses)'}
          </Button>
          <p class="text-sm text-dark-text-secondary">
            Gera transações automaticamente baseadas nesta recorrência
          </p>
        </div>
      </Card>
    </div>

    {#if recurringTransaction.notes}
      <Card>
        <h2 class="text-xl font-bold text-dark-text-primary mb-4">Observações</h2>
        <p class="text-dark-text-secondary whitespace-pre-wrap">{recurringTransaction.notes}</p>
      </Card>
    {/if}

    <Card>
      <div class="flex justify-between items-center mb-4">
        <h2 class="text-xl font-bold text-dark-text-primary">Próximas Ocorrências</h2>
        {#if loadingOccurrences}
          <Loading size="sm" />
        {/if}
      </div>
      {#if occurrences && occurrences.occurrences.length > 0}
        <div class="space-y-2">
          {#each occurrences.occurrences as occurrence}
            <div
              class="flex justify-between items-center p-3 bg-dark-bg-secondary rounded-lg border border-dark-bg-tertiary"
            >
              <div>
                <span class="font-medium text-dark-text-primary">
                  {formatDate(occurrence.due_date)}
                </span>
                <span class="ml-4 text-dark-text-secondary">{occurrence.description}</span>
              </div>
              <div class="flex items-center gap-4">
                <span class="font-medium text-dark-text-primary">
                  {formatCurrency(occurrence.value)}
                </span>
                {#if occurrence.will_be_generated}
                  <Badge class="bg-yellow-500">Será gerada</Badge>
                {:else}
                  <Badge class="bg-green-500">Já gerada</Badge>
                {/if}
              </div>
            </div>
          {/each}
        </div>
      {:else}
        <p class="text-dark-text-secondary">Nenhuma ocorrência futura encontrada</p>
      {/if}
    </Card>
  {/if}
</div>

