<!-- Calendar Event Detail Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { page } from '$app/stores';
  import { Card, Button, Loading, Badge } from '$lib/components/ui';
  import { getCalendarEvent, updateCalendarEvent, deleteCalendarEvent } from '$lib/api/calendar';
  import type { CalendarEvent } from '../../../types';

  let event = $state<CalendarEvent | null>(null);
  let loading = $state(true);
  let error = $state('');
  let editing = $state(false);

  $effect(() => {
    loadEvent();
  });

  async function loadEvent() {
    const eventId = $page.params.id;
    try {
      loading = true;
      event = await getCalendarEvent(eventId);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao carregar evento';
    } finally {
      loading = false;
    }
  }

  async function handleDelete() {
    if (!event || !confirm('Tem certeza que deseja excluir este evento?')) {
      return;
    }

    try {
      await deleteCalendarEvent(event.id);
      window.location.href = '/calendar';
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao excluir evento';
    }
  }

  function getEventTypeLabel(type: string) {
    const labels: Record<string, string> = {
      transaction: 'Transação',
      debt: 'Dívida',
      credit_card: 'Cartão de Crédito',
      wishlist: 'Wishlist',
      custom: 'Customizado',
    };
    return labels[type] || type;
  }

  function getStatusLabel(status: string) {
    const labels: Record<string, string> = {
      upcoming: 'Próximo',
      completed: 'Concluído',
      cancelled: 'Cancelado',
    };
    return labels[status] || status;
  }

  function getStatusColor(status: string) {
    const colors: Record<string, string> = {
      upcoming: 'bg-blue-500',
      completed: 'bg-green-500',
      cancelled: 'bg-gray-500',
    };
    return colors[status] || 'bg-gray-500';
  }

  function formatDate(dateString: string) {
    return new Date(dateString).toLocaleDateString('pt-BR', {
      weekday: 'long',
      year: 'numeric',
      month: 'long',
      day: 'numeric',
    });
  }
</script>

<div class="space-y-6">
  <div class="flex justify-between items-center">
    <Button variant="secondary" onclick={() => (window.location.href = '/calendar')}>
      ← Voltar
    </Button>
    <div class="flex gap-2">
      <Button variant="secondary" onclick={() => (editing = !editing)}>
        {editing ? 'Cancelar' : 'Editar'}
      </Button>
      <Button variant="danger" onclick={handleDelete}>Excluir</Button>
    </div>
  </div>

  {#if error}
    <div class="p-4 bg-red-100 text-red-700 rounded-lg">{error}</div>
  {/if}

  {#if loading}
    <Loading />
  {:else if event}
    <Card>
      <div class="p-6">
        <div
          class="w-full h-2 rounded-t-lg mb-4"
          style="background-color: {event.color || '#3B82F6'};"
        ></div>
        
        <div class="space-y-4">
          <div>
            <h1 class="text-3xl font-bold text-dark-text-primary mb-2">{event.title}</h1>
            <div class="flex items-center gap-2 flex-wrap">
              <Badge>{getEventTypeLabel(event.event_type)}</Badge>
              <Badge class={getStatusColor(event.status)}>
                {getStatusLabel(event.status)}
              </Badge>
              {#if event.is_reminder}
                <Badge class="bg-yellow-500">Lembrete</Badge>
              {/if}
            </div>
          </div>

          <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <h3 class="text-sm font-medium text-dark-text-secondary mb-1">Data do Evento</h3>
              <p class="text-lg text-dark-text-primary">{formatDate(event.event_date)}</p>
            </div>

            {#if event.description}
              <div class="md:col-span-2">
                <h3 class="text-sm font-medium text-dark-text-secondary mb-1">Descrição</h3>
                <p class="text-dark-text-primary whitespace-pre-wrap">{event.description}</p>
              </div>
            {/if}

            {#if event.is_reminder && event.reminder_days_before}
              <div>
                <h3 class="text-sm font-medium text-dark-text-secondary mb-1">
                  Lembrete Configurado
                </h3>
                <p class="text-dark-text-primary">
                  {event.reminder_days_before} dias antes do evento
                </p>
                {#if event.reminder_sent}
                  <p class="text-sm text-green-600 mt-1">Lembrete já enviado</p>
                {/if}
              </div>
            {/if}

            {#if event.related_entity_type && event.related_entity_id}
              <div>
                <h3 class="text-sm font-medium text-dark-text-secondary mb-1">Entidade Relacionada</h3>
                <p class="text-dark-text-primary">
                  {event.related_entity_type}: {event.related_entity_id}
                </p>
              </div>
            {/if}

            <div>
              <h3 class="text-sm font-medium text-dark-text-secondary mb-1">Criado em</h3>
              <p class="text-dark-text-primary">
                {new Date(event.created_at).toLocaleDateString('pt-BR')}
              </p>
            </div>

            <div>
              <h3 class="text-sm font-medium text-dark-text-secondary mb-1">Atualizado em</h3>
              <p class="text-dark-text-primary">
                {new Date(event.updated_at).toLocaleDateString('pt-BR')}
              </p>
            </div>
          </div>
        </div>
      </div>
    </Card>
  {/if}
</div>

