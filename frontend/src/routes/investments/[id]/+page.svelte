<!-- Investment Detail Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Card, Button, Loading, Badge } from '$lib/components/ui';
  import InvestmentForm from '$lib/components/forms/InvestmentForm.svelte';
  import {
    getInvestment,
    updateInvestment,
    deleteInvestment,
    getInvestmentPerformance,
  } from '$lib/api/investments';
  import { investmentStore } from '$lib/stores';
  import type { Investment } from '../../../types';
  import type { InvestmentUpdate } from '../../../lib/api/investments';

  interface Props {
    params: Promise<{ id: string }>;
  }

  let { params }: Props = $props();
  let id = $state<string>('');
  let investment = $state<Investment | null>(null);
  let performance = $state<any | null>(null);
  let loading = $state(true);
  let editing = $state(false);
  let error = $state('');

  $effect(() => {
    params.then((p) => {
      id = p.id;
      loadInvestment();
    });
  });

  async function loadInvestment() {
    if (!id) return;

    try {
      loading = true;
      investment = await getInvestment(id);

      try {
        performance = await getInvestmentPerformance(id);
      } catch {
        // If API fails, use investment data
        if (investment) {
          performance = {
            total_purchase_value: investment.total_purchase_value,
            current_value: investment.current_value,
            total_return: investment.total_return,
            return_percentage: investment.return_percentage,
            current_price: investment.current_price,
            purchase_price: investment.purchase_price,
            quantity: investment.quantity,
          };
        }
      }
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao carregar investimento';
    } finally {
      loading = false;
    }
  }

  async function handleUpdate(data: InvestmentUpdate) {
    if (!id) return;

    try {
      const updated = await updateInvestment(id, data);
      investmentStore.update(updated);
      investment = updated;
      editing = false;

      // Reload performance
      try {
        performance = await getInvestmentPerformance(id);
      } catch {
        if (investment) {
          performance = {
            total_purchase_value: investment.total_purchase_value,
            current_value: investment.current_value,
            total_return: investment.total_return,
            return_percentage: investment.return_percentage,
            current_price: investment.current_price,
            purchase_price: investment.purchase_price,
            quantity: investment.quantity,
          };
        }
      }
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao atualizar investimento';
      throw err;
    }
  }

  async function handleDelete() {
    if (!id || !confirm('Tem certeza que deseja excluir este investimento?')) {
      return;
    }

    try {
      await deleteInvestment(id);
      investmentStore.remove(id);
      window.location.href = '/investments';
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao excluir investimento';
    }
  }

  function formatCurrency(value: number, currency: string = 'BRL') {
    return new Intl.NumberFormat('pt-BR', {
      style: 'currency',
      currency: currency,
    }).format(value);
  }

  function formatDate(dateString?: string) {
    if (!dateString) return '-';
    return new Date(dateString).toLocaleDateString('pt-BR');
  }

  function getTypeLabel(type: string) {
    const labels: Record<string, string> = {
      stocks: 'Ações',
      fixed_income: 'Renda Fixa',
      real_estate: 'Imóveis',
      cryptocurrency: 'Criptomoedas',
    };
    return labels[type] || type;
  }

  function getTypeColor(type: string) {
    const colors: Record<string, string> = {
      stocks: 'bg-blue-500',
      fixed_income: 'bg-green-500',
      real_estate: 'bg-purple-500',
      cryptocurrency: 'bg-yellow-500',
    };
    return colors[type] || 'bg-gray-500';
  }

  function getStatusLabel(status: string) {
    const labels: Record<string, string> = {
      active: 'Ativo',
      sold: 'Vendido',
      matured: 'Vencido',
      cancelled: 'Cancelado',
    };
    return labels[status] || status;
  }

  function getStatusColor(status: string) {
    const colors: Record<string, string> = {
      active: 'bg-green-500',
      sold: 'bg-blue-500',
      matured: 'bg-gray-500',
      cancelled: 'bg-red-500',
    };
    return colors[status] || 'bg-gray-500';
  }
</script>

