<!-- New Wallet Page -->
<script lang="ts">
  import WalletForm from '$lib/components/forms/WalletForm.svelte';
  import { createWallet } from '$lib/api/wallets';
  import { walletStore } from '$lib/stores';
  import type { WalletCreate } from '$lib/api/wallets';

  async function handleSubmit(data: WalletCreate) {
    const wallet = await createWallet(data);
    walletStore.add(wallet);
    window.location.href = '/wallets';
  }

  function handleCancel() {
    window.location.href = '/wallets';
  }
</script>

<div class="space-y-6">
  <div>
    <h1 class="text-3xl font-bold text-dark-text-primary mb-2">Nova Carteira</h1>
    <p class="text-dark-text-secondary">Cadastre uma nova carteira financeira</p>
  </div>

  <WalletForm onSubmit={handleSubmit} onCancel={handleCancel} />
</div>

