<!-- New Bill Page -->
<script lang="ts">
  import BillForm from '$lib/components/forms/BillForm.svelte';
  import { createBill } from '$lib/api/bills';
  import { billStore } from '$lib/stores';
  import type { BillCreate } from '$lib/api/bills';

  async function handleSubmit(data: BillCreate) {
    const bill = await createBill(data);
    billStore.add(bill);
    window.location.href = '/bills';
  }

  function handleCancel() {
    window.location.href = '/bills';
  }
</script>

<div class="space-y-6">
  <div>
    <h1 class="text-3xl font-bold text-dark-text-primary mb-2">Nova Conta</h1>
    <p class="text-dark-text-secondary">Cadastre uma nova conta a pagar</p>
  </div>

  <BillForm onSubmit={handleSubmit} onCancel={handleCancel} />
</div>

