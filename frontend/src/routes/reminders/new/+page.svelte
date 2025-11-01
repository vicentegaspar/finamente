<!-- New Reminder Page -->
<script lang="ts">
  import { Card, Button, Loading } from '$lib/components/ui';
  import { ReminderForm } from '$lib/components/forms/ReminderForm.svelte';
  import { createReminder } from '$lib/api/reminders';
  import { reminderStore } from '$lib/stores/reminders';
  import type { ReminderCreate } from '$lib/api/reminders';

  let loading = $state(false);
  let error = $state('');

  async function handleSubmit(data: ReminderCreate) {
    try {
      loading = true;
      error = '';
      const reminder = await createReminder(data);
      reminderStore.add(reminder);
      window.location.href = '/reminders';
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao criar lembrete';
      throw err;
    } finally {
      loading = false;
    }
  }

  function handleCancel() {
    window.location.href = '/reminders';
  }
</script>

<div class="space-y-6">
  <div>
    <h1 class="text-3xl font-bold text-dark-text-primary mb-2">Novo Lembrete</h1>
    <p class="text-dark-text-secondary">Crie um novo lembrete financeiro</p>
  </div>

  {#if error}
    <Card>
      <p class="text-dark-accent-red">{error}</p>
    </Card>
  {/if}

  <ReminderForm onSubmit={handleSubmit} onCancel={handleCancel} />
</div>

