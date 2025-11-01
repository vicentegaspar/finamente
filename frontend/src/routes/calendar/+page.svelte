<!-- Calendar Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Card, Button, Loading, Badge, Select, Input } from '$lib/components/ui';
  import {
    getCalendarEvents,
    getAggregatedEvents,
    getUpcomingEvents,
    deleteCalendarEvent,
    syncCalendarEvents,
  } from '$lib/api/calendar';
  import { calendarStore } from '$lib/stores';
  import CalendarEventCard from '$lib/components/features/Calendar/CalendarEventCard.svelte';
  import type { CalendarEvent } from '../../types';

  let events = $state<CalendarEvent[]>([]);
  let aggregatedEvents = $state<Record<string, CalendarEvent[]>>({});
  let loading = $state(true);
  let error = $state('');
  let view = $state<'month' | 'list'>('month');
  let currentMonth = $state(new Date());
  let syncLoading = $state(false);

  // Filters
  let startDate = $state<string>('');
  let endDate = $state<string>('');
  let eventTypeFilter = $state<string>('');
  let statusFilter = $state<string>('');

  $effect(() => {
    calendarStore.subscribe((evts) => {
      events = evts;
    });
  });

  onMount(async () => {
    await loadEvents();
    await loadAggregatedEvents();
  });

  async function loadEvents() {
    try {
      loading = true;
      const filters: any = {};
      if (startDate) filters.start_date = startDate;
      if (endDate) filters.end_date = endDate;
      if (eventTypeFilter) filters.event_type = eventTypeFilter;
      if (statusFilter) filters.status = statusFilter;

      const evts = await getCalendarEvents(filters);
      calendarStore.set(evts);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao carregar eventos';
    } finally {
      loading = false;
    }
  }

  async function loadAggregatedEvents() {
    try {
      const filters: any = {};
      if (startDate) filters.start_date = startDate;
      if (endDate) filters.end_date = endDate;
      if (eventTypeFilter) filters.event_type = eventTypeFilter;
      if (statusFilter) filters.status = statusFilter;

      const aggregated = await getAggregatedEvents(filters);
      aggregatedEvents = aggregated;
    } catch (err: any) {
      console.error('Erro ao carregar eventos agregados:', err);
    }
  }

  async function handleSync() {
    try {
      syncLoading = true;
      await syncCalendarEvents(startDate || undefined, endDate || undefined);
      await Promise.all([loadEvents(), loadAggregatedEvents()]);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao sincronizar eventos';
    } finally {
      syncLoading = false;
    }
  }

  async function handleDelete(id: string) {
    try {
      await deleteCalendarEvent(id);
      calendarStore.remove(id);
      await loadAggregatedEvents();
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao excluir evento';
    }
  }

  function applyFilters() {
    Promise.all([loadEvents(), loadAggregatedEvents()]);
  }

  function getMonthYearString(date: Date) {
    return date.toLocaleDateString('pt-BR', { month: 'long', year: 'numeric' });
  }

  function formatDate(dateString: string) {
    return new Date(dateString).toLocaleDateString('pt-BR');
  }

  function getDaysInMonth(date: Date) {
    return new Date(date.getFullYear(), date.getMonth() + 1, 0).getDate();
  }

  function getFirstDayOfMonth(date: Date) {
    return new Date(date.getFullYear(), date.getMonth(), 1).getDay();
  }

  function navigateMonth(direction: number) {
    currentMonth = new Date(
      currentMonth.getFullYear(),
      currentMonth.getMonth() + direction,
      1
    );
    const firstDay = new Date(currentMonth.getFullYear(), currentMonth.getMonth(), 1);
    const lastDay = new Date(currentMonth.getFullYear(), currentMonth.getMonth() + 1, 0);
    startDate = firstDay.toISOString().split('T')[0];
    endDate = lastDay.toISOString().split('T')[0];
    Promise.all([loadEvents(), loadAggregatedEvents()]);
  }

  function getEventsForDate(date: Date): CalendarEvent[] {
    const dateStr = date.toISOString().split('T')[0];
    return aggregatedEvents[dateStr] || [];
  }

  const eventTypeOptions = [
    { value: '', label: 'Todos' },
    { value: 'transaction', label: 'Transação' },
    { value: 'debt', label: 'Dívida' },
    { value: 'credit_card', label: 'Cartão de Crédito' },
    { value: 'wishlist', label: 'Wishlist' },
    { value: 'custom', label: 'Customizado' },
  ];

  const statusOptions = [
    { value: '', label: 'Todos' },
    { value: 'upcoming', label: 'Próximo' },
    { value: 'completed', label: 'Concluído' },
    { value: 'cancelled', label: 'Cancelado' },
  ];
</script>

