<!-- New Calendar Event Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { createCalendarEvent } from '$lib/api/calendar';
  import { calendarStore } from '$lib/stores';
  import CalendarEventForm from '$lib/components/features/Calendar/CalendarEventForm.svelte';
  import type { CalendarEventCreate } from '../../../lib/api/calendar';

  let error = $state('');

  async function handleSubmit(data: CalendarEventCreate) {
    try {
      const event = await createCalendarEvent(data);
      calendarStore.add(event);
      window.location.href = '/calendar';
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao criar evento';
      throw err;
    }
  }

  function handleCancel() {
    window.location.href = '/calendar';
  }
</script>

<div class="space-y-6">
  <div class="flex justify-between items-center">
    <div>
      <h1 class="text-3xl font-bold text-dark-text-primary mb-2">Novo Evento</h1>
      <p class="text-dark-text-secondary">Crie um novo evento no calendário financeiro</p>
    </div>
    <button
      class="text-dark-text-secondary hover:text-dark-text-primary"
      onclick={() => (window.location.href = '/calendar')}
    >
      ← Voltar
    </button>
  </div>

  {#if error}
    <div class="p-4 bg-red-100 text-red-700 rounded-lg">{error}</div>
  {/if}

  <CalendarEventForm onSubmit={handleSubmit} onCancel={handleCancel} />
</div>

