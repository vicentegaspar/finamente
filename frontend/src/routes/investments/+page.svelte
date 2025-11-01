<!-- Investments List Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Card, Button, Loading, Badge } from '$lib/components/ui';
  import { getInvestments, deleteInvestment } from '$lib/api/investments';
  import { investmentStore } from '$lib/stores';
  import type { Investment } from '../../types';

  let investments = $state<Investment[]>([]);
  let loading = $state(true);
  let error = $state('');
  let typeFilter = $state<string>('');
  let statusFilter = $state<string>('');

  $effect(() => {
    investmentStore.subscribe((investmentsList) => {
      investments = investmentsList;
    });
  });

  onMount(async () => {
    await loadInvestments();
  });

  async function loadInvestments() {
    try {
      loading = true;
      const params: { investment_type?: string; status?: string } = {};
      if (typeFilter) {
        params.investment_type = typeFilter;
      }
      if (statusFilter) {
        params.status = statusFilter;
      }
      const investmentsList = await getInvestments(params);
      investmentStore.set(investmentsList);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao carregar investimentos';
    } finally {
      loading = false;
    }
  }

  async function handleDelete(id: string) {
    if (!confirm('Tem certeza que deseja excluir este investimento?')) {
      return;
    }

    try {
      await deleteInvestment(id);
      investmentStore.remove(id);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao excluir investimento';
    }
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
</script>

<div class="space-y-6">
  <div class="flex justify-between items-center">
    <div>
      <h1 class="text-3xl font-bold text-dark-text-primary mb-2">Investimentos</h1>
      <p class="text-dark-text-secondary">Gerencie seus investimentos e portfolio</p>
    </div>
    <Button variant="primary" onclick={() => window.location.href = '/investments/new'}>
      + Novo Investimento
    </Button>
  </div>

  <!-- Filters -->
  <div class="flex gap-4 items-center flex-wrap">
    <div class="flex gap-2">
      <Button
        variant={typeFilter === '' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { typeFilter = ''; await loadInvestments(); }}
      >
        Todos os Tipos
      </Button>
      <Button
        variant={typeFilter === 'stocks' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { typeFilter = 'stocks'; await loadInvestments(); }}
      >
        Ações
      </Button>
      <Button
        variant={typeFilter === 'fixed_income' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { typeFilter = 'fixed_income'; await loadInvestments(); }}
      >
        Renda Fixa
      </Button>
      <Button
        variant={typeFilter === 'real_estate' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { typeFilter = 'real_estate'; await loadInvestments(); }}
      >
        Imóveis
      </Button>
      <Button
        variant={typeFilter === 'cryptocurrency' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { typeFilter = 'cryptocurrency'; await loadInvestments(); }}
      >
        Criptomoedas
      </Button>
    </div>
    <div class="flex gap-2">
      <Button
        variant={statusFilter === '' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { statusFilter = ''; await loadInvestments(); }}
      >
        Todos
      </Button>
      <Button
        variant={statusFilter === 'active' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { statusFilter = 'active'; await loadInvestments(); }}
      >
        Ativos
      </Button>
      <Button
        variant={statusFilter === 'sold' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { statusFilter = 'sold'; await loadInvestments(); }}
      >
        Vendidos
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
  {:else if investments.length === 0}
    <Card>
      <div class="text-center py-12">
        <p class="text-dark-text-secondary mb-4">Nenhum investimento cadastrado</p>
        <Button variant="primary" onclick={() => window.location.href = '/investments/new'}>
          Criar Primeiro Investimento
        </Button>
      </div>
    </Card>
  {:else}
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      {#each investments as investment}
        <Card hover>
          <div class="space-y-4">
            <div class="flex justify-between items-start">
              <div>
                <h3 class="text-xl font-bold text-dark-text-primary">{investment.name}</h3>
                {#if investment.symbol}
                  <p class="text-sm text-dark-text-secondary mt-1">
                    {investment.symbol}
                  </p>
                {/if}
              </div>
              <div class="flex flex-col gap-2">
                <Badge class={getTypeColor(investment.investment_type)}>
                  {getTypeLabel(investment.investment_type)}
                </Badge>
                <Badge class={getStatusColor(investment.status)}>
                  {getStatusLabel(investment.status)}
                </Badge>
              </div>
            </div>

            <div class="space-y-2">
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Valor de Compra:</span>
                <span class="font-medium text-dark-text-primary">
                  {formatCurrency(investment.total_purchase_value, investment.currency)}
                </span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Valor Atual:</span>
                <span class="font-medium text-dark-text-primary">
                  {formatCurrency(investment.current_value, investment.currency)}
                </span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Retorno Total:</span>
                <span
                  class="font-medium"
                  class:text-dark-accent-green={investment.total_return >= 0}
                  class:text-dark-accent-red={investment.total_return < 0}
                >
                  {formatCurrency(investment.total_return, investment.currency)}
                </span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Retorno %:</span>
                <span
                  class="font-medium"
                  class:text-dark-accent-green={investment.return_percentage >= 0}
                  class:text-dark-accent-red={investment.return_percentage < 0}
                >
                  {investment.return_percentage.toFixed(2)}%
                </span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Quantidade:</span>
                <span class="font-medium text-dark-text-primary">
                  {investment.quantity.toLocaleString('pt-BR')}
                </span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Data de Compra:</span>
                <span class="font-medium text-dark-text-primary">
                  {formatDate(investment.purchase_date)}
                </span>
              </div>
            </div>

            <div class="flex items-center justify-between pt-4 border-t border-dark-bg-tertiary">
              <div class="flex space-x-2">
                <Button
                  variant="ghost"
                  size="sm"
                  onclick={() => window.location.href = `/investments/${investment.id}`}
                >
                  Ver
                </Button>
                <Button
                  variant="danger"
                  size="sm"
                  onclick={() => handleDelete(investment.id)}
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

