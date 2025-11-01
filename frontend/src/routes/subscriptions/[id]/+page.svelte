<!-- Subscription Detail Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Card, Button, Loading, Badge } from '$lib/components/ui';
  import { getSubscription, updateSubscription, deleteSubscription } from '$lib/api/subscriptions';
  import { subscriptionStore } from '$lib/stores';
  import type { Subscription } from '../../../types';
  import type { SubscriptionUpdate } from '../../../lib/api/subscriptions';

  interface Props {
    params: Promise<{ id: string }>;
  }

  let { params }: Props = $props();
  let id = $state<string>('');
  let subscription = $state<Subscription | null>(null);
  let loading = $state(true);
  let editing = $state(false);
  let error = $state('');

  $effect(() => {
    params.then((p) => {
      id = p.id;
      loadSubscription();
    });
  });

  async function loadSubscription() {
    if (!id) return;
    
    try {
      loading = true;
      subscription = await getSubscription(id);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao carregar assinatura';
    } finally {
      loading = false;
    }
  }

  async function handleUpdate(data: SubscriptionUpdate) {
    if (!id) return;
    
    try {
      const updated = await updateSubscription(id, data);
      subscriptionStore.update(updated);
      subscription = updated;
      editing = false;
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao atualizar assinatura';
      throw err;
    }
  }

  async function handleDelete() {
    if (!id || !confirm('Tem certeza que deseja excluir esta assinatura?')) {
      return;
    }

    try {
      await deleteSubscription(id);
      subscriptionStore.remove(id);
      window.location.href = '/subscriptions';
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao excluir assinatura';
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

  function isExpired(sub: Subscription) {
    if (!sub.end_date) return false;
    const endDate = new Date(sub.end_date);
    const today = new Date();
    today.setHours(0, 0, 0, 0);
    return endDate < today;
  }
</script>

{#if loading}
  <div class="flex items-center justify-center py-12">
    <Loading size="lg" />
  </div>
{:else if error && !subscription}
  <Card>
    <p class="text-dark-accent-red">{error}</p>
  </Card>
{:else if subscription}
  <div class="space-y-6">
    <div class="flex justify-between items-center">
      <div>
        <h1 class="text-3xl font-bold text-dark-text-primary mb-2">{subscription.name}</h1>
        <p class="text-dark-text-secondary">Detalhes da assinatura</p>
      </div>
      <div class="flex space-x-2">
        <Button variant="secondary" onclick={() => window.location.href = '/subscriptions'}>
          Voltar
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
        <h2 class="text-xl font-bold text-dark-text-primary mb-4">Informações da Assinatura</h2>
        <div class="space-y-3">
          <div>
            <p class="text-sm text-dark-text-secondary">Nome</p>
            <p class="text-lg font-medium text-dark-text-primary">{subscription.name}</p>
          </div>
          {#if subscription.service_name}
            <div>
              <p class="text-sm text-dark-text-secondary">Serviço</p>
              <p class="text-lg font-medium text-dark-text-primary">{subscription.service_name}</p>
            </div>
          {/if}
          {#if subscription.provider_name}
            <div>
              <p class="text-sm text-dark-text-secondary">Provedor</p>
              <p class="text-lg font-medium text-dark-text-primary">{subscription.provider_name}</p>
            </div>
          {/if}
          {#if subscription.description}
            <div>
              <p class="text-sm text-dark-text-secondary">Descrição</p>
              <p class="text-lg font-medium text-dark-text-primary">{subscription.description}</p>
            </div>
          {/if}
          <div>
            <p class="text-sm text-dark-text-secondary">Tipo</p>
            <p class="text-lg font-medium text-dark-text-primary">
              {getSubscriptionTypeLabel(subscription.subscription_type)}
            </p>
          </div>
          <div>
            <p class="text-sm text-dark-text-secondary">Status</p>
            <Badge class={getStatusColor(subscription.status)}>
              {getStatusLabel(subscription.status)}
            </Badge>
          </div>
          {#if isExpired(subscription)}
            <div>
              <Badge class="bg-red-500">Expirada</Badge>
            </div>
          {/if}
          <div>
            <p class="text-sm text-dark-text-secondary">Status Ativo</p>
            {#if subscription.is_active}
              <Badge variant="success">Ativa</Badge>
            {:else}
              <Badge variant="default">Inativa</Badge>
            {/if}
          </div>
        </div>
      </Card>

      <Card>
        <h2 class="text-xl font-bold text-dark-text-primary mb-4">Valores e Cobrança</h2>
        <div class="space-y-3">
          <div class="flex justify-between">
            <span class="text-sm text-dark-text-secondary">Valor</span>
            <span class="text-lg font-bold text-dark-text-primary">
              {formatCurrency(subscription.amount)}
            </span>
          </div>
          <div class="flex justify-between">
            <span class="text-sm text-dark-text-secondary">Frequência</span>
            <span class="text-lg font-medium text-dark-text-primary">
              {getBillingFrequencyLabel(subscription.billing_frequency)}
            </span>
          </div>
          <div class="flex justify-between">
            <span class="text-sm text-dark-text-secondary">Data de Início</span>
            <span class="text-lg font-medium text-dark-text-primary">
              {formatDate(subscription.start_date)}
            </span>
          </div>
          {#if subscription.next_billing_date}
            <div class="flex justify-between">
              <span class="text-sm text-dark-text-secondary">Próxima Cobrança</span>
              <span class="text-lg font-medium text-dark-text-primary">
                {formatDate(subscription.next_billing_date)}
              </span>
            </div>
          {/if}
          {#if subscription.end_date}
            <div class="flex justify-between">
              <span class="text-sm text-dark-text-secondary">Data de Término</span>
              <span class="text-lg font-medium {isExpired(subscription) ? 'text-red-500' : 'text-dark-text-primary'}">
                {formatDate(subscription.end_date)}
              </span>
            </div>
          {/if}
          {#if subscription.cancellation_date}
            <div class="flex justify-between">
              <span class="text-sm text-dark-text-secondary">Data de Cancelamento</span>
              <span class="text-lg font-medium text-dark-text-primary">
                {formatDate(subscription.cancellation_date)}
              </span>
            </div>
          {/if}
        </div>
      </Card>
    </div>

    <Card>
      <h2 class="text-xl font-bold text-dark-text-primary mb-4">Informações Adicionais</h2>
      <div class="grid grid-cols-2 gap-4 text-sm">
        <div>
          <p class="text-dark-text-secondary">Criado em</p>
          <p class="text-dark-text-primary">
            {formatDate(subscription.created_at)}
          </p>
        </div>
        <div>
          <p class="text-dark-text-secondary">Atualizado em</p>
          <p class="text-dark-text-primary">
            {formatDate(subscription.updated_at)}
          </p>
        </div>
      </div>
    </Card>
  </div>
{/if}

