<!-- Debts List Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Card, Button, Loading, Badge } from '$lib/components/ui';
  import { getDebts, deleteDebt } from '$lib/api/debts';
  import { debtStore } from '$lib/stores';
  import type { Debt } from '../../types';

  let debts = $state<Debt[]>([]);
  let loading = $state(true);
  let error = $state('');
  let statusFilter = $state<string>('');
  let activeFilter = $state<boolean | undefined>(undefined);

  $effect(() => {
    debtStore.subscribe((debtsList) => {
      debts = debtsList;
    });
  });

  onMount(async () => {
    await loadDebts();
  });

  async function loadDebts() {
    try {
      loading = true;
      const params: { status?: string; is_active?: boolean } = {};
      if (statusFilter) {
        params.status = statusFilter;
      }
      if (activeFilter !== undefined) {
        params.is_active = activeFilter;
      }
      const debtsList = await getDebts(params);
      debtStore.set(debtsList);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao carregar dívidas';
    } finally {
      loading = false;
    }
  }

  async function handleDelete(id: string) {
    if (!confirm('Tem certeza que deseja excluir esta dívida?')) {
      return;
    }

    try {
      await deleteDebt(id);
      debtStore.remove(id);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao excluir dívida';
    }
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

  function calculateRemainingAmount(debt: Debt) {
    return Math.max(0, debt.total_amount - debt.current_balance);
  }

  function calculateProgress(debt: Debt) {
    if (debt.total_amount === 0) return 0;
    return Math.round(((debt.total_amount - debt.current_balance) / debt.total_amount) * 100);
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
      <h1 class="text-3xl font-bold text-dark-text-primary mb-2">Dívidas</h1>
      <p class="text-dark-text-secondary">Gerencie suas dívidas</p>
    </div>
    <Button variant="primary" onclick={() => window.location.href = '/debts/new'}>
      + Nova Dívida
    </Button>
  </div>

  <!-- Filters -->
  <div class="flex gap-4 items-center">
    <div class="flex gap-2">
      <Button
        variant={statusFilter === '' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { statusFilter = ''; await loadDebts(); }}
      >
        Todas
      </Button>
      <Button
        variant={statusFilter === 'active' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { statusFilter = 'active'; await loadDebts(); }}
      >
        Ativas
      </Button>
      <Button
        variant={statusFilter === 'paid' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { statusFilter = 'paid'; await loadDebts(); }}
      >
        Pagas
      </Button>
      <Button
        variant={statusFilter === 'defaulted' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { statusFilter = 'defaulted'; await loadDebts(); }}
      >
        Inadimplentes
      </Button>
    </div>
    <div class="flex gap-2">
      <Button
        variant={activeFilter === undefined ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { activeFilter = undefined; await loadDebts(); }}
      >
        Todas
      </Button>
      <Button
        variant={activeFilter === true ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { activeFilter = true; await loadDebts(); }}
      >
        Ativas
      </Button>
      <Button
        variant={activeFilter === false ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { activeFilter = false; await loadDebts(); }}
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
  {:else if debts.length === 0}
    <Card>
      <div class="text-center py-12">
        <p class="text-dark-text-secondary mb-4">Nenhuma dívida cadastrada</p>
        <Button variant="primary" onclick={() => window.location.href = '/debts/new'}>
          Criar Primeira Dívida
        </Button>
      </div>
    </Card>
  {:else}
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      {#each debts as debt}
        <Card hover>
          <div class="space-y-4">
            <div class="flex justify-between items-start">
              <div>
                <h3 class="text-xl font-bold text-dark-text-primary">{debt.name}</h3>
                <p class="text-sm text-dark-text-secondary">
                  Credor: {debt.creditor_name}
                </p>
              </div>
              <Badge class={getStatusColor(debt.status)}>
                {getStatusLabel(debt.status)}
              </Badge>
            </div>

            <div class="space-y-2">
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Tipo:</span>
                <span class="font-medium text-dark-text-primary">
                  {getDebtTypeLabel(debt.debt_type)}
                </span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Valor Total:</span>
                <span class="font-medium text-dark-text-primary">
                  {formatCurrency(debt.total_amount)}
                </span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Saldo Atual:</span>
                <span class="font-medium text-dark-text-primary">
                  {formatCurrency(debt.current_balance)}
                </span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Restante:</span>
                <span class="font-medium text-dark-accent-green">
                  {formatCurrency(calculateRemainingAmount(debt))}
                </span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Progresso:</span>
                <span class="font-medium text-dark-text-primary">
                  {calculateProgress(debt)}%
                </span>
              </div>
              {#if debt.due_date}
                <div class="flex justify-between text-sm">
                  <span class="text-dark-text-secondary">Vencimento:</span>
                  <span class="font-medium text-dark-text-primary">
                    {formatDate(debt.due_date)}
                  </span>
                </div>
              {/if}
              {#if debt.interest_rate}
                <div class="flex justify-between text-sm">
                  <span class="text-dark-text-secondary">Taxa de Juros:</span>
                  <span class="font-medium text-dark-text-primary">
                    {debt.interest_rate}%
                  </span>
                </div>
              {/if}
            </div>

            <div class="flex items-center justify-between pt-4 border-t border-dark-bg-tertiary">
              {#if debt.is_active}
                <Badge variant="success">Ativa</Badge>
              {:else}
                <Badge variant="default">Inativa</Badge>
              {/if}

              <div class="flex space-x-2">
                <Button
                  variant="ghost"
                  size="sm"
                  onclick={() => window.location.href = `/debts/${debt.id}`}
                >
                  Ver
                </Button>
                <Button
                  variant="danger"
                  size="sm"
                  onclick={() => handleDelete(debt.id)}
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

