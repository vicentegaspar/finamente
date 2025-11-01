<!-- Loans List Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Card, Button, Loading, Badge } from '$lib/components/ui';
  import { getLoans, deleteLoan } from '$lib/api/loans';
  import { loanStore } from '$lib/stores';
  import type { Loan } from '../../types';

  let loans = $state<Loan[]>([]);
  let loading = $state(true);
  let error = $state('');
  let directionFilter = $state<string>('');
  let statusFilter = $state<string>('');
  let activeFilter = $state<boolean | undefined>(undefined);

  $effect(() => {
    loanStore.subscribe((loansList) => {
      loans = loansList;
    });
  });

  onMount(async () => {
    await loadLoans();
  });

  async function loadLoans() {
    try {
      loading = true;
      const params: { direction?: string; status?: string; is_active?: boolean } = {};
      if (directionFilter) {
        params.direction = directionFilter;
      }
      if (statusFilter) {
        params.status = statusFilter;
      }
      if (activeFilter !== undefined) {
        params.is_active = activeFilter;
      }
      const loansList = await getLoans(params);
      loanStore.set(loansList);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao carregar empréstimos';
    } finally {
      loading = false;
    }
  }

  async function handleDelete(id: string) {
    if (!confirm('Tem certeza que deseja excluir este empréstimo?')) {
      return;
    }

    try {
      await deleteLoan(id);
      loanStore.remove(id);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao excluir empréstimo';
    }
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

  function calculateRemainingAmount(loan: Loan) {
    return Math.max(0, loan.total_amount - loan.current_balance);
  }

  function calculateProgress(loan: Loan) {
    if (loan.total_amount === 0) return 0;
    return Math.round(((loan.total_amount - loan.current_balance) / loan.total_amount) * 100);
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

  function getCounterpartyName(loan: Loan) {
    return loan.direction === 'given' ? loan.borrower_name : loan.lender_name;
  }
</script>

<div class="space-y-6">
  <div class="flex justify-between items-center">
    <div>
      <h1 class="text-3xl font-bold text-dark-text-primary mb-2">Empréstimos</h1>
      <p class="text-dark-text-secondary">Gerencie seus empréstimos dados e recebidos</p>
    </div>
    <Button variant="primary" onclick={() => window.location.href = '/loans/new'}>
      + Novo Empréstimo
    </Button>
  </div>

  <!-- Filters -->
  <div class="flex flex-wrap gap-4 items-center">
    <div class="flex gap-2">
      <Button
        variant={directionFilter === '' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { directionFilter = ''; await loadLoans(); }}
      >
        Todas
      </Button>
      <Button
        variant={directionFilter === 'given' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { directionFilter = 'given'; await loadLoans(); }}
      >
        Emprestei
      </Button>
      <Button
        variant={directionFilter === 'received' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { directionFilter = 'received'; await loadLoans(); }}
      >
        Recebi
      </Button>
    </div>
    <div class="flex gap-2">
      <Button
        variant={statusFilter === '' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { statusFilter = ''; await loadLoans(); }}
      >
        Todas
      </Button>
      <Button
        variant={statusFilter === 'active' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { statusFilter = 'active'; await loadLoans(); }}
      >
        Ativos
      </Button>
      <Button
        variant={statusFilter === 'paid' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { statusFilter = 'paid'; await loadLoans(); }}
      >
        Pagos
      </Button>
      <Button
        variant={statusFilter === 'defaulted' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { statusFilter = 'defaulted'; await loadLoans(); }}
      >
        Inadimplentes
      </Button>
    </div>
    <div class="flex gap-2">
      <Button
        variant={activeFilter === undefined ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { activeFilter = undefined; await loadLoans(); }}
      >
        Todas
      </Button>
      <Button
        variant={activeFilter === true ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { activeFilter = true; await loadLoans(); }}
      >
        Ativas
      </Button>
      <Button
        variant={activeFilter === false ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { activeFilter = false; await loadLoans(); }}
      >
        Inativas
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
  {:else if loans.length === 0}
    <Card>
      <div class="text-center py-12">
        <p class="text-dark-text-secondary mb-4">Nenhum empréstimo cadastrado</p>
        <Button variant="primary" onclick={() => window.location.href = '/loans/new'}>
          Criar Primeiro Empréstimo
        </Button>
      </div>
    </Card>
  {:else}
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      {#each loans as loan}
        <Card hover>
          <div class="space-y-4">
            <div class="flex justify-between items-start">
              <div>
                <h3 class="text-xl font-bold text-dark-text-primary">{loan.name}</h3>
                <p class="text-sm text-dark-text-secondary">
                  {loan.direction === 'given' ? 'Devedor' : 'Credor'}: {getCounterpartyName(loan) || '-'}
                </p>
              </div>
              <div class="flex flex-col gap-1 items-end">
                <Badge class={getDirectionColor(loan.direction)}>
                  {getDirectionLabel(loan.direction)}
                </Badge>
                <Badge class={getStatusColor(loan.status)}>
                  {getStatusLabel(loan.status)}
                </Badge>
              </div>
            </div>

            <div class="space-y-2">
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Tipo:</span>
                <span class="font-medium text-dark-text-primary">
                  {getLoanTypeLabel(loan.loan_type)}
                </span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Valor Total:</span>
                <span class="font-medium text-dark-text-primary">
                  {formatCurrency(loan.total_amount)}
                </span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Saldo Atual:</span>
                <span class="font-medium text-dark-text-primary">
                  {formatCurrency(loan.current_balance)}
                </span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Restante:</span>
                <span class="font-medium text-dark-accent-green">
                  {formatCurrency(calculateRemainingAmount(loan))}
                </span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Progresso:</span>
                <span class="font-medium text-dark-text-primary">
                  {calculateProgress(loan)}%
                </span>
              </div>
              {#if loan.loan_date}
                <div class="flex justify-between text-sm">
                  <span class="text-dark-text-secondary">Data do Empréstimo:</span>
                  <span class="font-medium text-dark-text-primary">
                    {formatDate(loan.loan_date)}
                  </span>
                </div>
              {/if}
              {#if loan.due_date}
                <div class="flex justify-between text-sm">
                  <span class="text-dark-text-secondary">Vencimento:</span>
                  <span class="font-medium text-dark-text-primary">
                    {formatDate(loan.due_date)}
                  </span>
                </div>
              {/if}
              {#if loan.interest_rate}
                <div class="flex justify-between text-sm">
                  <span class="text-dark-text-secondary">Taxa de Juros:</span>
                  <span class="font-medium text-dark-text-primary">
                    {loan.interest_rate}%
                  </span>
                </div>
              {/if}
            </div>

            <div class="flex items-center justify-between pt-4 border-t border-dark-bg-tertiary">
              {#if loan.is_active}
                <Badge variant="success">Ativo</Badge>
              {:else}
                <Badge variant="default">Inativo</Badge>
              {/if}

              <div class="flex space-x-2">
                <Button
                  variant="ghost"
                  size="sm"
                  onclick={() => window.location.href = `/loans/${loan.id}`}
                >
                  Ver
                </Button>
                <Button
                  variant="danger"
                  size="sm"
                  onclick={() => handleDelete(loan.id)}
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

