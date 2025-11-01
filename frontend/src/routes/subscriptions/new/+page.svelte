<!-- New Subscription Page -->
<script lang="ts">
  import { Card, Button, Loading } from '$lib/components/ui';
  import { createSubscription } from '$lib/api/subscriptions';
  import { subscriptionStore } from '$lib/stores';
  import type { SubscriptionCreate } from '$lib/api/subscriptions';

  let loading = $state(false);
  let error = $state('');
  let formData = $state<SubscriptionCreate>({
    name: '',
    description: '',
    service_name: '',
    provider_name: '',
    subscription_type: 'other',
    amount: 0,
    billing_frequency: 'monthly',
    start_date: new Date().toISOString().split('T')[0],
    end_date: '',
    next_billing_date: '',
    cancellation_date: '',
    wallet_id: '',
    category_id: '',
    status: 'active',
    is_active: true,
  });

  async function handleSubmit() {
    if (!formData.name || !formData.amount || !formData.start_date) {
      error = 'Preencha todos os campos obrigatórios';
      return;
    }

    try {
      loading = true;
      error = '';
      const subscription = await createSubscription(formData);
      subscriptionStore.add(subscription);
      window.location.href = '/subscriptions';
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao criar assinatura';
    } finally {
      loading = false;
    }
  }

  function handleCancel() {
    window.location.href = '/subscriptions';
  }
</script>

