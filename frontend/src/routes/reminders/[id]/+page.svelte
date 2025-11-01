<!-- Reminder Detail/Edit Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Card, Button, Loading, Badge } from '$lib/components/ui';
  import { ReminderForm } from '$lib/components/forms/ReminderForm.svelte';
  import { getReminder, updateReminder, deleteReminder, completeReminder, dismissReminder } from '$lib/api/reminders';
  import { reminderStore } from '$lib/stores/reminders';
  import type { Reminder, ReminderUpdate } from '$lib/api/reminders';

  let reminder = $state<Reminder | null>(null);
  let loading = $state(true);
  let editing = $state(false);
  let error = $state('');

  let { id } = $props<{ id: string }>();

  onMount(async () => {
    await loadReminder();
  });

  async function loadReminder() {
    try {
      loading = true;
      error = '';
      const data = await getReminder(id);
      reminder = data;
      reminderStore.update(data);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao carregar lembrete';
    } finally {
      loading = false;
    }
  }

  async function handleUpdate(data: ReminderUpdate) {
    try {
      loading = true;
      error = '';
      const updated = await updateReminder(id, data);
      reminder = updated;
      reminderStore.update(updated);
      editing = false;
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao atualizar lembrete';
      throw err;
    } finally {
      loading = false;
    }
  }

  async function handleDelete() {
    if (!confirm('Tem certeza que deseja excluir este lembrete?')) {
      return;
    }

    try {
      await deleteReminder(id);
      reminderStore.remove(id);
      window.location.href = '/reminders';
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao excluir lembrete';
    }
  }

  async function handleComplete() {
    try {
      const updated = await completeReminder(id);
      reminder = updated;
      reminderStore.update(updated);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao completar lembrete';
    }
  }

  async function handleDismiss() {
    try {
      const updated = await dismissReminder(id);
      reminder = updated;
      reminderStore.update(updated);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao dispensar lembrete';
    }
  }

  function getReminderTypeLabel(type: string) {
    const labels: Record<string, string> = {
      bill: 'Conta',
      payment: 'Pagamento',
      goal: 'Meta',
      subscription: 'Assinatura',
      debt: 'Dívida',
      custom: 'Personalizado',
    };
    return labels[type] || type;
  }

  function getStatusLabel(status: string) {
    const labels: Record<string, string> = {
      pending: 'Pendente',
      completed: 'Completo',
      dismissed: 'Dispensado',
      overdue: 'Vencido',
    };
    return labels[status] || status;
  }

  function getPriorityLabel(priority: string) {
    const labels: Record<string, string> = {
      high: 'Alta',
      medium: 'Média',
      low: 'Baixa',
    };
    return labels[priority] || priority;
  }

  function formatDate(dateString?: string) {
    if (!dateString) return '-';
    return new Date(dateString).toLocaleDateString('pt-BR');
  }
</script>

<div class="space-y-6">
  <div class="flex justify-between items-center">
    <div>
      <h1 class="text-3xl font-bold text-dark-text-primary mb-2">
        {editing ? 'Editar Lembrete' : 'Detalhes do Lembrete'}
      </h1>
      <p class="text-dark-text-secondary">Visualize e gerencie seu lembrete</p>
    </div>
    <div class="flex gap-2">
      <Button variant="ghost" onclick={() => window.location.href = '/reminders'}>
        Voltar
      </Button>
      {#if !editing}
        <Button variant="primary" onclick={() => editing = true}>
          Editar
        </Button>
      {/if}
    </div>
  </div>

  {#if loading}
    <div class="flex items-center justify-center py-12">
      <Loading size="lg" />
    </div>
  {:else if error}
    <Card>
      <p class="text-dark-accent-red">{error}</p>
    </Card>
  {:else if editing && reminder}
    <ReminderForm
      reminder={reminder}
      onSubmit={handleUpdate}
      onCancel={() => editing = false}
    />
  {:else if reminder}
    <Card>
      <div class="space-y-6">
        <div class="flex justify-between items-start">
          <div>
            <h2 class="text-2xl font-bold text-dark-text-primary">{reminder.title}</h2>
            {#if reminder.description}
              <p class="text-dark-text-secondary mt-2">{reminder.description}</p>
            {/if}
          </div>
          <Badge>{getStatusLabel(reminder.status)}</Badge>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <span class="text-sm text-dark-text-secondary">Tipo:</span>
            <p class="font-medium text-dark-text-primary">{getReminderTypeLabel(reminder.reminder_type)}</p>
          </div>
          <div>
            <span class="text-sm text-dark-text-secondary">Prioridade:</span>
            <p class="font-medium text-dark-text-primary">{getPriorityLabel(reminder.priority)}</p>
          </div>
          <div>
            <span class="text-sm text-dark-text-secondary">Data:</span>
            <p class="font-medium text-dark-text-primary">
              {formatDate(reminder.reminder_date)}
              {#if reminder.reminder_time}
                {reminder.reminder_time}
              {/if}
            </p>
          </div>
          <div>
            <span class="text-sm text-dark-text-secondary">Status:</span>
            <p class="font-medium text-dark-text-primary">{getStatusLabel(reminder.status)}</p>
          </div>
          {#if reminder.is_recurring}
            <div>
              <span class="text-sm text-dark-text-secondary">Recorrente:</span>
              <p class="font-medium text-dark-text-primary">
                {reminder.recurrence_frequency || 'N/A'} (intervalo: {reminder.recurrence_interval})
              </p>
            </div>
            {#if reminder.next_reminder_date}
              <div>
                <span class="text-sm text-dark-text-secondary">Próximo:</span>
                <p class="font-medium text-dark-text-primary">{formatDate(reminder.next_reminder_date)}</p>
              </div>
            {/if}
          {/if}
          <div>
            <span class="text-sm text-dark-text-secondary">Ativo:</span>
            <p class="font-medium text-dark-text-primary">{reminder.is_active ? 'Sim' : 'Não'}</p>
          </div>
          <div>
            <span class="text-sm text-dark-text-secondary">Criado em:</span>
            <p class="font-medium text-dark-text-primary">{formatDate(reminder.created_at)}</p>
          </div>
        </div>

        <div class="flex justify-end space-x-4 pt-4 border-t border-dark-bg-tertiary">
          {#if reminder.status === 'pending'}
            <Button variant="success" onclick={handleComplete}>
              Marcar como Completo
            </Button>
            <Button variant="ghost" onclick={handleDismiss}>
              Dispensar
            </Button>
          {/if}
          <Button variant="danger" onclick={handleDelete}>
            Excluir
          </Button>
        </div>
      </div>
    </Card>
  {/if}
</div>