{#if loading}
  <div class="flex items-center justify-center py-12">
    <Loading size="lg" />
  </div>
{:else if error && !investment}
  <Card>
    <p class="text-dark-accent-red">{error}</p>
  </Card>
{:else if investment}
  {#if editing}
    <InvestmentForm
      investment={investment}
      onSubmit={handleUpdate}
      onCancel={() => editing = false}
    />
  {:else}
    <div class="space-y-6">
      <div class="flex justify-between items-center">
        <div>
          <h1 class="text-3xl font-bold text-dark-text-primary mb-2">{investment.name}</h1>
          <p class="text-dark-text-secondary">Detalhes do investimento</p>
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
          <h2 class="text-xl font-bold text-dark-text-primary mb-4">Informações do Investimento</h2>
          <div class="space-y-3">
            <div>
              <p class="text-sm text-dark-text-secondary">Nome</p>
              <p class="text-lg font-medium text-dark-text-primary">{investment.name}</p>
            </div>
            {#if investment.symbol}
              <div>
                <p class="text-sm text-dark-text-secondary">Símbolo/Ticker</p>
                <p class="text-lg font-medium text-dark-text-primary">{investment.symbol}</p>
              </div>
            {/if}
            <div>
              <p class="text-sm text-dark-text-secondary">Tipo</p>
              <Badge class={getTypeColor(investment.investment_type)}>
                {getTypeLabel(investment.investment_type)}
              </Badge>
            </div>
            <div>
              <p class="text-sm text-dark-text-secondary">Status</p>
              <Badge class={getStatusColor(investment.status)}>
                {getStatusLabel(investment.status)}
              </Badge>
            </div>
            {#if investment.broker_platform}
              <div>
                <p class="text-sm text-dark-text-secondary">Corretora/Plataforma</p>
                <p class="text-lg font-medium text-dark-text-primary">{investment.broker_platform}</p>
              </div>
            {/if}
            <div>
              <p class="text-sm text-dark-text-secondary">Moeda</p>
              <p class="text-lg font-medium text-dark-text-primary">{investment.currency}</p>
            </div>
            <div>
              <p class="text-sm text-dark-text-secondary">Data de Compra</p>
              <p class="text-lg font-medium text-dark-text-primary">
                {formatDate(investment.purchase_date)}
              </p>
            </div>
          </div>
        </Card>

        <Card>
          <h2 class="text-xl font-bold text-dark-text-primary mb-4">Valores e Performance</h2>
          <div class="space-y-3">
            <div class="flex justify-between">
              <span class="text-sm text-dark-text-secondary">Preço de Compra</span>
              <span class="text-lg font-bold text-dark-text-primary">
                {formatCurrency(investment.purchase_price, investment.currency)}
              </span>
            </div>
            {#if investment.current_price}
              <div class="flex justify-between">
                <span class="text-sm text-dark-text-secondary">Preço Atual</span>
                <span class="text-lg font-bold text-dark-text-primary">
                  {formatCurrency(investment.current_price, investment.currency)}
                </span>
              </div>
            {/if}
            <div class="flex justify-between">
              <span class="text-sm text-dark-text-secondary">Quantidade</span>
              <span class="text-lg font-bold text-dark-text-primary">
                {investment.quantity.toLocaleString('pt-BR')}
              </span>
            </div>
            <div class="pt-3 border-t border-dark-bg-tertiary">
              <div class="flex justify-between mb-2">
                <span class="text-sm text-dark-text-secondary">Valor de Compra Total</span>
                <span class="text-lg font-bold text-dark-text-primary">
                  {formatCurrency(investment.total_purchase_value, investment.currency)}
                </span>
              </div>
              <div class="flex justify-between mb-2">
                <span class="text-sm text-dark-text-secondary">Valor Atual Total</span>
                <span class="text-lg font-bold text-dark-text-primary">
                  {formatCurrency(investment.current_value, investment.currency)}
                </span>
              </div>
              <div class="flex justify-between mb-2">
                <span class="text-sm text-dark-text-secondary">Retorno Total</span>
                <span
                  class="text-lg font-bold"
                  class:text-dark-accent-green={investment.total_return >= 0}
                  class:text-dark-accent-red={investment.total_return < 0}
                >
                  {formatCurrency(investment.total_return, investment.currency)}
                </span>
              </div>
              <div class="flex justify-between">
                <span class="text-sm text-dark-text-secondary">Retorno %</span>
                <span
                  class="text-lg font-bold"
                  class:text-dark-accent-green={investment.return_percentage >= 0}
                  class:text-dark-accent-red={investment.return_percentage < 0}
                >
                  {investment.return_percentage.toFixed(2)}%
                </span>
              </div>
            </div>
            {#if investment.dividend_yield}
              <div class="pt-3 border-t border-dark-bg-tertiary">
                <div class="flex justify-between">
                  <span class="text-sm text-dark-text-secondary">Dividend Yield</span>
                  <span class="text-lg font-bold text-dark-text-primary">
                    {investment.dividend_yield.toFixed(2)}%
                  </span>
                </div>
              </div>
            {/if}
          </div>
        </Card>
      </div>

      {#if investment.notes}
        <Card>
          <h2 class="text-xl font-bold text-dark-text-primary mb-4">Notas</h2>
          <p class="text-dark-text-primary whitespace-pre-wrap">{investment.notes}</p>
        </Card>
      {/if}

      {#if performance}
        <Card>
          <h2 class="text-xl font-bold text-dark-text-primary mb-4">Performance Detalhada</h2>
          <div class="space-y-4">
            <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
              <div>
                <p class="text-sm text-dark-text-secondary">Valor Investido</p>
                <p class="text-2xl font-bold text-dark-text-primary">
                  {formatCurrency(performance.total_purchase_value, investment.currency)}
                </p>
              </div>
              <div>
                <p class="text-sm text-dark-text-secondary">Valor Atual</p>
                <p class="text-2xl font-bold text-dark-text-primary">
                  {formatCurrency(performance.current_value, investment.currency)}
                </p>
              </div>
              <div>
                <p class="text-sm text-dark-text-secondary">Retorno Absoluto</p>
                <p
                  class="text-2xl font-bold"
                  class:text-dark-accent-green={performance.total_return >= 0}
                  class:text-dark-accent-red={performance.total_return < 0}
                >
                  {formatCurrency(performance.total_return, investment.currency)}
                </p>
              </div>
              <div>
                <p class="text-sm text-dark-text-secondary">Retorno Percentual</p>
                <p
                  class="text-2xl font-bold"
                  class:text-dark-accent-green={performance.return_percentage >= 0}
                  class:text-dark-accent-red={performance.return_percentage < 0}
                >
                  {performance.return_percentage.toFixed(2)}%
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
            <p class="text-dark-text-primary">{formatDate(investment.created_at)}</p>
          </div>
          <div>
            <p class="text-dark-text-secondary">Atualizado em</p>
            <p class="text-dark-text-primary">{formatDate(investment.updated_at)}</p>
          </div>
        </div>
      </Card>
    </div>
  {/if}
{/if}

