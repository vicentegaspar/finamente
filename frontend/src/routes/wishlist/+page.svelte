<!-- Wishlist List Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Card, Button, Loading, Badge } from '$lib/components/ui';
  import { getWishlistItems, deleteWishlistItem } from '$lib/api/wishlist';
  import { wishlistStore } from '$lib/stores';
  import type { WishlistItem } from '../../types';

  let items = $state<WishlistItem[]>([]);
  let loading = $state(true);
  let error = $state('');
  let statusFilter = $state<string>('');
  let priorityFilter = $state<string>('');
  let categoryFilter = $state<string>('');

  $effect(() => {
    wishlistStore.subscribe((itemsList) => {
      items = itemsList;
    });
  });

  onMount(async () => {
    await loadItems();
  });

  async function loadItems() {
    try {
      loading = true;
      const params: { status?: string; priority?: string; category?: string } = {};
      if (statusFilter) {
        params.status = statusFilter;
      }
      if (priorityFilter) {
        params.priority = priorityFilter;
      }
      if (categoryFilter) {
        params.category = categoryFilter;
      }
      const itemsList = await getWishlistItems(params);
      wishlistStore.set(itemsList);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao carregar itens da wishlist';
    } finally {
      loading = false;
    }
  }

  async function handleDelete(id: string) {
    if (!confirm('Tem certeza que deseja excluir este item?')) {
      return;
    }

    try {
      await deleteWishlistItem(id);
      wishlistStore.remove(id);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao excluir item';
    }
  }

  function getPriorityLabel(priority: string) {
    const labels: Record<string, string> = {
      high: 'Alta',
      medium: 'Média',
      low: 'Baixa',
    };
    return labels[priority] || priority;
  }

  function getPriorityColor(priority: string) {
    const colors: Record<string, string> = {
      high: 'bg-red-500',
      medium: 'bg-yellow-500',
      low: 'bg-green-500',
    };
    return colors[priority] || 'bg-gray-500';
  }

  function getStatusLabel(status: string) {
    const labels: Record<string, string> = {
      wishlist: 'Lista de Desejos',
      saved: 'Economizando',
      purchased: 'Comprado',
      cancelled: 'Cancelado',
    };
    return labels[status] || status;
  }

  function getStatusColor(status: string) {
    const colors: Record<string, string> = {
      wishlist: 'bg-blue-500',
      saved: 'bg-yellow-500',
      purchased: 'bg-green-500',
      cancelled: 'bg-gray-500',
    };
    return colors[status] || 'bg-gray-500';
  }

  function getCategoryLabel(category: string) {
    const labels: Record<string, string> = {
      electronics: 'Eletrônicos',
      clothing: 'Roupas',
      travel: 'Viagem',
      food: 'Comida',
      entertainment: 'Entretenimento',
      home: 'Casa',
      health: 'Saúde',
      education: 'Educação',
      sports: 'Esportes',
      other: 'Outro',
    };
    return labels[category] || category;
  }

  function calculateRemainingAmount(item: WishlistItem) {
    return Math.max(0, item.target_price - item.current_saved_amount);
  }

  function calculateProgress(item: WishlistItem) {
    if (item.target_price === 0) return 0;
    return Math.round((item.current_saved_amount / item.target_price) * 100);
  }

  function formatCurrency(value: number) {
    return new Intl.NumberFormat('pt-BR', {
      style: 'currency',
      currency: 'BRL',
    }).format(value);
  }

  function formatDate(dateString?: string) {
    if (!dateString) return '-';
    return new Date(dateString).toLocaleDateString('pt-BR');
  }
</script>

<div class="space-y-6">
  <div class="flex justify-between items-center">
    <div>
      <h1 class="text-3xl font-bold text-dark-text-primary mb-2">Wishlist</h1>
      <p class="text-dark-text-secondary">Gerencie seus desejos e metas de economia</p>
    </div>
    <Button variant="primary" onclick={() => window.location.href = '/wishlist/new'}>
      + Novo Item
    </Button>
  </div>

  <!-- Filters -->
  <div class="flex gap-4 items-center flex-wrap">
    <div class="flex gap-2">
      <Button
        variant={statusFilter === '' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { statusFilter = ''; await loadItems(); }}
      >
        Todos
      </Button>
      <Button
        variant={statusFilter === 'wishlist' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { statusFilter = 'wishlist'; await loadItems(); }}
      >
        Lista de Desejos
      </Button>
      <Button
        variant={statusFilter === 'saved' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { statusFilter = 'saved'; await loadItems(); }}
      >
        Economizando
      </Button>
      <Button
        variant={statusFilter === 'purchased' ? 'primary' : 'ghost'}
        size="sm"
        onclick={async () => { statusFilter = 'purchased'; await loadItems(); }}
      >
        Comprados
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
  {:else if items.length === 0}
    <Card>
      <div class="text-center py-12">
        <p class="text-dark-text-secondary mb-4">Nenhum item na wishlist</p>
        <Button variant="primary" onclick={() => window.location.href = '/wishlist/new'}>
          Criar Primeiro Item
        </Button>
      </div>
    </Card>
  {:else}
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      {#each items as item}
        <Card hover>
          <div class="space-y-4">
            <div class="flex justify-between items-start">
              <div>
                <h3 class="text-xl font-bold text-dark-text-primary">{item.name}</h3>
                <p class="text-sm text-dark-text-secondary">
                  {getCategoryLabel(item.category)}
                </p>
              </div>
              <div class="flex flex-col gap-2">
                <Badge class={getStatusColor(item.status)}>
                  {getStatusLabel(item.status)}
                </Badge>
                <Badge class={getPriorityColor(item.priority)}>
                  {getPriorityLabel(item.priority)}
                </Badge>
              </div>
            </div>

            {#if item.image_url}
              <img
                src={item.image_url}
                alt={item.name}
                class="w-full h-48 object-cover rounded-lg"
              />
            {/if}

            <div class="space-y-2">
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Preço Alvo:</span>
                <span class="font-medium text-dark-text-primary">
                  {formatCurrency(item.target_price)}
                </span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Valor Salvo:</span>
                <span class="font-medium text-dark-accent-green">
                  {formatCurrency(item.current_saved_amount)}
                </span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Restante:</span>
                <span class="font-medium text-dark-text-primary">
                  {formatCurrency(calculateRemainingAmount(item))}
                </span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Progresso:</span>
                <span class="font-medium text-dark-text-primary">
                  {calculateProgress(item)}%
                </span>
              </div>
              <div class="w-full bg-dark-bg-tertiary rounded-full h-2">
                <div
                  class="bg-dark-accent-green h-2 rounded-full transition-all duration-300"
                  style="width: {calculateProgress(item)}%"
                ></div>
              </div>
              {#if item.target_date}
                <div class="flex justify-between text-sm">
                  <span class="text-dark-text-secondary">Data Alvo:</span>
                  <span class="font-medium text-dark-text-primary">
                    {formatDate(item.target_date)}
                  </span>
                </div>
              {/if}
            </div>

            <div class="flex items-center justify-between pt-4 border-t border-dark-bg-tertiary">
              <div class="flex space-x-2">
                <Button
                  variant="ghost"
                  size="sm"
                  onclick={() => window.location.href = `/wishlist/${item.id}`}
                >
                  Ver
                </Button>
                <Button
                  variant="danger"
                  size="sm"
                  onclick={() => handleDelete(item.id)}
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

