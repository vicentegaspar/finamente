<!-- Loan Detail Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Card, Button, Loading, Badge } from '$lib/components/ui';
  import LoanForm from '$lib/components/forms/LoanForm.svelte';
  import { getLoan, updateLoan, deleteLoan, getLoanProgress, getTotalPaid, getRemainingAmount } from '$lib/api/loans';
  import { loanStore } from '$lib/stores';
  import type { Loan } from '../../../types';
  import type { LoanUpdate } from '../../../lib/api/loans';

  interface Props {
    params: Promise<{ id: string }>;
  }

  let { params }: Props = $props();
  let id = $state<string>('');
  let loan = $state<Loan | null>(null);
  let progress = $state<{ progress_percentage: number; total_paid: number; remaining_amount: number } | null>(null);
  let loading = $state(true);
  let editing = $state(false);
  let error = $state('');

  $effect(() => {
    params.then((p) => {
      id = p.id;
      loadLoan();
    });
  });

  async function loadLoan() {
    if (!id) return;
    
    try {
      loading = true;
      loan = await getLoan(id);
      
      try {
        const [progressData, totalPaidData, remainingData] = await Promise.all([
          getLoanProgress(id),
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
        if (loan) {
          const remaining = Math.max(0, loan.total_amount - loan.current_balance);
          const totalPaid = loan.total_amount - loan.current_balance;
          const progressPercentage = loan.total_amount === 0 ? 0 : Math.round(((loan.total_amount - loan.current_balance) / loan.total_amount) * 100);
          progress = {
            progress_percentage: progressPercentage,
            total_paid: totalPaid,
            remaining_amount: remaining,
          };
        }
      }
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao carregar empréstimo';
    } finally {
      loading = false;
    }
  }

  async function handleUpdate(data: LoanUpdate) {
    if (!id) return;
    
    try {
      const updated = await updateLoan(id, data);
      loanStore.update(updated);
      loan = updated;
      editing = false;
      
      // Reload progress
      try {
        const [progressData, totalPaidData, remainingData] = await Promise.all([
          getLoanProgress(id),
          getTotalPaid(id),
          getRemainingAmount(id),
        ]);
        progress = {
          progress_percentage: progressData.progress_percentage,
          total_paid: totalPaidData.total_paid,
          remaining_amount: remainingData.remaining_amount,
        };
      } catch {
        if (loan) {
          const remaining = Math.max(0, loan.total_amount - loan.current_balance);
          const totalPaid = loan.total_amount - loan.current_balance;
          const progressPercentage = loan.total_amount === 0 ? 0 : Math.round(((loan.total_amount - loan.current_balance) / loan.total_amount) * 100);
          progress = {
            progress_percentage: progressPercentage,
            total_paid: totalPaid,
            remaining_amount: remaining,
          };
        }
      }
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao atualizar empréstimo';
      throw err;
    }
  }

  async function handleDelete() {
    if (!id || !confirm('Tem certeza que deseja excluir este empréstimo?')) {
      return;
    }

    try {
      await deleteLoan(id);
      loanStore.remove(id);
      window.location.href = '/loans';
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao excluir empréstimo';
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

  function getDirectionLabel(direction: string) {
    const labels: Record<string, string> = {
      given: 'Emprestei',
      received: 'Recebi',
    };
    return labels[direction] || direction;
  }

  function getDirectionColor(direction: string) {
    return direction === 'given' ? 'bg-blue-500' : 'bg-green-500';
  }

  function getLoanTypeLabel(type: string) {
    const labels: Record<string, string> = {
      personal: 'Pessoal',
      business: 'Negócios',
      family: 'Família',
      friend: 'Amigo',
      bank: 'Banco',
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
      cancelled: 'bg-gray-500',
    };
    return colors[status] || 'bg-gray-500';
  }

  function getStatusLabel(status: string) {
    const labels: Record<string, string> = {
      active: 'Ativo',
      paid: 'Pago',
      defaulted: 'Inadimplente',
      settled: 'Quitado',
      cancelled: 'Cancelado',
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

  function getCounterpartyName(loan: Loan) {
    return loan.direction === 'given' ? loan.borrower_name : loan.lender_name;
  }

  function getCounterpartyLabel(loan: Loan) {
    return loan.direction === 'given' ? 'Devedor' : 'Credor';
  }
</script>

{#if loading}
  <div class="flex items-center justify-center py-12">
    <Loading size="lg" />
  </div>
{:else if error && !loan}
  <Card>
    <p class="text-dark-accent-red">{error}</p>
  </Card>
{:else if loan}
  {#if editing}
    <LoanForm
      loan={loan}
      onSubmit={handleUpdate}
      onCancel={() => editing = false}
    />
  {:else}
    <div class="space-y-6">
      <div class="flex justify-between items-center">
        <div>
          <h1 class="text-3xl font-bold text-dark-text-primary mb-2">{loan.name}</h1>
          <p class="text-dark-text-secondary">Detalhes do empréstimo</p>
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
          <h2 class="text-xl font-bold text-dark-text-primary mb-4">Informações do Empréstimo</h2>
          <div class="space-y-3">
            <div>
              <p class="text-sm text-dark-text-secondary">Nome</p>
              <p class="text-lg font-medium text-dark-text-primary">{loan.name}</p>
            </div>
            {#if loan.description}
              <div>
                <p class="text-sm text-dark-text-secondary">Descrição</p>
                <p class="text-lg font-medium text-dark-text-primary">{loan.description}</p>
              </div>
            {/if}
            <div>
              <p class="text-sm text-dark-text-secondary">Direção</p>
              <Badge class={getDirectionColor(loan.direction)}>
                {getDirectionLabel(loan.direction)}
              </Badge>
            </div>
            <div>
              <p class="text-sm text-dark-text-secondary">{getCounterpartyLabel(loan)}</p>
              <p class="text-lg font-medium text-dark-text-primary">{getCounterpartyName(loan) || '-'}</p>
            </div>
            <div>
              <p class="text-sm text-dark-text-secondary">Tipo</p>
              <p class="text-lg font-medium text-dark-text-primary">{getLoanTypeLabel(loan.loan_type)}</p>
            </div>
            <div>
              <p class="text-sm text-dark-text-secondary">Status</p>
              <Badge class={getStatusColor(loan.status)}>
                {getStatusLabel(loan.status)}
              </Badge>
            </div>
            <div>
              <p class="text-sm text-dark-text-secondary">Status Ativo</p>
              {#if loan.is_active}
                <Badge variant="success">Ativo</Badge>
              {:else}
                <Badge variant="default">Inativo</Badge>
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
                {formatCurrency(loan.total_amount)}
              </span>
            </div>
            <div class="flex justify-between">
              <span class="text-sm text-dark-text-secondary">Saldo Atual</span>
              <span class="text-lg font-bold text-dark-text-primary">
                {formatCurrency(loan.current_balance)}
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
                  <span class="text-sm text-dark-text-secondary">Total {loan.direction === 'given' ? 'Recebido' : 'Pago'}</span>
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
            {#if loan.interest_rate !== null && loan.interest_rate !== undefined}
              <div class="flex justify-between">
                <span class="text-sm text-dark-text-secondary">Taxa de Juros</span>
                <span class="text-lg font-medium text-dark-text-primary">
                  {loan.interest_rate}%
                </span>
              </div>
            {/if}
            {#if loan.minimum_payment !== null && loan.minimum_payment !== undefined}
              <div class="flex justify-between">
                <span class="text-sm text-dark-text-secondary">Pagamento Mínimo</span>
                <span class="text-lg font-medium text-dark-text-primary">
                  {formatCurrency(loan.minimum_payment)}
                </span>
              </div>
            {/if}
            <div class="flex justify-between">
              <span class="text-sm text-dark-text-secondary">Frequência de Pagamento</span>
              <span class="text-lg font-medium text-dark-text-primary">
                {getPaymentFrequencyLabel(loan.payment_frequency)}
              </span>
            </div>
            {#if loan.loan_date}
              <div class="flex justify-between">
                <span class="text-sm text-dark-text-secondary">Data do Empréstimo</span>
                <span class="text-lg font-medium text-dark-text-primary">
                  {formatDate(loan.loan_date)}
                </span>
              </div>
            {/if}
            {#if loan.due_date}
              <div class="flex justify-between">
                <span class="text-sm text-dark-text-secondary">Data de Vencimento</span>
                <span class="text-lg font-medium text-dark-text-primary">
                  {formatDate(loan.due_date)}
                </span>
              </div>
            {/if}
          </div>
        </Card>
      </div>

      {#if progress}
        <Card>
          <h2 class="text-xl font-bold text-dark-text-primary mb-4">Progresso {loan.direction === 'given' ? 'de Recebimento' : 'de Pagamento'}</h2>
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
                <p class="text-sm text-dark-text-secondary">Total {loan.direction === 'given' ? 'Recebido' : 'Pago'}</p>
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
                  {formatCurrency(loan.total_amount)}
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
              {formatDate(loan.created_at)}
            </p>
          </div>
          <div>
            <p class="text-dark-text-secondary">Atualizado em</p>
            <p class="text-dark-text-primary">
              {formatDate(loan.updated_at)}
            </p>
          </div>
        </div>
      </Card>
    </div>
  {/if}
{/if}

