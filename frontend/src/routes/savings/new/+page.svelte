<!-- New Savings Goal Page -->
<script lang="ts">
  import SavingsForm from '$lib/components/forms/SavingsForm.svelte';
  import { createSavingsGoal } from '$lib/api/savings';
  import { savingsStore } from '$lib/stores';
  import type { SavingsGoalCreate } from '$lib/api/savings';

  async function handleSubmit(data: SavingsGoalCreate) {
    const goal = await createSavingsGoal(data);
    savingsStore.add(goal);
    window.location.href = '/savings';
  }

  function handleCancel() {
    window.location.href = '/savings';
  }
</script>

<div class="space-y-6">
  <div>
    <h1 class="text-3xl font-bold text-dark-text-primary mb-2">Nova Meta de Economia</h1>
    <p class="text-dark-text-secondary">Crie uma nova meta de poupança</p>
  </div>

  <SavingsForm onSubmit={handleSubmit} onCancel={handleCancel} />
</div>

