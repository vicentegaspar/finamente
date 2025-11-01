<!-- Reminder Form Component -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Button, Input, Select, Card } from '$lib/components/ui';
  import { apiClient } from '$lib/api/client';
  import type { Reminder, ReminderCreate, ReminderUpdate } from '../../api/reminders';
  import type { Wallet } from '../../types';

  interface Props {
    reminder?: Reminder;
    onSubmit: (data: ReminderCreate | ReminderUpdate) => Promise<void>;
    onCancel?: () => void;
  }

  let {
    reminder,
    onSubmit,
    onCancel,
  }: Props = $props();

  const isEditing = !!reminder;

  // Form state
  let title = $state(reminder?.title || '');
  let description = $state(reminder?.description || '');
  let reminderType = $state<(ReminderCreate | ReminderUpdate)['reminder_type']>(reminder?.reminder_type || 'custom');
  let reminderDate = $state(reminder?.reminder_date ? reminder.reminder_date.split('T')[0] : new Date().toISOString().split('T')[0]);
  let reminderTime = $state(reminder?.reminder_time || '');
  let isRecurring = $state(reminder?.is_recurring || false);
  let recurrenceFrequency = $state<(ReminderCreate | ReminderUpdate)['recurrence_frequency']>(reminder?.recurrence_frequency || 'monthly');
  let recurrenceInterval = $state(reminder?.recurrence_interval?.toString() || '1');
  let priority = $state<(ReminderCreate | ReminderUpdate)['priority']>(reminder?.priority || 'medium');
  let isActive = $state(reminder?.is_active ?? true);

  let loading = $state(false);
  let error = $state('');

  const reminderTypeOptions = [
    { value: 'bill', label: 'Conta' },
    { value: 'payment', label: 'Pagamento' },
    { value: 'goal', label: 'Meta' },
    { value: 'subscription', label: 'Assinatura' },
    { value: 'debt', label: 'Dívida' },
    { value: 'custom', label: 'Personalizado' },
  ];

  const priorityOptions = [
    { value: 'high', label: 'Alta' },
    { value: 'medium', label: 'Média' },
    { value: 'low', label: 'Baixa' },
  ];

  const recurrenceFrequencyOptions = [
    { value: 'daily', label: 'Diária' },
    { value: 'weekly', label: 'Semanal' },
    { value: 'monthly', label: 'Mensal' },
    { value: 'yearly', label: 'Anual' },
  ];

  async function handleSubmit() {
    if (!title || !reminderDate) {
      error = 'Preencha todos os campos obrigatórios';
      return;
    }

    try {
      loading = true;
      error = '';

      const data: ReminderCreate | ReminderUpdate = {
        title,
        description: description || undefined,
        reminder_type: reminderType,
        reminder_date: reminderDate,
        reminder_time: reminderTime || undefined,
        is_recurring: isRecurring,
        recurrence_frequency: isRecurring ? recurrenceFrequency : undefined,
        recurrence_interval: isRecurring ? parseInt(recurrenceInterval) : undefined,
        priority,
        is_active: isActive,
      };

      await onSubmit(data);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao salvar lembrete';
    } finally {
      loading = false;
    }
  }
</script>

<Card>
  <div class="space-y-6">
    {#if error}
      <div class="p-4 bg-red-100 border border-red-400 text-red-700 rounded">
        {error}
      </div>
    {/if}

    <div class="space-y-4">
      <div>
        <label for="title" class="block text-sm font-medium text-dark-text-primary mb-1">
          Título *
        </label>
        <Input
          id="title"
          bind:value={title}
          placeholder="Ex: Pagar conta de luz"
          required
        />
      </div>

      <div>
        <label for="description" class="block text-sm font-medium text-dark-text-primary mb-1">
          Descrição
        </label>
        <Input
          id="description"
          bind:value={description}
          placeholder="Descrição opcional do lembrete"
        />
      </div>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div>
          <label for="reminder_type" class="block text-sm font-medium text-dark-text-primary mb-1">
            Tipo de Lembrete
          </label>
          <Select
            id="reminder_type"
            bind:value={reminderType}
            options={reminderTypeOptions}
          />
        </div>

        <div>
          <label for="priority" class="block text-sm font-medium text-dark-text-primary mb-1">
            Prioridade
          </label>
          <Select
            id="priority"
            bind:value={priority}
            options={priorityOptions}
          />
        </div>
      </div>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div>
          <label for="reminder_date" class="block text-sm font-medium text-dark-text-primary mb-1">
            Data *
          </label>
          <Input
            id="reminder_date"
            type="date"
            bind:value={reminderDate}
            required
          />
        </div>

        <div>
          <label for="reminder_time" class="block text-sm font-medium text-dark-text-primary mb-1">
            Hora (opcional)
          </label>
          <Input
            id="reminder_time"
            type="time"
            bind:value={reminderTime}
          />
        </div>
      </div>

      <div>
        <label class="flex items-center space-x-2">
          <input
            type="checkbox"
            bind:checked={isRecurring}
            class="rounded border-gray-300"
          />
          <span class="text-sm font-medium text-dark-text-primary">Lembrete recorrente</span>
        </label>
      </div>

      {#if isRecurring}
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label for="recurrence_frequency" class="block text-sm font-medium text-dark-text-primary mb-1">
              Frequência
            </label>
            <Select
              id="recurrence_frequency"
              bind:value={recurrenceFrequency}
              options={recurrenceFrequencyOptions}
            />
          </div>

          <div>
            <label for="recurrence_interval" class="block text-sm font-medium text-dark-text-primary mb-1">
              Intervalo
            </label>
            <Input
              id="recurrence_interval"
              type="number"
              bind:value={recurrenceInterval}
              min="1"
              placeholder="1"
            />
          </div>
        </div>
      {/if}

      <div>
        <label class="flex items-center space-x-2">
          <input
            type="checkbox"
            bind:checked={isActive}
            class="rounded border-gray-300"
          />
          <span class="text-sm font-medium text-dark-text-primary">Ativo</span>
        </label>
      </div>
    </div>

    <div class="flex justify-end space-x-4 pt-4 border-t border-dark-bg-tertiary">
      {#if onCancel}
        <Button variant="ghost" onclick={onCancel} disabled={loading}>
          Cancelar
        </Button>
      {/if}
      <Button variant="primary" onclick={handleSubmit} disabled={loading}>
        {loading ? 'Salvando...' : isEditing ? 'Atualizar' : 'Criar'}
      </Button>
    </div>
  </div>
</Card>

