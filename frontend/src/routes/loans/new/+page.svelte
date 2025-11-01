<!-- New Loan Page -->
<script lang="ts">
  import LoanForm from '$lib/components/forms/LoanForm.svelte';
  import { createLoan } from '$lib/api/loans';
  import { loanStore } from '$lib/stores';
  import type { LoanCreate } from '$lib/api/loans';

  async function handleSubmit(data: LoanCreate) {
    const loan = await createLoan(data);
    loanStore.add(loan);
    window.location.href = '/loans';
  }

  function handleCancel() {
    window.location.href = '/loans';
  }
</script>

<div class="space-y-6">
  <div>
    <h1 class="text-3xl font-bold text-dark-text-primary mb-2">Novo Empréstimo</h1>
    <p class="text-dark-text-secondary">Cadastre um novo empréstimo</p>
  </div>

  <LoanForm onSubmit={handleSubmit} onCancel={handleCancel} />
</div>

