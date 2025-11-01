<!-- New Transaction Page -->
<script lang="ts">
  import TransactionForm from '$lib/components/forms/TransactionForm.svelte';
  import { createTransaction } from '$lib/api/transactions';
  import { transactionStore } from '$lib/stores';
  import type { TransactionCreate } from '$lib/api/transactions';

  async function handleSubmit(data: TransactionCreate) {
    const transaction = await createTransaction(data);
    transactionStore.add(transaction);
    window.location.href = '/transactions';
  }

  function handleCancel() {
    window.location.href = '/transactions';
  }
</script>

<div class="space-y-6">
  <div>
    <h1 class="text-3xl font-bold text-dark-text-primary mb-2">Nova Transação</h1>
    <p class="text-dark-text-secondary">Registre uma nova transação financeira</p>
  </div>

  <TransactionForm onSubmit={handleSubmit} onCancel={handleCancel} />
</div>

