<!-- Subscriptions List Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Card, Button, Loading, Badge } from '$lib/components/ui';
  import { getSubscriptions, deleteSubscription } from '$lib/api/subscriptions';
  import { subscriptionStore } from '$lib/stores';
  import type { Subscription } from '../../types';

  let subscriptions = $state<Subscription[]>([]);
  let loading = $state(true);
  let error = $state('');
  let statusFilter = $state<string>('');
  let subscriptionTypeFilter = $state<string>('');
  let billingFrequencyFilter = $state<string>('');
  let activeFilter = $state<boolean | undefined>(undefined);

  $effect(() => {
    subscriptionStore.subscribe((subscriptionsList) => {
      subscriptions = subscriptionsList;
    });
  });

  onMount(async () => {
    await loadSubscriptions();
  });

  async function loadSubscriptions() {
    try {
      loading = true;
      const params: {
        status?: string;
        subscription_type?: string;
        billing_frequency?: string;
        is_active?: boolean;
      } = {};
      if (statusFilter) {
        params.status = statusFilter;
      }
      if (subscriptionTypeFilter) {
        params.subscription_type = subscriptionTypeFilter;
      }
      if (billingFrequencyFilter) {
        params.billing_frequency = billingFrequencyFilter;
      }
      if (activeFilter !== undefined) {
        params.is_active = activeFilter;
      }
      const subscriptionsList = await getSubscriptions(params);
      subscriptionStore.set(subscriptionsList);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao carregar assinaturas';
    } finally {
      loading = false;
    }
  }

  async function handleDelete(id: string) {
    if (!confirm('Tem certeza que deseja excluir esta assinatura?')) {
      return;
    }

    try {
      await deleteSubscription(id);
      subscriptionStore.remove(id);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao excluir assinatura';
    }
  }

  function getSubscriptionTypeLabel(type: string) {
    const labels: Record<string, string> = {
      streaming: 'Streaming',
      software: 'Software',
      gym: 'Academia',
      music: 'Música',
      news: 'Notícias',
      cloud: 'Nuvem',
      other: 'Outro',
    };
    return labels[type] || type;
  }

  function getBillingFrequencyLabel(frequency: string) {
    const labels: Record<string, string> = {
      daily: 'Diária',
      weekly: 'Semanal',
      monthly: 'Mensal',
      quarterly: 'Trimestral',
      annual: 'Anual',
    };
    return labels[frequency] || frequency;
  }

  function getStatusColor(status: string) {
    const colors: Record<string, string> = {
      active: 'bg-green-500',
      paused: 'bg-yellow-500',
      cancelled: 'bg-gray-500',
      expired: 'bg-red-500',
    };
    return colors[status] || 'bg-gray-500';
  }

  function getStatusLabel(status: string) {
    const labels: Record<string, string> = {
      active: 'Ativa',
      paused: 'Pausada',
      cancelled: 'Cancelada',
      expired: 'Expirada',
    };
    return labels[status] || status;
  }

  function isExpired(subscription: Subscription) {
    if (!subscription.end_date) return false;
    const endDate = new Date(subscription.end_date);
    const today = new Date();
    today.setHours(0, 0, 0, 0);
    return endDate < today;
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
      <h1 class="text-3xl font-bold text-dark-text-primary mb-2">Assinaturas</h1>
      <p class="text-dark-text-secondary">Gerencie suas assinaturas recorrentes</p>
    </div>
    <Button variant="primary" onclick={() => window.location.href = '/subscriptions/new'}>
      + Nova Assinatura
    </Button>
  </div>

  <!-- Filters -->
  <div class="flex flex-wrap gap-4 items-center">
    <div class="flex gap-2">
      <Button
        variant={statusFilter === '' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { statusFilter = ''; await loadSubscriptions(); }}
      >
        Todas
      </Button>
      <Button
        variant={statusFilter === 'active' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { statusFilter = 'active'; await loadSubscriptions(); }}
      >
        Ativas
      </Button>
      <Button
        variant={statusFilter === 'paused' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { statusFilter = 'paused'; await loadSubscriptions(); }}
      >
        Pausadas
      </Button>
      <Button
        variant={statusFilter === 'cancelled' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { statusFilter = 'cancelled'; await loadSubscriptions(); }}
      >
        Canceladas
      </Button>
    </div>
    <div class="flex gap-2">
      <Button
        variant={activeFilter === undefined ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { activeFilter = undefined; await loadSubscriptions(); }}
      >
        Todas
      </Button>
      <Button
        variant={activeFilter === true ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { activeFilter = true; await loadSubscriptions(); }}
      >
        Ativas
      </Button>
      <Button
        variant={activeFilter === false ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { activeFilter = false; await loadSubscriptions(); }}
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
  {:else if subscriptions.length === 0}
    <Card>
      <div class="text-center py-12">
        <p class="text-dark-text-secondary mb-4">Nenhuma assinatura cadastrada</p>
        <Button variant="primary" onclick={() => window.location.href = '/subscriptions/new'}>
          Criar Primeira Assinatura
        </Button>
      </div>
    </Card>
  {:else}
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      {#each subscriptions as subscription}
        <Card hover>
          <div class="space-y-4">
            <div class="flex justify-between items-start">
              <div>
                <h3 class="text-xl font-bold text-dark-text-primary">{subscription.name}</h3>
                {#if subscription.service_name}
                  <p class="text-sm text-dark-text-secondary mt-1">
                    {subscription.service_name}
                  </p>
                {/if}
                {#if subscription.description}
                  <p class="text-sm text-dark-text-secondary mt-1">
                    {subscription.description}
                  </p>
                {/if}
              </div>
              <Badge class={getStatusColor(subscription.status)}>
                {getStatusLabel(subscription.status)}
              </Badge>
            </div>

            <div class="space-y-2">
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Tipo:</span>
                <span class="font-medium text-dark-text-primary">
                  {getSubscriptionTypeLabel(subscription.subscription_type)}
                </span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Valor:</span>
                <span class="font-medium text-dark-text-primary">
                  {formatCurrency(subscription.amount)}
                </span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Frequência:</span>
                <span class="font-medium text-dark-text-primary">
                  {getBillingFrequencyLabel(subscription.billing_frequency)}
                </span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Início:</span>
                <span class="font-medium text-dark-text-primary">
                  {formatDate(subscription.start_date)}
                </span>
              </div>
              {#if subscription.next_billing_date}
                <div class="flex justify-between text-sm">
                  <span class="text-dark-text-secondary">Próxima Cobrança:</span>
                  <span class="font-medium text-dark-text-primary">
                    {formatDate(subscription.next_billing_date)}
                  </span>
                </div>
              {/if}
              {#if subscription.end_date}
                <div class="flex justify-between text-sm">
                  <span class="text-dark-text-secondary">Término:</span>
                  <span class="font-medium {isExpired(subscription) ? 'text-red-500' : 'text-dark-text-primary'}">
                    {formatDate(subscription.end_date)}
                  </span>
                </div>
              {/if}
              {#if subscription.cancellation_date}
                <div class="flex justify-between text-sm">
                  <span class="text-dark-text-secondary">Cancelamento:</span>
                  <span class="font-medium text-dark-text-primary">
                    {formatDate(subscription.cancellation_date)}
                  </span>
                </div>
              {/if}
            </div>

            <div class="flex items-center justify-between pt-4 border-t border-dark-bg-tertiary">
              {#if subscription.is_active}
                <Badge variant="success">Ativa</Badge>
              {:else}
                <Badge variant="default">Inativa</Badge>
              {/if}

              <div class="flex space-x-2">
                <Button
                  variant="ghost"
                  size="sm"
                  onclick={() => window.location.href = `/subscriptions/${subscription.id}`}
                >
                  Ver
                </Button>
                <Button
                  variant="danger"
                  size="sm"
                  onclick={() => handleDelete(subscription.id)}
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

