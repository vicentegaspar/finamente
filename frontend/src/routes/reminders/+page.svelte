<!-- Reminders List Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Card, Button, Loading, Badge } from '$lib/components/ui';
  import { getReminders, deleteReminder, completeReminder, dismissReminder } from '$lib/api/reminders';
  import { reminderStore } from '$lib/stores/reminders';
  import type { Reminder } from '$lib/api/reminders';

  let reminders = $state<Reminder[]>([]);
  let loading = $state(true);
  let error = $state('');
  let statusFilter = $state<string>('');
  let reminderTypeFilter = $state<string>('');
  let priorityFilter = $state<string>('');
  let activeFilter = $state<boolean | undefined>(undefined);
  let recurringFilter = $state<boolean | undefined>(undefined);

  $effect(() => {
    reminderStore.subscribe((remindersList) => {
      reminders = remindersList;
    });
  });

  onMount(async () => {
    await loadReminders();
  });

  async function loadReminders() {
    try {
      loading = true;
      const params: {
        status?: string;
        reminder_type?: string;
        priority?: string;
        is_active?: boolean;
        is_recurring?: boolean;
      } = {};
      if (statusFilter) {
        params.status = statusFilter;
      }
      if (reminderTypeFilter) {
        params.reminder_type = reminderTypeFilter;
      }
      if (priorityFilter) {
        params.priority = priorityFilter;
      }
      if (activeFilter !== undefined) {
        params.is_active = activeFilter;
      }
      if (recurringFilter !== undefined) {
        params.is_recurring = recurringFilter;
      }
      const remindersList = await getReminders(params);
      reminderStore.set(remindersList);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao carregar lembretes';
    } finally {
      loading = false;
    }
  }

  async function handleDelete(id: string) {
    if (!confirm('Tem certeza que deseja excluir este lembrete?')) {
      return;
    }

    try {
      await deleteReminder(id);
      reminderStore.remove(id);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao excluir lembrete';
    }
  }

  async function handleComplete(id: string) {
    try {
      const updated = await completeReminder(id);
      reminderStore.update(updated);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao completar lembrete';
    }
  }

  async function handleDismiss(id: string) {
    try {
      const updated = await dismissReminder(id);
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

  function getPriorityLabel(priority: string) {
    const labels: Record<string, string> = {
      high: 'Alta',
      medium: 'Média',
      low: 'Baixa',
    };
    return labels[priority] || priority;
  }

  function getStatusColor(status: string) {
    const colors: Record<string, string> = {
      pending: 'bg-yellow-500',
      completed: 'bg-green-500',
      dismissed: 'bg-gray-500',
      overdue: 'bg-red-500',
    };
    return colors[status] || 'bg-gray-500';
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

  function getPriorityColor(priority: string) {
    const colors: Record<string, string> = {
      high: 'bg-red-500',
      medium: 'bg-yellow-500',
      low: 'bg-blue-500',
    };
    return colors[priority] || 'bg-gray-500';
  }

  function formatDate(dateString?: string) {
    if (!dateString) return '-';
    return new Date(dateString).toLocaleDateString('pt-BR');
  }

  function formatTime(timeString?: string) {
    if (!timeString) return '';
    return timeString;
  }

  function isOverdue(reminder: Reminder) {
    if (reminder.status !== 'pending') return false;
    const reminderDate = new Date(reminder.reminder_date);
    const today = new Date();
    today.setHours(0, 0, 0, 0);
    return reminderDate < today;
  }
</script>

<div class="space-y-6">
  <div class="flex justify-between items-center">
    <div>
      <h1 class="text-3xl font-bold text-dark-text-primary mb-2">Lembretes</h1>
      <p class="text-dark-text-secondary">Gerencie seus lembretes financeiros</p>
    </div>
    <Button variant="primary" onclick={() => window.location.href = '/reminders/new'}>
      + Novo Lembrete
    </Button>
  </div>

  <!-- Filters -->
  <div class="flex flex-wrap gap-4 items-center">
    <div class="flex gap-2">
      <Button
        variant={statusFilter === '' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { statusFilter = ''; await loadReminders(); }}
      >
        Todos
      </Button>
      <Button
        variant={statusFilter === 'pending' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { statusFilter = 'pending'; await loadReminders(); }}
      >
        Pendentes
      </Button>
      <Button
        variant={statusFilter === 'completed' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { statusFilter = 'completed'; await loadReminders(); }}
      >
        Completos
      </Button>
      <Button
        variant={statusFilter === 'overdue' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { statusFilter = 'overdue'; await loadReminders(); }}
      >
        Vencidos
      </Button>
    </div>
    <div class="flex gap-2">
      <Button
        variant={activeFilter === undefined ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { activeFilter = undefined; await loadReminders(); }}
      >
        Todos
      </Button>
      <Button
        variant={activeFilter === true ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { activeFilter = true; await loadReminders(); }}
      >
        Ativos
      </Button>
      <Button
        variant={activeFilter === false ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { activeFilter = false; await loadReminders(); }}
      >
        Inativos
      </Button>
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
  {:else if reminders.length === 0}
    <Card>
      <div class="text-center py-12">
        <p class="text-dark-text-secondary mb-4">Nenhum lembrete cadastrado</p>
        <Button variant="primary" onclick={() => window.location.href = '/reminders/new'}>
          Criar Primeiro Lembrete
        </Button>
      </div>
    </Card>
  {:else}
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      {#each reminders as reminder}
        <Card hover>
          <div class="space-y-4">
            <div class="flex justify-between items-start">
              <div>
                <h3 class="text-xl font-bold text-dark-text-primary">{reminder.title}</h3>
                {#if reminder.description}
                  <p class="text-sm text-dark-text-secondary mt-1">
                    {reminder.description}
                  </p>
                {/if}
              </div>
              <Badge class={getStatusColor(reminder.status)}>
                {getStatusLabel(reminder.status)}
              </Badge>
            </div>

            <div class="space-y-2">
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Tipo:</span>
                <span class="font-medium text-dark-text-primary">
                  {getReminderTypeLabel(reminder.reminder_type)}
                </span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Prioridade:</span>
                <Badge class={getPriorityColor(reminder.priority)} size="sm">
                  {getPriorityLabel(reminder.priority)}
                </Badge>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Data:</span>
                <span class="font-medium {isOverdue(reminder) ? 'text-red-500' : 'text-dark-text-primary'}">
                  {formatDate(reminder.reminder_date)}
                  {#if reminder.reminder_time}
                    {formatTime(reminder.reminder_time)}
                  {/if}
                </span>
              </div>
              {#if reminder.is_recurring}
                <div class="flex justify-between text-sm">
                  <span class="text-dark-text-secondary">Recorrente:</span>
                  <span class="font-medium text-dark-text-primary">
                    {reminder.recurrence_frequency || 'N/A'}
                  </span>
                </div>
                {#if reminder.next_reminder_date}
                  <div class="flex justify-between text-sm">
                    <span class="text-dark-text-secondary">Próximo:</span>
                    <span class="font-medium text-dark-text-primary">
                      {formatDate(reminder.next_reminder_date)}
                    </span>
                  </div>
                {/if}
              {/if}
            </div>

            <div class="flex items-center justify-between pt-4 border-t border-dark-bg-tertiary">
              {#if reminder.is_active}
                <Badge variant="success">Ativo</Badge>
              {:else}
                <Badge variant="default">Inativo</Badge>
              {/if}

              <div class="flex space-x-2">
                {#if reminder.status === 'pending'}
                  <Button
                    variant="success"
                    size="sm"
                    onclick={() => handleComplete(reminder.id)}
                  >
                    Completar
                  </Button>
                  <Button
                    variant="ghost"
                    size="sm"
                    onclick={() => handleDismiss(reminder.id)}
                  >
                    Dispensar
                  </Button>
                {/if}
                <Button
                  variant="ghost"
                  size="sm"
                  onclick={() => window.location.href = `/reminders/${reminder.id}`}
                >
                  Ver
                </Button>
                <Button
                  variant="danger"
                  size="sm"
                  onclick={() => handleDelete(reminder.id)}
                >
                  Excluir
                </Button>
              </div>
            </div>
          </div>
        </Card>
      {/each}
    </div>
  {/if}
</div>

