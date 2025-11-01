<!-- Bill Detail Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Card, Button, Loading, Badge } from '$lib/components/ui';
  import BillForm from '$lib/components/forms/BillForm.svelte';
  import { getBill, updateBill, deleteBill, payBill, getRemainingAmount } from '$lib/api/bills';
  import { billStore } from '$lib/stores';
  import type { Bill } from '../../../types';
  import type { BillUpdate, BillPayRequest } from '../../../lib/api/bills';

  interface Props {
    params: Promise<{ id: string }>;
  }

  let { params }: Props = $props();
  let id = $state<string>('');
  let bill = $state<Bill | null>(null);
  let remainingAmount = $state<number | null>(null);
  let loading = $state(true);
  let editing = $state(false);
  let paying = $state(false);
  let error = $state('');

  $effect(() => {
    params.then((p) => {
      id = p.id;
      loadBill();
    });
  });

  async function loadBill() {
    if (!id) return;
    
    try {
      loading = true;
      bill = await getBill(id);
      
      try {
        const remainingData = await getRemainingAmount(id);
        remainingAmount = remainingData.remaining_amount;
      } catch {
        // If API fails, calculate manually
        if (bill) {
          remainingAmount = Math.max(0, bill.amount - bill.paid_amount);
        }
      }
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao carregar conta';
    } finally {
      loading = false;
    }
  }

  async function handleUpdate(data: BillUpdate) {
    if (!id) return;
    
    try {
      const updated = await updateBill(id, data);
      billStore.update(updated);
      bill = updated;
      editing = false;
      
      // Reload remaining amount
      try {
        const remainingData = await getRemainingAmount(id);
        remainingAmount = remainingData.remaining_amount;
      } catch {
        if (bill) {
          remainingAmount = Math.max(0, bill.amount - bill.paid_amount);
        }
      }
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao atualizar conta';
      throw err;
    }
  }

  async function handlePay() {
    if (!id || !bill) return;
    
    if (!confirm(`Marcar conta "${bill.name}" como paga?`)) {
      return;
    }

    try {
      paying = true;
      const payRequest: BillPayRequest = {
        paid_amount: bill.amount,
        paid_date: new Date().toISOString().split('T')[0],
        create_transaction: false,
      };
      const updated = await payBill(id, payRequest);
      billStore.update(updated);
      bill = updated;
      remainingAmount = 0;
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao marcar conta como paga';
    } finally {
      paying = false;
    }
  }

  async function handleDelete() {
    if (!id || !confirm('Tem certeza que deseja excluir esta conta?')) {
      return;
    }

    try {
      await deleteBill(id);
      billStore.remove(id);
      window.location.href = '/bills';
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao excluir conta';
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

  function getRecurrenceFrequencyLabel(frequency?: string) {
    if (!frequency) return '-';
    const labels: Record<string, string> = {
      daily: 'Diária',
      weekly: 'Semanal',
      monthly: 'Mensal',
      yearly: 'Anual',
    };
    return labels[frequency] || frequency;
  }

  function isOverdue() {
    if (!bill || bill.status === 'paid' || bill.status === 'cancelled') return false;
    const dueDate = new Date(bill.due_date);
    const today = new Date();
    today.setHours(0, 0, 0, 0);
    return dueDate < today;
  }
</script>

{#if loading}
  <div class="flex items-center justify-center py-12">
    <Loading size="lg" />
  </div>
{:else if error && !bill}
  <Card>
    <p class="text-dark-accent-red">{error}</p>
  </Card>
{:else if bill}
  {#if editing}
    <BillForm
      bill={bill}
      onSubmit={handleUpdate}
      onCancel={() => editing = false}
    />
  {:else}
    <div class="space-y-6">
      <div class="flex justify-between items-center">
        <div>
          <h1 class="text-3xl font-bold text-dark-text-primary mb-2">{bill.name}</h1>
          <p class="text-dark-text-secondary">Detalhes da conta</p>
        </div>
        <div class="flex space-x-2">
          {#if bill.status !== 'paid'}
            <Button variant="primary" onclick={handlePay} disabled={paying}>
              {paying ? 'Processando...' : 'Marcar como Paga'}
            </Button>
          {/if}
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
          <h2 class="text-xl font-bold text-dark-text-primary mb-4">Informações da Conta</h2>
          <div class="space-y-3">
            <div>
              <p class="text-sm text-dark-text-secondary">Nome</p>
              <p class="text-lg font-medium text-dark-text-primary">{bill.name}</p>
            </div>
            {#if bill.description}
              <div>
                <p class="text-sm text-dark-text-secondary">Descrição</p>
                <p class="text-lg font-medium text-dark-text-primary">{bill.description}</p>
              </div>
            {/if}
            <div>
              <p class="text-sm text-dark-text-secondary">Tipo</p>
              <p class="text-lg font-medium text-dark-text-primary">{getBillTypeLabel(bill.bill_type)}</p>
            </div>
            <div>
              <p class="text-sm text-dark-text-secondary">Status</p>
              <Badge class={getStatusColor(bill.status)}>
                {getStatusLabel(bill.status)}
              </Badge>
            </div>
            {#if isOverdue()}
              <div>
                <Badge class="bg-red-500">Vencida</Badge>
              </div>
            {/if}
            <div>
              <p class="text-sm text-dark-text-secondary">Status Ativo</p>
              {#if bill.is_active}
                <Badge variant="success">Ativa</Badge>
              {:else}
                <Badge variant="default">Inativa</Badge>
              {/if}
            </div>
            <div>
              <p class="text-sm text-dark-text-secondary">Recorrente</p>
              {#if bill.is_recurring}
                <Badge variant="success">Sim - {getRecurrenceFrequencyLabel(bill.recurrence_frequency)}</Badge>
              {:else}
                <Badge variant="default">Não</Badge>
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
                {formatCurrency(bill.amount)}
              </span>
            </div>
            <div class="flex justify-between">
              <span class="text-sm text-dark-text-secondary">Valor Pago</span>
              <span class="text-lg font-bold text-dark-accent-green">
                {formatCurrency(bill.paid_amount)}
              </span>
            </div>
            {#if remainingAmount !== null}
              <div class="pt-3 border-t border-dark-bg-tertiary">
                <div class="flex justify-between">
                  <span class="text-sm text-dark-text-secondary">Valor Restante</span>
                  <span class="text-lg font-bold {remainingAmount > 0 ? 'text-dark-text-primary' : 'text-dark-accent-green'}">
                    {formatCurrency(remainingAmount)}
                  </span>
                </div>
              </div>
            {/if}
            <div class="flex justify-between">
              <span class="text-sm text-dark-text-secondary">Data de Vencimento</span>
              <span class="text-lg font-medium {isOverdue() ? 'text-red-500' : 'text-dark-text-primary'}">
                {formatDate(bill.due_date)}
              </span>
            </div>
            {#if bill.reminder_date}
              <div class="flex justify-between">
                <span class="text-sm text-dark-text-secondary">Data de Lembrete</span>
                <span class="text-lg font-medium text-dark-text-primary">
                  {formatDate(bill.reminder_date)}
                </span>
              </div>
            {/if}
            {#if bill.paid_date}
              <div class="flex justify-between">
                <span class="text-sm text-dark-text-secondary">Data de Pagamento</span>
                <span class="text-lg font-medium text-dark-accent-green">
                  {formatDate(bill.paid_date)}
                </span>
              </div>
            {/if}
            {#if bill.is_recurring && bill.next_due_date}
              <div class="flex justify-between">
                <span class="text-sm text-dark-text-secondary">Próximo Vencimento</span>
                <span class="text-lg font-medium text-dark-text-primary">
                  {formatDate(bill.next_due_date)}
                </span>
              </div>
            {/if}
          </div>
        </Card>
      </div>

      {#if bill.amount > 0 && remainingAmount !== null && remainingAmount > 0}
        <Card>
          <h2 class="text-xl font-bold text-dark-text-primary mb-4">Progresso de Pagamento</h2>
          <div class="space-y-4">
            <div>
              <div class="flex justify-between mb-2">
                <span class="text-sm text-dark-text-secondary">Progresso</span>
                <span class="text-lg font-bold text-dark-text-primary">
                  {Math.round(((bill.amount - remainingAmount) / bill.amount) * 100)}%
                </span>
              </div>
              <div class="w-full bg-dark-bg-tertiary rounded-full h-3">
                <div
                  class="bg-dark-accent-green h-3 rounded-full transition-all duration-300"
                  style="width: {Math.round(((bill.amount - remainingAmount) / bill.amount) * 100)}%"
                ></div>
              </div>
            </div>
            <div class="grid grid-cols-1 md:grid-cols-3 gap-4 pt-4 border-t border-dark-bg-tertiary">
              <div>
                <p class="text-sm text-dark-text-secondary">Valor Pago</p>
                <p class="text-2xl font-bold text-dark-accent-green">
                  {formatCurrency(bill.paid_amount)}
                </p>
              </div>
              <div>
                <p class="text-sm text-dark-text-secondary">Valor Restante</p>
                <p class="text-2xl font-bold text-dark-text-primary">
                  {formatCurrency(remainingAmount)}
                </p>
              </div>
              <div>
                <p class="text-sm text-dark-text-secondary">Valor Total</p>
                <p class="text-2xl font-bold text-dark-text-primary">
                  {formatCurrency(bill.amount)}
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
              {formatDate(bill.created_at)}
            </p>
          </div>
          <div>
            <p class="text-dark-text-secondary">Atualizado em</p>
            <p class="text-dark-text-primary">
              {formatDate(bill.updated_at)}
            </p>
          </div>
        </div>
      </Card>
    </div>
  {/if}
{/if}

