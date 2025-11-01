<!-- New Budget Page -->
<script lang="ts">
  import BudgetForm from '$lib/components/forms/BudgetForm.svelte';
  import { createBudget } from '$lib/api/budgets';
  import { budgetStore } from '$lib/stores';
  import type { BudgetCreate } from '$lib/api/budgets';

  async function handleSubmit(data: BudgetCreate) {
    const budget = await createBudget(data);
    budgetStore.add(budget);
    window.location.href = '/budgets';
  }

  function handleCancel() {
    window.location.href = '/budgets';
  }
</script>

<div class="space-y-6">
  <div>
    <h1 class="text-3xl font-bold text-dark-text-primary mb-2">Novo Orçamento</h1>
    <p class="text-dark-text-secondary">Crie um novo orçamento para controlar seus gastos</p>
  </div>

  <BudgetForm onSubmit={handleSubmit} onCancel={handleCancel} />
</div>