<div class="space-y-6">
  <div>
    <h1 class="text-3xl font-bold text-dark-text-primary mb-2">Nova Assinatura</h1>
    <p class="text-dark-text-secondary">Cadastre uma nova assinatura recorrente</p>
  </div>

  {#if error}
    <Card>
      <p class="text-dark-accent-red">{error}</p>
    </Card>
  {/if}

  <Card>
    <form onsubmit={(e) => { e.preventDefault(); handleSubmit(); }} class="space-y-6">
      <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div>
          <label for="name" class="block text-sm font-medium text-dark-text-primary mb-2">
            Nome <span class="text-red-500">*</span>
          </label>
          <input
            type="text"
            id="name"
            bind:value={formData.name}
            required
            class="w-full px-4 py-2 border border-dark-bg-tertiary rounded-lg bg-dark-bg-secondary text-dark-text-primary focus:outline-none focus:ring-2 focus:ring-primary"
            placeholder="Ex: Netflix"
          />
        </div>

        <div>
          <label for="service_name" class="block text-sm font-medium text-dark-text-primary mb-2">
            Serviço
          </label>
          <input
            type="text"
            id="service_name"
            bind:value={formData.service_name}
            class="w-full px-4 py-2 border border-dark-bg-tertiary rounded-lg bg-dark-bg-secondary text-dark-text-primary focus:outline-none focus:ring-2 focus:ring-primary"
            placeholder="Ex: Netflix Premium"
          />
        </div>

        <div>
          <label for="provider_name" class="block text-sm font-medium text-dark-text-primary mb-2">
            Provedor
          </label>
          <input
            type="text"
            id="provider_name"
            bind:value={formData.provider_name}
            class="w-full px-4 py-2 border border-dark-bg-tertiary rounded-lg bg-dark-bg-secondary text-dark-text-primary focus:outline-none focus:ring-2 focus:ring-primary"
            placeholder="Ex: Netflix Inc."
          />
        </div>

        <div>
          <label for="subscription_type" class="block text-sm font-medium text-dark-text-primary mb-2">
            Tipo
          </label>
          <select
            id="subscription_type"
            bind:value={formData.subscription_type}
            class="w-full px-4 py-2 border border-dark-bg-tertiary rounded-lg bg-dark-bg-secondary text-dark-text-primary focus:outline-none focus:ring-2 focus:ring-primary"
          >
            <option value="streaming">Streaming</option>
            <option value="software">Software</option>
            <option value="gym">Academia</option>
            <option value="music">Música</option>
            <option value="news">Notícias</option>
            <option value="cloud">Nuvem</option>
            <option value="other">Outro</option>
          </select>
        </div>

        <div>
          <label for="amount" class="block text-sm font-medium text-dark-text-primary mb-2">
            Valor <span class="text-red-500">*</span>
          </label>
          <input
            type="number"
            id="amount"
            bind:value={formData.amount}
            required
            min="0"
            step="0.01"
            class="w-full px-4 py-2 border border-dark-bg-tertiary rounded-lg bg-dark-bg-secondary text-dark-text-primary focus:outline-none focus:ring-2 focus:ring-primary"
            placeholder="0.00"
          />
        </div>

        <div>
          <label for="billing_frequency" class="block text-sm font-medium text-dark-text-primary mb-2">
            Frequência de Cobrança <span class="text-red-500">*</span>
          </label>
          <select
            id="billing_frequency"
            bind:value={formData.billing_frequency}
            required
            class="w-full px-4 py-2 border border-dark-bg-tertiary rounded-lg bg-dark-bg-secondary text-dark-text-primary focus:outline-none focus:ring-2 focus:ring-primary"
          >
            <option value="daily">Diária</option>
            <option value="weekly">Semanal</option>
            <option value="monthly">Mensal</option>
            <option value="quarterly">Trimestral</option>
            <option value="annual">Anual</option>
          </select>
        </div>

        <div>
          <label for="start_date" class="block text-sm font-medium text-dark-text-primary mb-2">
            Data de Início <span class="text-red-500">*</span>
          </label>
          <input
            type="date"
            id="start_date"
            bind:value={formData.start_date}
            required
            class="w-full px-4 py-2 border border-dark-bg-tertiary rounded-lg bg-dark-bg-secondary text-dark-text-primary focus:outline-none focus:ring-2 focus:ring-primary"
          />
        </div>

        <div>
          <label for="end_date" class="block text-sm font-medium text-dark-text-primary mb-2">
            Data de Término
          </label>
          <input
            type="date"
            id="end_date"
            bind:value={formData.end_date}
            class="w-full px-4 py-2 border border-dark-bg-tertiary rounded-lg bg-dark-bg-secondary text-dark-text-primary focus:outline-none focus:ring-2 focus:ring-primary"
          />
        </div>

        <div>
          <label for="next_billing_date" class="block text-sm font-medium text-dark-text-primary mb-2">
            Próxima Cobrança
          </label>
          <input
            type="date"
            id="next_billing_date"
            bind:value={formData.next_billing_date}
            class="w-full px-4 py-2 border border-dark-bg-tertiary rounded-lg bg-dark-bg-secondary text-dark-text-primary focus:outline-none focus:ring-2 focus:ring-primary"
          />
        </div>

        <div>
          <label for="cancellation_date" class="block text-sm font-medium text-dark-text-primary mb-2">
            Data de Cancelamento
          </label>
          <input
            type="date"
            id="cancellation_date"
            bind:value={formData.cancellation_date}
            class="w-full px-4 py-2 border border-dark-bg-tertiary rounded-lg bg-dark-bg-secondary text-dark-text-primary focus:outline-none focus:ring-2 focus:ring-primary"
          />
        </div>

        <div>
          <label for="status" class="block text-sm font-medium text-dark-text-primary mb-2">
            Status
          </label>
          <select
            id="status"
            bind:value={formData.status}
            class="w-full px-4 py-2 border border-dark-bg-tertiary rounded-lg bg-dark-bg-secondary text-dark-text-primary focus:outline-none focus:ring-2 focus:ring-primary"
          >
            <option value="active">Ativa</option>
            <option value="paused">Pausada</option>
            <option value="cancelled">Cancelada</option>
            <option value="expired">Expirada</option>
          </select>
        </div>

        <div class="flex items-center">
          <input
            type="checkbox"
            id="is_active"
            bind:checked={formData.is_active}
            class="w-4 h-4 text-primary bg-dark-bg-secondary border-dark-bg-tertiary rounded focus:ring-primary"
          />
          <label for="is_active" class="ml-2 text-sm font-medium text-dark-text-primary">
            Ativa
          </label>
        </div>
      </div>

      <div>
        <label for="description" class="block text-sm font-medium text-dark-text-primary mb-2">
          Descrição
        </label>
        <textarea
          id="description"
          bind:value={formData.description}
          rows="3"
          class="w-full px-4 py-2 border border-dark-bg-tertiary rounded-lg bg-dark-bg-secondary text-dark-text-primary focus:outline-none focus:ring-2 focus:ring-primary"
          placeholder="Descrição opcional da assinatura"
        ></textarea>
      </div>

      <div class="flex justify-end space-x-4 pt-4 border-t border-dark-bg-tertiary">
        <Button type="button" variant="ghost" onclick={handleCancel}>
          Cancelar
        </Button>
        <Button type="submit" variant="primary" disabled={loading}>
          {loading ? 'Criando...' : 'Criar Assinatura'}
        </Button>
      </div>
    </form>
  </Card>
</div>

