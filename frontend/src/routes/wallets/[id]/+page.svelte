<!-- Wallet Detail Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Card, Button, Loading, Badge } from '$lib/components/ui';
  import WalletForm from '$lib/components/forms/WalletForm.svelte';
  import { getWallet, updateWallet, deleteWallet, setActiveWallet } from '$lib/api/wallets';
  import { walletStore } from '$lib/stores';
  import type { Wallet } from '../../../types';
  import type { WalletUpdate } from '../../../lib/api/wallets';

  interface Props {
    params: Promise<{ id: string }>;
  }

  let { params }: Props = $props();
  let id = $state<string>('');
  let wallet = $state<Wallet | null>(null);
  let loading = $state(true);
  let editing = $state(false);
  let error = $state('');

  $effect(() => {
    params.then((p) => {
      id = p.id;
      loadWallet();
    });
  });

  async function loadWallet() {
    if (!id) return;
    
    try {
      loading = true;
      wallet = await getWallet(id);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao carregar carteira';
    } finally {
      loading = false;
    }
  }

  async function handleUpdate(data: WalletUpdate) {
    if (!id) return;
    
    try {
      const updated = await updateWallet(id, data);
      walletStore.update(updated);
      wallet = updated;
      editing = false;
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao atualizar carteira';
      throw err;
    }
  }

  async function handleDelete() {
    if (!id || !confirm('Tem certeza que deseja excluir esta carteira?')) {
      return;
    }

    try {
      await deleteWallet(id);
      walletStore.remove(id);
      window.location.href = '/wallets';
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao excluir carteira';
    }
  }

  async function handleSetActive() {
    if (!id) return;

    try {
      const updated = await setActiveWallet(id);
      walletStore.update(updated);
      walletStore.setActive(updated);
      wallet = updated;
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao definir carteira como ativa';
    }
  }

  function formatCurrency(value: number, currencyCode: string) {
    return new Intl.NumberFormat('pt-BR', {
      style: 'currency',
      currency: currencyCode,
    }).format(value);
  }

  function formatDate(dateString: string) {
    return new Date(dateString).toLocaleDateString('pt-BR');
  }
</script>

{#if loading}
  <div class="flex items-center justify-center py-12">
    <Loading size="lg" />
  </div>
{:else if error && !wallet}
  <Card>
    <p class="text-dark-accent-red">{error}</p>
  </Card>
{:else if wallet}
  {#if editing}
    <WalletForm
      wallet={wallet}
      onSubmit={handleUpdate}
      onCancel={() => editing = false}
    />
  {:else}
    <div class="space-y-6">
      <div class="flex justify-between items-center">
        <div>
          <h1 class="text-3xl font-bold text-dark-text-primary mb-2">{wallet.name}</h1>
          <p class="text-dark-text-secondary">Detalhes da carteira financeira</p>
        </div>
        <div class="flex space-x-2">
          {#if !wallet.is_active}
            <Button variant="secondary" onclick={handleSetActive}>
              Definir como Ativa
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
          <h2 class="text-xl font-bold text-dark-text-primary mb-4">Informações da Carteira</h2>
          <div class="space-y-3">
            <div>
              <p class="text-sm text-dark-text-secondary">Nome</p>
              <p class="text-lg font-medium text-dark-text-primary">{wallet.name}</p>
            </div>
            {#if wallet.description}
              <div>
                <p class="text-sm text-dark-text-secondary">Descrição</p>
                <p class="text-lg font-medium text-dark-text-primary">{wallet.description}</p>
              </div>
            {/if}
            <div>
              <p class="text-sm text-dark-text-secondary">Status</p>
              {#if wallet.is_active}
                <Badge variant="success">Ativa</Badge>
              {:else}
                <Badge variant="default">Inativa</Badge>
              {/if}
            </div>
          </div>
        </Card>

        <Card>
          <h2 class="text-xl font-bold text-dark-text-primary mb-4">Valores e Moeda</h2>
          <div class="space-y-3">
            <div class="flex justify-between">
              <span class="text-sm text-dark-text-secondary">Saldo Inicial</span>
              <span class="text-lg font-bold text-dark-text-primary">
                {formatCurrency(wallet.initial_balance, wallet.currency)}
              </span>
            </div>
            <div class="flex justify-between">
              <span class="text-sm text-dark-text-secondary">Moeda</span>
              <span class="text-lg font-medium text-dark-text-primary">
                {wallet.currency}
              </span>
            </div>
          </div>
        </Card>
      </div>

      <Card>
        <h2 class="text-xl font-bold text-dark-text-primary mb-4">Informações Adicionais</h2>
        <div class="grid grid-cols-2 gap-4 text-sm">
          <div>
            <p class="text-dark-text-secondary">Criado em</p>
            <p class="text-dark-text-primary">
              {formatDate(wallet.created_at)}
            </p>
          </div>
          <div>
            <p class="text-dark-text-secondary">Atualizado em</p>
            <p class="text-dark-text-primary">
              {formatDate(wallet.updated_at)}
            </p>
          </div>
        </div>
      </Card>
    </div>
  {/if}
{/if}

