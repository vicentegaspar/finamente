<!-- Wallets List Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Card, Button, Loading, Badge } from '$lib/components/ui';
  import { getWallets, deleteWallet } from '$lib/api/wallets';
  import { walletStore } from '$lib/stores';
  import type { Wallet } from '../../types';

  let wallets = $state<Wallet[]>([]);
  let loading = $state(true);
  let error = $state('');

  $effect(() => {
    walletStore.subscribeList((walletsList) => {
      wallets = walletsList;
    });
  });

  onMount(async () => {
    try {
      loading = true;
      const walletsList = await getWallets();
      walletStore.set(walletsList);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao carregar carteiras';
    } finally {
      loading = false;
    }
  });

  async function handleDelete(id: string) {
    if (!confirm('Tem certeza que deseja excluir esta carteira?')) {
      return;
    }

    try {
      await deleteWallet(id);
      walletStore.remove(id);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao excluir carteira';
    }
  }

  function formatCurrency(value: number, currencyCode: string) {
    return new Intl.NumberFormat('pt-BR', {
      style: 'currency',
      currency: currencyCode,
    }).format(value);
  }
</script>

<div class="space-y-6">
  <div class="flex justify-between items-center">
    <div>
      <h1 class="text-3xl font-bold text-dark-text-primary mb-2">Carteiras</h1>
      <p class="text-dark-text-secondary">Gerencie suas carteiras financeiras</p>
    </div>
    <Button variant="primary" onclick={() => window.location.href = '/wallets/new'}>
      + Nova Carteira
    </Button>
  </div>

  {#if loading}
    <div class="flex items-center justify-center py-12">
      <Loading size="lg" />
    </div>
  {:else if error}
    <Card>
      <p class="text-dark-accent-red">{error}</p>
    </Card>
  {:else if wallets.length === 0}
    <Card>
      <div class="text-center py-12">
        <p class="text-dark-text-secondary mb-4">Nenhuma carteira cadastrada</p>
        <Button variant="primary" onclick={() => window.location.href = '/wallets/new'}>
          Criar Primeira Carteira
        </Button>
      </div>
    </Card>
  {:else}
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      {#each wallets as wallet}
        <Card hover>
          <div class="space-y-4">
            <div class="flex justify-between items-start">
              <div>
                <h3 class="text-xl font-bold text-dark-text-primary">{wallet.name}</h3>
                {#if wallet.description}
                  <p class="text-sm text-dark-text-secondary mt-1">
                    {wallet.description}
                  </p>
                {/if}
              </div>
              {#if wallet.is_active}
                <Badge variant="success">Ativa</Badge>
              {:else}
                <Badge variant="default">Inativa</Badge>
              {/if}
            </div>

            <div class="space-y-2">
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Saldo Inicial:</span>
                <span class="font-medium text-dark-text-primary">
                  {formatCurrency(wallet.initial_balance, wallet.currency)}
                </span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Moeda:</span>
                <span class="font-medium text-dark-text-primary">
                  {wallet.currency}
                </span>
              </div>
            </div>

            <div class="flex items-center justify-between pt-4 border-t border-dark-bg-tertiary">
              <div class="flex space-x-2">
                <Button
                  variant="ghost"
                  size="sm"
                  onclick={() => window.location.href = `/wallets/${wallet.id}`}
                >
                  Ver
                </Button>
                <Button
                  variant="danger"
                  size="sm"
                  onclick={() => handleDelete(wallet.id)}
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

