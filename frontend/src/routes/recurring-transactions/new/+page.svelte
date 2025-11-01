<!-- New Recurring Transaction Page -->
<script lang="ts">
  import { goto } from '$app/navigation';
  import RecurringTransactionForm from '$lib/components/forms/RecurringTransactionForm.svelte';
  import { createRecurringTransaction } from '$lib/api/recurring_transactions';
  import { recurringTransactionStore } from '$lib/stores';
  import type { RecurringTransactionCreate } from '$lib/api/recurring_transactions';

  async function handleSubmit(data: RecurringTransactionCreate) {
    try {
      const recurringTransaction = await createRecurringTransaction(data);
      recurringTransactionStore.add(recurringTransaction);
      goto(`/recurring-transactions/${recurringTransaction.id}`);
    } catch (error) {
      throw error;
    }
  }

  function handleCancel() {
    goto('/recurring-transactions');
  }
</script>

<RecurringTransactionForm {onSubmit}={handleSubmit} {onCancel}={handleCancel} />

