<!-- New Investment Page -->
<script lang="ts">
  import InvestmentForm from '$lib/components/forms/InvestmentForm.svelte';
  import { createInvestment } from '$lib/api/investments';
  import { investmentStore } from '$lib/stores';
  import type { InvestmentCreate } from '$lib/api/investments';

  async function handleSubmit(data: InvestmentCreate) {
    const investment = await createInvestment(data);
    investmentStore.add(investment);
    window.location.href = '/investments';
  }

  function handleCancel() {
    window.location.href = '/investments';
  }
</script>

<div class="space-y-6">
  <div>
    <h1 class="text-3xl font-bold text-dark-text-primary mb-2">Novo Investimento</h1>
    <p class="text-dark-text-secondary">Cadastre um novo investimento</p>
  </div>

  <InvestmentForm onSubmit={handleSubmit} onCancel={handleCancel} />
</div>

