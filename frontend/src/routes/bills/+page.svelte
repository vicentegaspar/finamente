<!-- Bills List Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Card, Button, Loading, Badge } from '$lib/components/ui';
  import { getBills, deleteBill } from '$lib/api/bills';
  import { billStore } from '$lib/stores';
  import type { Bill } from '../../types';

  let bills = $state<Bill[]>([]);
  let loading = $state(true);
  let error = $state('');
  let statusFilter = $state<string>('');
  let billTypeFilter = $state<string>('');
  let overdueFilter = $state<boolean | undefined>(undefined);
  let activeFilter = $state<boolean | undefined>(undefined);

  $effect(() => {
    billStore.subscribe((billsList) => {
      bills = billsList;
    });
  });

  onMount(async () => {
    await loadBills();
  });

  async function loadBills() {
    try {
      loading = true;
      const params: {
        status?: string;
        bill_type?: string;
        overdue?: boolean;
        is_active?: boolean;
      } = {};
      if (statusFilter) {
        params.status = statusFilter;
      }
      if (billTypeFilter) {
        params.bill_type = billTypeFilter;
      }
      if (overdueFilter !== undefined) {
        params.overdue = overdueFilter;
      }
      if (activeFilter !== undefined) {
        params.is_active = activeFilter;
      }
      const billsList = await getBills(params);
      billStore.set(billsList);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao carregar contas';
    } finally {
      loading = false;
    }
  }

  async function handleDelete(id: string) {
    if (!confirm('Tem certeza que deseja excluir esta conta?')) {
      return;
    }

    try {
      await deleteBill(id);
      billStore.remove(id);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao excluir conta';
    }
  }

  function getBillTypeLabel(type: string) {
    const labels: Record<string, string> = {
      utility: 'Utilidade',
      rent: 'Aluguel',
      subscription: 'Assinatura',
      insurance: 'Seguro',
      tax: 'Imposto',
      medical: 'Médico',
      education: 'Educação',
      other: 'Outro',
    };
    return labels[type] || type;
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

  function calculateRemainingAmount(bill: Bill) {
    return Math.max(0, bill.amount - bill.paid_amount);
  }

  function isOverdue(bill: Bill) {
    if (bill.status === 'paid' || bill.status === 'cancelled') return false;
    const dueDate = new Date(bill.due_date);
    const today = new Date();
    today.setHours(0, 0, 0, 0);
    return dueDate < today;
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
      <h1 class="text-3xl font-bold text-dark-text-primary mb-2">Contas a Pagar</h1>
      <p class="text-dark-text-secondary">Gerencie suas contas e faturamentos</p>
    </div>
    <Button variant="primary" onclick={() => window.location.href = '/bills/new'}>
      + Nova Conta
    </Button>
  </div>

  <!-- Filters -->
  <div class="flex flex-wrap gap-4 items-center">
    <div class="flex gap-2">
      <Button
        variant={statusFilter === '' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { statusFilter = ''; await loadBills(); }}
      >
        Todas
      </Button>
      <Button
        variant={statusFilter === 'pending' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { statusFilter = 'pending'; await loadBills(); }}
      >
        Pendentes
      </Button>
      <Button
        variant={statusFilter === 'paid' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { statusFilter = 'paid'; await loadBills(); }}
      >
        Pagas
      </Button>
      <Button
        variant={statusFilter === 'overdue' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { statusFilter = 'overdue'; await loadBills(); }}
      >
        Vencidas
      </Button>
    </div>
    <div class="flex gap-2">
      <Button
        variant={overdueFilter === undefined ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { overdueFilter = undefined; await loadBills(); }}
      >
        Todas
      </Button>
      <Button
        variant={overdueFilter === true ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { overdueFilter = true; await loadBills(); }}
      >
        Vencidas
      </Button>
      <Button
        variant={overdueFilter === false ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { overdueFilter = false; await loadBills(); }}
      >
        Em Dia
      </Button>
    </div>
    <div class="flex gap-2">
      <Button
        variant={activeFilter === undefined ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { activeFilter = undefined; await loadBills(); }}
      >
        Todas
      </Button>
      <Button
        variant={activeFilter === true ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { activeFilter = true; await loadBills(); }}
      >
        Ativas
      </Button>
      <Button
        variant={activeFilter === false ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { activeFilter = false; await loadBills(); }}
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
  {:else if bills.length === 0}
    <Card>
      <div class="text-center py-12">
        <p class="text-dark-text-secondary mb-4">Nenhuma conta cadastrada</p>
        <Button variant="primary" onclick={() => window.location.href = '/bills/new'}>
          Criar Primeira Conta
        </Button>
      </div>
    </Card>
  {:else}
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      {#each bills as bill}
        <Card hover>
          <div class="space-y-4">
            <div class="flex justify-between items-start">
              <div>
                <h3 class="text-xl font-bold text-dark-text-primary">{bill.name}</h3>
                {#if bill.description}
                  <p class="text-sm text-dark-text-secondary mt-1">
                    {bill.description}
                  </p>
                {/if}
              </div>
              <Badge class={getStatusColor(bill.status)}>
                {getStatusLabel(bill.status)}
              </Badge>
            </div>

            <div class="space-y-2">
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Tipo:</span>
                <span class="font-medium text-dark-text-primary">
                  {getBillTypeLabel(bill.bill_type)}
                </span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Valor:</span>
                <span class="font-medium text-dark-text-primary">
                  {formatCurrency(bill.amount)}
                </span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Valor Pago:</span>
                <span class="font-medium text-dark-accent-green">
                  {formatCurrency(bill.paid_amount)}
                </span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Restante:</span>
                <span class="font-medium text-dark-text-primary">
                  {formatCurrency(calculateRemainingAmount(bill))}
                </span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Vencimento:</span>
                <span class="font-medium {isOverdue(bill) ? 'text-red-500' : 'text-dark-text-primary'}">
                  {formatDate(bill.due_date)}
                </span>
              </div>
              {#if bill.reminder_date}
                <div class="flex justify-between text-sm">
                  <span class="text-dark-text-secondary">Lembrete:</span>
                  <span class="font-medium text-dark-text-primary">
                    {formatDate(bill.reminder_date)}
                  </span>
                </div>
              {/if}
              {#if bill.is_recurring}
                <div class="flex justify-between text-sm">
                  <span class="text-dark-text-secondary">Recorrente:</span>
                  <span class="font-medium text-dark-text-primary">
                    {bill.recurrence_frequency === 'daily' ? 'Diária' :
                      bill.recurrence_frequency === 'weekly' ? 'Semanal' :
                      bill.recurrence_frequency === 'monthly' ? 'Mensal' :
                      bill.recurrence_frequency === 'yearly' ? 'Anual' : '-'}
                  </span>
                </div>
              {/if}
              {#if bill.paid_date}
                <div class="flex justify-between text-sm">
                  <span class="text-dark-text-secondary">Data de Pagamento:</span>
                  <span class="font-medium text-dark-text-primary">
                    {formatDate(bill.paid_date)}
                  </span>
                </div>
              {/if}
            </div>

            <div class="flex items-center justify-between pt-4 border-t border-dark-bg-tertiary">
              {#if bill.is_active}
                <Badge variant="success">Ativa</Badge>
              {:else}
                <Badge variant="default">Inativa</Badge>
              {/if}

              <div class="flex space-x-2">
                <Button
                  variant="ghost"
                  size="sm"
                  onclick={() => window.location.href = `/bills/${bill.id}`}
                >
                  Ver
                </Button>
                <Button
                  variant="danger"
                  size="sm"
                  onclick={() => handleDelete(bill.id)}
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

