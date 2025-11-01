<!-- Debt Detail Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Card, Button, Loading, Badge } from '$lib/components/ui';
  import DebtForm from '$lib/components/forms/DebtForm.svelte';
  import { getDebt, updateDebt, deleteDebt, getDebtProgress, getTotalPaid, getRemainingAmount } from '$lib/api/debts';
  import { debtStore } from '$lib/stores';
  import type { Debt } from '../../../types';
  import type { DebtUpdate } from '../../../lib/api/debts';

  interface Props {
    params: Promise<{ id: string }>;
  }

  let { params }: Props = $props();
  let id = $state<string>('');
  let debt = $state<Debt | null>(null);
  let progress = $state<{ progress_percentage: number; total_paid: number; remaining_amount: number } | null>(null);
  let loading = $state(true);
  let editing = $state(false);
  let error = $state('');

  $effect(() => {
    params.then((p) => {
      id = p.id;
      loadDebt();
    });
  });

  async function loadDebt() {
    if (!id) return;
    
    try {
      loading = true;
      debt = await getDebt(id);
      
      try {
        const [progressData, totalPaidData, remainingData] = await Promise.all([
          getDebtProgress(id),
          getTotalPaid(id),
          getRemainingAmount(id),
        ]);
        progress = {
          progress_percentage: progressData.progress_percentage,
          total_paid: totalPaidData.total_paid,
          remaining_amount: remainingData.remaining_amount,
        };
      } catch {
        // If API fails, calculate manually
        if (debt) {
          const remaining = Math.max(0, debt.total_amount - debt.current_balance);
          const totalPaid = debt.total_amount - debt.current_balance;
          const progressPercentage = debt.total_amount === 0 ? 0 : Math.round(((debt.total_amount - debt.current_balance) / debt.total_amount) * 100);
          progress = {
            progress_percentage: progressPercentage,
            total_paid: totalPaid,
            remaining_amount: remaining,
          };
        }
      }
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao carregar dívida';
    } finally {
      loading = false;
    }
  }

  async function handleUpdate(data: DebtUpdate) {
    if (!id) return;
    
    try {
      const updated = await updateDebt(id, data);
      debtStore.update(updated);
      debt = updated;
      editing = false;
      
      // Reload progress
      try {
        const [progressData, totalPaidData, remainingData] = await Promise.all([
          getDebtProgress(id),
          getTotalPaid(id),
          getRemainingAmount(id),
        ]);
        progress = {
          progress_percentage: progressData.progress_percentage,
          total_paid: totalPaidData.total_paid,
          remaining_amount: remainingData.remaining_amount,
        };
      } catch {
        if (debt) {
          const remaining = Math.max(0, debt.total_amount - debt.current_balance);
          const totalPaid = debt.total_amount - debt.current_balance;
          const progressPercentage = debt.total_amount === 0 ? 0 : Math.round(((debt.total_amount - debt.current_balance) / debt.total_amount) * 100);
          progress = {
            progress_percentage: progressPercentage,
            total_paid: totalPaid,
            remaining_amount: remaining,
          };
        }
      }
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao atualizar dívida';
      throw err;
    }
  }

  async function handleDelete() {
    if (!id || !confirm('Tem certeza que deseja excluir esta dívida?')) {
      return;
    }

    try {
      await deleteDebt(id);
      debtStore.remove(id);
      window.location.href = '/debts';
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao excluir dívida';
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

  function getDebtTypeLabel(type: string) {
    const labels: Record<string, string> = {
      loan: 'Empréstimo',
      credit_card: 'Cartão de Crédito',
      personal: 'Pessoal',
      mortgage: 'Hipoteca',
      student_loan: 'Empréstimo Estudantil',
      car_loan: 'Financiamento de Carro',
      other: 'Outro',
    };
    return labels[type] || type;
  }

  function getStatusColor(status: string) {
    const colors: Record<string, string> = {
      active: 'bg-yellow-500',
      paid: 'bg-green-500',
      defaulted: 'bg-red-500',
      settled: 'bg-blue-500',
      in_collection: 'bg-orange-500',
    };
    return colors[status] || 'bg-gray-500';
  }

  function getStatusLabel(status: string) {
    const labels: Record<string, string> = {
      active: 'Ativa',
      paid: 'Paga',
      defaulted: 'Inadimplente',
      settled: 'Quitada',
      in_collection: 'Em Cobrança',
    };
    return labels[status] || status;
  }

  function getPaymentFrequencyLabel(frequency?: string) {
    if (!frequency) return '-';
    const labels: Record<string, string> = {
      weekly: 'Semanal',
      biweekly: 'Quinzenal',
      monthly: 'Mensal',
      quarterly: 'Trimestral',
      yearly: 'Anual',
      one_time: 'Única vez',
    };
    return labels[frequency] || frequency;
  }
</script>

{#if loading}
  <div class="flex items-center justify-center py-12">
    <Loading size="lg" />
  </div>
{:else if error && !debt}
  <Card>
    <p class="text-dark-accent-red">{error}</p>
  </Card>
{:else if debt}
  {#if editing}
    <DebtForm
      debt={debt}
      onSubmit={handleUpdate}
      onCancel={() => editing = false}
    />
  {:else}
    <div class="space-y-6">
      <div class="flex justify-between items-center">
        <div>
          <h1 class="text-3xl font-bold text-dark-text-primary mb-2">{debt.name}</h1>
          <p class="text-dark-text-secondary">Detalhes da dívida</p>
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
          <h2 class="text-xl font-bold text-dark-text-primary mb-4">Informações da Dívida</h2>
          <div class="space-y-3">
            <div>
              <p class="text-sm text-dark-text-secondary">Nome</p>
              <p class="text-lg font-medium text-dark-text-primary">{debt.name}</p>
            </div>
            {#if debt.description}
              <div>
                <p class="text-sm text-dark-text-secondary">Descrição</p>
                <p class="text-lg font-medium text-dark-text-primary">{debt.description}</p>
              </div>
            {/if}
            <div>
              <p class="text-sm text-dark-text-secondary">Credor</p>
              <p class="text-lg font-medium text-dark-text-primary">{debt.creditor_name}</p>
            </div>
            <div>
              <p class="text-sm text-dark-text-secondary">Tipo</p>
              <p class="text-lg font-medium text-dark-text-primary">{getDebtTypeLabel(debt.debt_type)}</p>
            </div>
            <div>
              <p class="text-sm text-dark-text-secondary">Status</p>
              <Badge class={getStatusColor(debt.status)}>
                {getStatusLabel(debt.status)}
              </Badge>
            </div>
            <div>
              <p class="text-sm text-dark-text-secondary">Status Ativo</p>
              {#if debt.is_active}
                <Badge variant="success">Ativa</Badge>
              {:else}
                <Badge variant="default">Inativa</Badge>
              {/if}
            </div>
          </div>
        </Card>

        <Card>
          <h2 class="text-xl font-bold text-dark-text-primary mb-4">Valores e Pagamento</h2>
          <div class="space-y-3">
            <div class="flex justify-between">
              <span class="text-sm text-dark-text-secondary">Valor Total</span>
              <span class="text-lg font-bold text-dark-text-primary">
                {formatCurrency(debt.total_amount)}
              </span>
            </div>
            <div class="flex justify-between">
              <span class="text-sm text-dark-text-secondary">Saldo Atual</span>
              <span class="text-lg font-bold text-dark-text-primary">
                {formatCurrency(debt.current_balance)}
              </span>
            </div>
            {#if progress}
              <div class="pt-3 border-t border-dark-bg-tertiary">
                <div class="flex justify-between mb-2">
                  <span class="text-sm text-dark-text-secondary">Valor Restante</span>
                  <span class="text-lg font-bold text-dark-accent-green">
                    {formatCurrency(progress.remaining_amount)}
                  </span>
                </div>
                <div class="flex justify-between mb-2">
                  <span class="text-sm text-dark-text-secondary">Total Pago</span>
                  <span class="text-lg font-bold text-dark-accent-green">
                    {formatCurrency(progress.total_paid)}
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
            {#if debt.interest_rate !== null && debt.interest_rate !== undefined}
              <div class="flex justify-between">
                <span class="text-sm text-dark-text-secondary">Taxa de Juros</span>
                <span class="text-lg font-medium text-dark-text-primary">
                  {debt.interest_rate}%
                </span>
              </div>
            {/if}
            {#if debt.minimum_payment !== null && debt.minimum_payment !== undefined}
              <div class="flex justify-between">
                <span class="text-sm text-dark-text-secondary">Pagamento Mínimo</span>
                <span class="text-lg font-medium text-dark-text-primary">
                  {formatCurrency(debt.minimum_payment)}
                </span>
              </div>
            {/if}
            <div class="flex justify-between">
              <span class="text-sm text-dark-text-secondary">Frequência de Pagamento</span>
              <span class="text-lg font-medium text-dark-text-primary">
                {getPaymentFrequencyLabel(debt.payment_frequency)}
              </span>
            </div>
            {#if debt.due_date}
              <div class="flex justify-between">
                <span class="text-sm text-dark-text-secondary">Data de Vencimento</span>
                <span class="text-lg font-medium text-dark-text-primary">
                  {formatDate(debt.due_date)}
                </span>
              </div>
            {/if}
          </div>
        </Card>
      </div>

      {#if progress}
        <Card>
          <h2 class="text-xl font-bold text-dark-text-primary mb-4">Progresso de Pagamento</h2>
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
                <p class="text-sm text-dark-text-secondary">Total Pago</p>
                <p class="text-2xl font-bold text-dark-accent-green">
                  {formatCurrency(progress.total_paid)}
                </p>
              </div>
              <div>
                <p class="text-sm text-dark-text-secondary">Valor Restante</p>
                <p class="text-2xl font-bold text-dark-text-primary">
                  {formatCurrency(progress.remaining_amount)}
                </p>
              </div>
              <div>
                <p class="text-sm text-dark-text-secondary">Valor Total</p>
                <p class="text-2xl font-bold text-dark-text-primary">
                  {formatCurrency(debt.total_amount)}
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
              {formatDate(debt.created_at)}
            </p>
          </div>
          <div>
            <p class="text-dark-text-secondary">Atualizado em</p>
            <p class="text-dark-text-primary">
              {formatDate(debt.updated_at)}
            </p>
          </div>
        </div>
      </Card>
    </div>
  {/if}
{/if}

