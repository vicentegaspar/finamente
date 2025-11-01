<!-- New Credit Card Page -->
<script lang="ts">
  import CreditCardForm from '$lib/components/forms/CreditCardForm.svelte';
  import { createCreditCard } from '$lib/api/credit_cards';
  import { creditCardStore } from '$lib/stores';
  import type { CreditCardCreate } from '$lib/api/credit_cards';

  async function handleSubmit(data: CreditCardCreate) {
    const card = await createCreditCard(data);
    creditCardStore.add(card);
    window.location.href = '/credit-cards';
  }

  function handleCancel() {
    window.location.href = '/credit-cards';
  }
</script>

<div class="space-y-6">
  <div>
    <h1 class="text-3xl font-bold text-dark-text-primary mb-2">Novo Cartão de Crédito</h1>
    <p class="text-dark-text-secondary">Cadastre um novo cartão de crédito</p>
  </div>

  <CreditCardForm onSubmit={handleSubmit} onCancel={handleCancel} />
</div>

