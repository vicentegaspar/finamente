<!-- Calendar Event Form Component -->
<script lang="ts">
  import { Button, Input, Select, Card } from '$lib/components/ui';
  import type { CalendarEvent } from '../../../../types';
  import type { CalendarEventCreate, CalendarEventUpdate } from '../../../../api/calendar';

  interface Props {
    event?: CalendarEvent;
    onSubmit: (data: CalendarEventCreate | CalendarEventUpdate) => Promise<void>;
    onCancel?: () => void;
  }

  let {
    event,
    onSubmit,
    onCancel,
  }: Props = $props();

  const isEditing = !!event;

  // Form state
  let title = $state(event?.title || '');
  let description = $state(event?.description || '');
  let eventDate = $state(
    event?.event_date
      ? new Date(event.event_date).toISOString().split('T')[0]
      : new Date().toISOString().split('T')[0]
  );
  let eventType = $state<'transaction' | 'debt' | 'credit_card' | 'wishlist' | 'custom'>(
    event?.event_type || 'custom'
  );
  let isReminder = $state(event?.is_reminder || false);
  let reminderDaysBefore = $state(event?.reminder_days_before?.toString() || '');
  let status = $state<'upcoming' | 'completed' | 'cancelled'>(
    event?.status || 'upcoming'
  );
  let color = $state(event?.color || '#3B82F6');

  let loading = $state(false);
  let error = $state('');

  const eventTypeOptions = [
    { value: 'transaction', label: 'Transação' },
    { value: 'debt', label: 'Dívida' },
    { value: 'credit_card', label: 'Cartão de Crédito' },
    { value: 'wishlist', label: 'Wishlist' },
    { value: 'custom', label: 'Customizado' },
  ];

  const statusOptions = [
    { value: 'upcoming', label: 'Próximo' },
    { value: 'completed', label: 'Concluído' },
    { value: 'cancelled', label: 'Cancelado' },
  ];

  async function handleSubmit() {
    if (!title.trim()) {
      error = 'Título é obrigatório';
      return;
    }

    try {
      loading = true;
      error = '';

      const data: CalendarEventCreate | CalendarEventUpdate = {
        title,
        description: description || undefined,
        event_date: eventDate,
        event_type: eventType,
        is_reminder: isReminder,
        reminder_days_before: reminderDaysBefore ? parseInt(reminderDaysBefore) : undefined,
        status,
        color,
      };

      await onSubmit(data);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao salvar evento';
    } finally {
      loading = false;
    }
  }
</script>

<Card>
  <div class="p-6">
    <h2 class="text-2xl font-bold text-dark-text-primary mb-6">
      {isEditing ? 'Editar Evento' : 'Novo Evento'}
    </h2>

    {#if error}
      <div class="mb-4 p-3 bg-red-100 text-red-700 rounded-lg">
        {error}
      </div>
    {/if}

    <form onsubmit={handleSubmit} class="space-y-4">
      <div>
        <label for="title" class="block text-sm font-medium text-dark-text-primary mb-1">
          Título *
        </label>
        <Input id="title" bind:value={title} required placeholder="Ex: Pagamento de conta" />
      </div>

      <div>
        <label for="description" class="block text-sm font-medium text-dark-text-primary mb-1">
          Descrição
        </label>
        <textarea
          id="description"
          bind:value={description}
          rows="3"
          class="w-full px-3 py-2 border border-dark-border rounded-lg bg-dark-bg-secondary text-dark-text-primary focus:outline-none focus:ring-2 focus:ring-dark-accent-blue"
          placeholder="Descrição do evento"
        ></textarea>
      </div>

      <div>
        <label for="event_date" class="block text-sm font-medium text-dark-text-primary mb-1">
          Data do Evento *
        </label>
        <Input id="event_date" type="date" bind:value={eventDate} required />
      </div>

      <div>
        <label for="event_type" class="block text-sm font-medium text-dark-text-primary mb-1">
          Tipo de Evento
        </label>
        <Select id="event_type" bind:value={eventType} options={eventTypeOptions} />
      </div>

      <div>
        <label for="status" class="block text-sm font-medium text-dark-text-primary mb-1">
          Status
        </label>
        <Select id="status" bind:value={status} options={statusOptions} />
      </div>

      <div>
        <label for="color" class="block text-sm font-medium text-dark-text-primary mb-1">
          Cor
        </label>
        <div class="flex items-center gap-2">
          <Input id="color" type="color" bind:value={color} />
          <Input type="text" bind:value={color} placeholder="#3B82F6" />
        </div>
      </div>

      <div>
        <label class="flex items-center gap-2">
          <input type="checkbox" bind:checked={isReminder} class="rounded" />
          <span class="text-sm font-medium text-dark-text-primary">É um lembrete?</span>
        </label>
      </div>

      {#if isReminder}
        <div>
          <label for="reminder_days_before" class="block text-sm font-medium text-dark-text-primary mb-1">
            Dias antes do evento
          </label>
          <Input
            id="reminder_days_before"
            type="number"
            bind:value={reminderDaysBefore}
            min="0"
            max="365"
            placeholder="Ex: 3"
          />
        </div>
      {/if}

      <div class="flex gap-4 pt-4">
        <Button type="submit" disabled={loading}>
          {loading ? 'Salvando...' : isEditing ? 'Salvar Alterações' : 'Criar Evento'}
        </Button>
        {#if onCancel}
          <Button type="button" variant="secondary" onclick={onCancel} disabled={loading}>
            Cancelar
          </Button>
        {/if}
      </div>
    </form>
  </div>
</Card>

