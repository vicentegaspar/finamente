<!-- New Debt Page -->
<script lang="ts">
  import DebtForm from '$lib/components/forms/DebtForm.svelte';
  import { createDebt } from '$lib/api/debts';
  import { debtStore } from '$lib/stores';
  import type { DebtCreate } from '$lib/api/debts';

  async function handleSubmit(data: DebtCreate) {
    const debt = await createDebt(data);
    debtStore.add(debt);
    window.location.href = '/debts';
  }

  function handleCancel() {
    window.location.href = '/debts';
  }
</script>

<div class="space-y-6">
  <div>
    <h1 class="text-3xl font-bold text-dark-text-primary mb-2">Nova Dívida</h1>
    <p class="text-dark-text-secondary">Cadastre uma nova dívida</p>
  </div>

  <DebtForm onSubmit={handleSubmit} onCancel={handleCancel} />
</div>