<div class="space-y-6">
  <div class="flex justify-between items-center">
    <div>
      <h1 class="text-3xl font-bold text-dark-text-primary mb-2">Calendário Financeiro</h1>
      <p class="text-dark-text-secondary">Visualize e gerencie seus eventos financeiros</p>
    </div>
    <div class="flex gap-2">
      <Button
        variant="secondary"
        onclick={handleSync}
        disabled={syncLoading}
      >
        {syncLoading ? 'Sincronizando...' : 'Sincronizar Eventos'}
      </Button>
      <Button variant="primary" onclick={() => (window.location.href = '/calendar/new')}>
        + Novo Evento
      </Button>
    </div>
  </div>

  <!-- Filters -->
  <Card>
    <div class="p-4">
      <div class="flex gap-4 items-center flex-wrap">
        <div class="flex-1 min-w-[200px]">
          <label class="block text-sm font-medium text-dark-text-primary mb-1">
            Data Inicial
          </label>
          <Input type="date" bind:value={startDate} />
        </div>
        <div class="flex-1 min-w-[200px]">
          <label class="block text-sm font-medium text-dark-text-primary mb-1">
            Data Final
          </label>
          <Input type="date" bind:value={endDate} />
        </div>
        <div class="flex-1 min-w-[150px]">
          <label class="block text-sm font-medium text-dark-text-primary mb-1">
            Tipo
          </label>
          <Select bind:value={eventTypeFilter} options={eventTypeOptions} />
        </div>
        <div class="flex-1 min-w-[150px]">
          <label class="block text-sm font-medium text-dark-text-primary mb-1">
            Status
          </label>
          <Select bind:value={statusFilter} options={statusOptions} />
        </div>
        <div class="flex items-end">
          <Button variant="secondary" onclick={applyFilters}>Filtrar</Button>
        </div>
      </div>
    </div>
  </Card>

  {#if error}
    <div class="p-4 bg-red-100 text-red-700 rounded-lg">{error}</div>
  {/if}

  {#if loading}
    <Loading />
  {:else if view === 'month'}
    <!-- Month View -->
    <Card>
      <div class="p-6">
        <div class="flex justify-between items-center mb-6">
          <h2 class="text-2xl font-bold text-dark-text-primary capitalize">
            {getMonthYearString(currentMonth)}
          </h2>
          <div class="flex gap-2">
            <Button variant="secondary" size="sm" onclick={() => navigateMonth(-1)}>
              ← Anterior
            </Button>
            <Button variant="secondary" size="sm" onclick={() => navigateMonth(1)}>
              Próximo →
            </Button>
          </div>
        </div>

        <div class="grid grid-cols-7 gap-2">
          <!-- Days of week -->
          {#each ['Dom', 'Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sáb'] as day}
            <div class="text-center font-semibold text-dark-text-secondary py-2">{day}</div>
          {/each}

          <!-- Empty cells for days before month starts -->
          {#each Array(getFirstDayOfMonth(currentMonth)) as _}
            <div></div>
          {/each}

          <!-- Days of month -->
          {#each Array(getDaysInMonth(currentMonth)) as _, i}
            {@const day = i + 1}
            {@const date = new Date(currentMonth.getFullYear(), currentMonth.getMonth(), day)}
            {@const dateStr = date.toISOString().split('T')[0]}
            {@const dayEvents = aggregatedEvents[dateStr] || []}
            <div
              class="min-h-[100px] p-2 border border-dark-border rounded-lg hover:border-dark-accent-blue transition-colors
                {date.toDateString() === new Date().toDateString() ? 'bg-blue-50 border-blue-300' : ''}"
            >
              <div class="text-sm font-semibold text-dark-text-primary mb-1">{day}</div>
              <div class="space-y-1">
                {#each dayEvents.slice(0, 2) as event}
                  <div
                    class="text-xs p-1 rounded truncate cursor-pointer hover:opacity-80"
                    style="background-color: {event.color || '#3B82F6'}; color: white;"
                    onclick={() => (window.location.href = `/calendar/${event.id}`)}
                  >
                    {event.title}
                  </div>
                {/each}
                {#if dayEvents.length > 2}
                  <div class="text-xs text-dark-text-secondary">
                    +{dayEvents.length - 2} mais
                  </div>
                {/if}
              </div>
            </div>
          {/each}
        </div>
      </div>
    </Card>
  {:else}
    <!-- List View -->
    <div class="space-y-4">
      {#if events.length === 0}
        <Card>
          <div class="p-8 text-center text-dark-text-secondary">
            <p>Nenhum evento encontrado.</p>
          </div>
        </Card>
      {:else}
        {#each events as event}
          <CalendarEventCard
            event={event}
            onSelect={(e) => (window.location.href = `/calendar/${e.id}`)}
            onDelete={handleDelete}
          />
        {/each}
      {/if}
    </div>
  {/if}
</div>

