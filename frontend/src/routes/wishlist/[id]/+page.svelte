<!-- Wishlist Item Detail Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Card, Button, Loading, Badge } from '$lib/components/ui';
  import WishlistForm from '$lib/components/forms/WishlistForm.svelte';
  import { getWishlistItem, updateWishlistItem, deleteWishlistItem, getWishlistProgress, getWishlistRemaining } from '$lib/api/wishlist';
  import { wishlistStore } from '$lib/stores';
  import type { WishlistItem } from '../../../types';
  import type { WishlistItemUpdate } from '../../../lib/api/wishlist';

  interface Props {
    params: Promise<{ id: string }>;
  }

  let { params }: Props = $props();
  let id = $state<string>('');
  let item = $state<WishlistItem | null>(null);
  let progress = $state<{ progress_percentage: number; current_saved_amount: number; remaining_amount: number } | null>(null);
  let loading = $state(true);
  let editing = $state(false);
  let error = $state('');

  $effect(() => {
    params.then((p) => {
      id = p.id;
      loadItem();
    });
  });

  async function loadItem() {
    if (!id) return;
    
    try {
      loading = true;
      item = await getWishlistItem(id);
      
      try {
        const [progressData, remainingData] = await Promise.all([
          getWishlistProgress(id),
          getWishlistRemaining(id),
        ]);
        progress = {
          progress_percentage: progressData.progress_percentage,
          current_saved_amount: progressData.current_saved_amount,
          remaining_amount: remainingData.remaining_amount,
        };
      } catch {
        // If API fails, calculate manually
        if (item) {
          const remaining = Math.max(0, item.target_price - item.current_saved_amount);
          const progressPercentage = item.target_price === 0 ? 0 : Math.round((item.current_saved_amount / item.target_price) * 100);
          progress = {
            progress_percentage: progressPercentage,
            current_saved_amount: item.current_saved_amount,
            remaining_amount: remaining,
          };
        }
      }
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao carregar item';
    } finally {
      loading = false;
    }
  }

  async function handleUpdate(data: WishlistItemUpdate) {
    if (!id) return;
    
    try {
      const updated = await updateWishlistItem(id, data);
      wishlistStore.update(updated);
      item = updated;
      editing = false;
      
      // Reload progress
      try {
        const [progressData, remainingData] = await Promise.all([
          getWishlistProgress(id),
          getWishlistRemaining(id),
        ]);
        progress = {
          progress_percentage: progressData.progress_percentage,
          current_saved_amount: progressData.current_saved_amount,
          remaining_amount: remainingData.remaining_amount,
        };
      } catch {
        if (item) {
          const remaining = Math.max(0, item.target_price - item.current_saved_amount);
          const progressPercentage = item.target_price === 0 ? 0 : Math.round((item.current_saved_amount / item.target_price) * 100);
          progress = {
            progress_percentage: progressPercentage,
            current_saved_amount: item.current_saved_amount,
            remaining_amount: remaining,
          };
        }
      }
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao atualizar item';
      throw err;
    }
  }

  async function handleDelete() {
    if (!id || !confirm('Tem certeza que deseja excluir este item?')) {
      return;
    }

    try {
      await deleteWishlistItem(id);
      wishlistStore.remove(id);
      window.location.href = '/wishlist';
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao excluir item';
    }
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
</script>

{#if loading}
  <div class="flex items-center justify-center py-12">
    <Loading size="lg" />
  </div>
{:else if error && !item}
  <Card>
    <p class="text-dark-accent-red">{error}</p>
  </Card>
{:else if item}
  {#if editing}
    <WishlistForm
      wishlistItem={item}
      onSubmit={handleUpdate}
      onCancel={() => editing = false}
    />
  {:else}
    <div class="space-y-6">
      <div class="flex justify-between items-center">
        <div>
          <h1 class="text-3xl font-bold text-dark-text-primary mb-2">{item.name}</h1>
          <p class="text-dark-text-secondary">Detalhes do item da wishlist</p>
        </div>
        <div class="flex space-x-2">
          <Button variant="secondary" onclick={() => editing = true}>
            Editar
          </Button>
          <Button variant="danger" onclick={handleDelete}>
            Excluir
          </Button>
        </div>
      </div>

      {#if error}
        <Card>
          <p class="text-dark-accent-red">{error}</p>
        </Card>
      {/if}

      {#if item.image_url}
        <Card>
          <img
            src={item.image_url}
            alt={item.name}
            class="w-full h-64 object-cover rounded-lg"
          />
        </Card>
      {/if}

      <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
        <Card>
          <h2 class="text-xl font-bold text-dark-text-primary mb-4">Informações do Item</h2>
          <div class="space-y-3">
            <div>
              <p class="text-sm text-dark-text-secondary">Nome</p>
              <p class="text-lg font-medium text-dark-text-primary">{item.name}</p>
            </div>
            {#if item.description}
              <div>
                <p class="text-sm text-dark-text-secondary">Descrição</p>
                <p class="text-lg font-medium text-dark-text-primary">{item.description}</p>
              </div>
            {/if}
            <div>
              <p class="text-sm text-dark-text-secondary">Categoria</p>
              <p class="text-lg font-medium text-dark-text-primary">{getCategoryLabel(item.category)}</p>
            </div>
            <div>
              <p class="text-sm text-dark-text-secondary">Prioridade</p>
              <Badge class={getPriorityColor(item.priority)}>
                {getPriorityLabel(item.priority)}
              </Badge>
            </div>
            <div>
              <p class="text-sm text-dark-text-secondary">Status</p>
              <Badge class={getStatusColor(item.status)}>
                {getStatusLabel(item.status)}
              </Badge>
            </div>
          </div>
        </Card>

        <Card>
          <h2 class="text-xl font-bold text-dark-text-primary mb-4">Valores e Progresso</h2>
          <div class="space-y-3">
            <div class="flex justify-between">
              <span class="text-sm text-dark-text-secondary">Preço Alvo</span>
              <span class="text-lg font-bold text-dark-text-primary">
                {formatCurrency(item.target_price)}
              </span>
            </div>
            <div class="flex justify-between">
              <span class="text-sm text-dark-text-secondary">Valor Salvo</span>
              <span class="text-lg font-bold text-dark-accent-green">
                {formatCurrency(item.current_saved_amount)}
              </span>
            </div>
            {#if progress}
              <div class="pt-3 border-t border-dark-bg-tertiary">
                <div class="flex justify-between mb-2">
                  <span class="text-sm text-dark-text-secondary">Valor Restante</span>
                  <span class="text-lg font-bold text-dark-text-primary">
                    {formatCurrency(progress.remaining_amount)}
                  </span>
                </div>
                <div class="flex justify-between">
                  <span class="text-sm text-dark-text-secondary">Progresso</span>
                  <span class="text-lg font-bold text-dark-text-primary">
                    {progress.progress_percentage}%
                  </span>
                </div>
              </div>
            {/if}
            {#if item.actual_price !== null && item.actual_price !== undefined}
              <div class="flex justify-between">
                <span class="text-sm text-dark-text-secondary">Preço Real Pago</span>
                <span class="text-lg font-medium text-dark-text-primary">
                  {formatCurrency(item.actual_price)}
                </span>
              </div>
            {/if}
            {#if item.target_date}
              <div class="flex justify-between">
                <span class="text-sm text-dark-text-secondary">Data Alvo</span>
                <span class="text-lg font-medium text-dark-text-primary">
                  {formatDate(item.target_date)}
                </span>
              </div>
            {/if}
            {#if item.purchase_date}
              <div class="flex justify-between">
                <span class="text-sm text-dark-text-secondary">Data de Compra</span>
                <span class="text-lg font-medium text-dark-text-primary">
                  {formatDate(item.purchase_date)}
                </span>
              </div>
            {/if}
          </div>
        </Card>
      </div>

      {#if progress}
        <Card>
          <h2 class="text-xl font-bold text-dark-text-primary mb-4">Progresso de Economia</h2>
          <div class="space-y-4">
            <div>
              <div class="flex justify-between mb-2">
                <span class="text-sm text-dark-text-secondary">Progresso</span>
                <span class="text-lg font-bold text-dark-text-primary">
                  {progress.progress_percentage}%
                </span>
              </div>
              <div class="w-full bg-dark-bg-tertiary rounded-full h-3">
                <div
                  class="bg-dark-accent-green h-3 rounded-full transition-all duration-300"
                  style="width: {progress.progress_percentage}%"
                ></div>
              </div>
            </div>
            <div class="grid grid-cols-1 md:grid-cols-3 gap-4 pt-4 border-t border-dark-bg-tertiary">
              <div>
                <p class="text-sm text-dark-text-secondary">Valor Salvo</p>
                <p class="text-2xl font-bold text-dark-accent-green">
                  {formatCurrency(progress.current_saved_amount)}
                </p>
              </div>
              <div>
                <p class="text-sm text-dark-text-secondary">Valor Restante</p>
                <p class="text-2xl font-bold text-dark-text-primary">
                  {formatCurrency(progress.remaining_amount)}
                </p>
              </div>
              <div>
                <p class="text-sm text-dark-text-secondary">Preço Alvo</p>
                <p class="text-2xl font-bold text-dark-text-primary">
                  {formatCurrency(item.target_price)}
                </p>
              </div>
            </div>
          </div>
        </Card>
      {/if}

      <Card>
        <h2 class="text-xl font-bold text-dark-text-primary mb-4">Informações Adicionais</h2>
        <div class="grid grid-cols-2 gap-4 text-sm">
          <div>
            <p class="text-dark-text-secondary">Criado em</p>
            <p class="text-dark-text-primary">
              {formatDate(item.created_at)}
            </p>
          </div>
          <div>
            <p class="text-dark-text-secondary">Atualizado em</p>
            <p class="text-dark-text-primary">
              {formatDate(item.updated_at)}
            </p>
          </div>
        </div>
      </Card>
    </div>
  {/if}
{/if}

