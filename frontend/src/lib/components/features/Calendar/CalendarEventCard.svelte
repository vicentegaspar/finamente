<!-- Calendar Event Card Component -->
<script lang="ts">
  import { Badge, Button } from '$lib/components/ui';
  import type { CalendarEvent } from '../../../../types';

  interface Props {
    event: CalendarEvent;
    onSelect?: (event: CalendarEvent) => void;
    onDelete?: (eventId: string) => void;
  }

  let {
    event,
    onSelect,
    onDelete,
  }: Props = $props();

  function getEventTypeLabel(type: string) {
    const labels: Record<string, string> = {
      transaction: 'Transação',
      debt: 'Dívida',
      credit_card: 'Cartão',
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
    return new Date(dateString).toLocaleDateString('pt-BR');
  }

  function handleClick() {
    if (onSelect) {
      onSelect(event);
    }
  }

  function handleDelete(e: MouseEvent) {
    e.stopPropagation();
    if (onDelete && confirm('Tem certeza que deseja excluir este evento?')) {
      onDelete(event.id);
    }
  }
</script>

<div
  class="p-4 bg-dark-bg-secondary rounded-lg border border-dark-border hover:border-dark-accent-blue transition-colors cursor-pointer"
  style="border-left: 4px solid {event.color || '#3B82F6'};"
  onclick={handleClick}
  role="button"
  tabindex="0"
  onkeypress={(e) => e.key === 'Enter' && handleClick()}
>
  <div class="flex items-start justify-between gap-2">
    <div class="flex-1">
      <h3 class="text-lg font-semibold text-dark-text-primary mb-1">
        {event.title}
      </h3>
      {#if event.description}
        <p class="text-sm text-dark-text-secondary mb-2 line-clamp-2">
          {event.description}
        </p>
      {/if}
      <div class="flex items-center gap-2 flex-wrap">
        <Badge class="text-xs">{getEventTypeLabel(event.event_type)}</Badge>
        <Badge class={`text-xs ${getStatusColor(event.status)}`}>
          {getStatusLabel(event.status)}
        </Badge>
        <span class="text-xs text-dark-text-secondary">
          {formatDate(event.event_date)}
        </span>
        {#if event.is_reminder && event.reminder_days_before}
          <span class="text-xs text-dark-text-secondary">
            Lembrete: {event.reminder_days_before} dias antes
          </span>
        {/if}
      </div>
    </div>
    {#if onDelete}
      <Button
        variant="danger"
        size="sm"
        onclick={handleDelete}
        aria-label="Excluir evento"
      >
        Excluir
      </Button>
    {/if}
  </div>
</div>

