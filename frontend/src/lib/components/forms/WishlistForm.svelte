<!-- Wishlist Form Component -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Button, Input, Select, Card } from '$lib/components/ui';
  import { apiClient } from '$lib/api/client';
  import type { WishlistItem } from '../../types';
  import type { WishlistItemCreate, WishlistItemUpdate } from '../../api/wishlist';
  import type { Wallet } from '../../types';

  interface Props {
    wishlistItem?: WishlistItem;
    onSubmit: (data: WishlistItemCreate | WishlistItemUpdate) => Promise<void>;
    onCancel?: () => void;
  }

  let {
    wishlistItem,
    onSubmit,
    onCancel,
  }: Props = $props();

  const isEditing = !!wishlistItem;

  // Form state
  let name = $state(wishlistItem?.name || '');
  let description = $state(wishlistItem?.description || '');
  let targetPrice = $state(wishlistItem?.target_price?.toString() || '0');
  let currentSavedAmount = $state(wishlistItem?.current_saved_amount?.toString() || '0');
  let priority = $state<(WishlistItemCreate | WishlistItemUpdate)['priority']>(wishlistItem?.priority || 'medium');
  let category = $state<(WishlistItemCreate | WishlistItemUpdate)['category']>(wishlistItem?.category || 'other');
  let status = $state<(WishlistItemCreate | WishlistItemUpdate)['status']>(wishlistItem?.status || 'wishlist');
  let targetDate = $state(wishlistItem?.target_date ? wishlistItem.target_date.split('T')[0] : '');
  let purchaseDate = $state(wishlistItem?.purchase_date ? wishlistItem.purchase_date.split('T')[0] : '');
  let actualPrice = $state(wishlistItem?.actual_price?.toString() || '');
  let imageUrl = $state(wishlistItem?.image_url || '');
  let walletId = $state(wishlistItem?.wallet_id || '');

  // Wallets for dropdown
  let wallets = $state<Wallet[]>([]);
  let loadingWallets = $state(false);

  let loading = $state(false);
  let error = $state('');

  const priorityOptions = [
    { value: 'high', label: 'Alta' },
    { value: 'medium', label: 'Média' },
    { value: 'low', label: 'Baixa' },
  ];

  const categoryOptions = [
    { value: 'electronics', label: 'Eletrônicos' },
    { value: 'clothing', label: 'Roupas' },
    { value: 'travel', label: 'Viagem' },
    { value: 'food', label: 'Comida' },
    { value: 'entertainment', label: 'Entretenimento' },
    { value: 'home', label: 'Casa' },
    { value: 'health', label: 'Saúde' },
    { value: 'education', label: 'Educação' },
    { value: 'sports', label: 'Esportes' },
    { value: 'other', label: 'Outro' },
  ];

  const statusOptions = [
    { value: 'wishlist', label: 'Lista de Desejos' },
    { value: 'saved', label: 'Economizando' },
    { value: 'purchased', label: 'Comprado' },
    { value: 'cancelled', label: 'Cancelado' },
  ];

  onMount(async () => {
    await loadWallets();
  });

  async function loadWallets() {
    try {
      loadingWallets = true;
      const response = await apiClient.get<Wallet[]>('/wallets');
      wallets = response.data;
    } catch (err) {
      console.error('Erro ao carregar carteiras:', err);
    } finally {
      loadingWallets = false;
    }
  }

  const walletOptions = $derived.by(() => {
    return [
      { value: '', label: 'Nenhuma' },
      ...wallets.map((wallet) => ({
        value: wallet.id,
        label: wallet.name,
      })),
    ];
  });

  async function handleSubmit() {
    error = '';
    
    // Validation
    if (!name.trim()) {
      error = 'Nome do item é obrigatório';
      return;
    }

    const targetPriceNum = parseFloat(targetPrice);
    const currentSavedAmountNum = parseFloat(currentSavedAmount);

    if (targetPriceNum <= 0) {
      error = 'Preço alvo deve ser maior que zero';
      return;
    }

    if (currentSavedAmountNum < 0) {
      error = 'Valor salvo deve ser maior ou igual a zero';
      return;
    }

    if (currentSavedAmountNum > targetPriceNum) {
      error = 'Valor salvo não pode exceder o preço alvo';
      return;
    }

    if (actualPrice) {
      const actualPriceNum = parseFloat(actualPrice);
      if (actualPriceNum < 0) {
        error = 'Preço real deve ser maior ou igual a zero';
        return;
      }
    }

    try {
      loading = true;
      
      const formData: WishlistItemCreate | WishlistItemUpdate = {
        name: name.trim(),
        description: description.trim() || undefined,
        target_price: targetPriceNum,
        current_saved_amount: currentSavedAmountNum,
        priority: priority,
        category: category,
        status: status,
        target_date: targetDate || undefined,
        purchase_date: purchaseDate || undefined,
        actual_price: actualPrice ? parseFloat(actualPrice) : undefined,
        image_url: imageUrl.trim() || undefined,
        wallet_id: walletId || undefined,
      };

      await onSubmit(formData);
    } catch (err: any) {
      error = err.response?.data?.detail || err.message || 'Erro ao salvar item';
    } finally {
      loading = false;
    }
  }

  function handleCancel() {
    if (onCancel) {
      onCancel();
    }
  }

  const remainingAmount = $derived.by(() => {
    const target = parseFloat(targetPrice) || 0;
    const saved = parseFloat(currentSavedAmount) || 0;
    return Math.max(0, target - saved);
  });

  const progressPercentage = $derived.by(() => {
    const target = parseFloat(targetPrice) || 0;
    const saved = parseFloat(currentSavedAmount) || 0;
    if (target === 0) return 0;
    return Math.round((saved / target) * 100);
  });

  function formatCurrency(value: number) {
    return new Intl.NumberFormat('pt-BR', {
      style: 'currency',
      currency: 'BRL',
    }).format(value);
  }
</script>

<Card>
  <form onsubmit={(e) => { e.preventDefault(); handleSubmit(); }}>
    <div class="space-y-4">
      <h2 class="text-2xl font-bold text-dark-text-primary mb-4">
        {isEditing ? 'Editar Item' : 'Novo Item da Wishlist'}
      </h2>

      {#if error}
        <div class="p-4 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg">
          <p class="text-sm text-dark-accent-red">{error}</p>
        </div>
      {/if}

      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <Input
          label="Nome do Item"
          bind:value={name}
          placeholder="Ex: iPhone 15 Pro"
          required
        />

        <Select
          label="Prioridade"
          bind:value={priority}
          options={priorityOptions}
          required
        />

        <Select
          label="Categoria"
          bind:value={category}
          options={categoryOptions}
          required
        />

        <Select
          label="Status"
          bind:value={status}
          options={statusOptions}
          required
        />

        <Input
          label="Preço Alvo"
          bind:value={targetPrice}
          type="number"
          step="0.01"
          min="0.01"
          placeholder="0.00"
          required
        />

        <Input
          label="Valor Já Salvo"
          bind:value={currentSavedAmount}
          type="number"
          step="0.01"
          min="0"
          placeholder="0.00"
          required
        />

        <Input
          label="Data Alvo (Opcional)"
          bind:value={targetDate}
          type="date"
        />

        <Input
          label="Data de Compra (Opcional)"
          bind:value={purchaseDate}
          type="date"
        />

        <Input
          label="Preço Real Pago (Opcional)"
          bind:value={actualPrice}
          type="number"
          step="0.01"
          min="0"
          placeholder="0.00"
        />

        <Select
          label="Carteira (Opcional)"
          bind:value={walletId}
          options={walletOptions}
          placeholder="Nenhuma"
          disabled={loadingWallets}
        />

        <Input
          label="URL da Imagem (Opcional)"
          bind:value={imageUrl}
          type="url"
          placeholder="https://exemplo.com/imagem.jpg"
        />

        <Input
          label="Descrição"
          bind:value={description}
          placeholder="Descrição adicional (opcional)"
        />
      </div>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-4 p-4 bg-dark-bg-tertiary rounded-lg">
        <div class="flex justify-between items-center">
          <span class="text-sm text-dark-text-secondary">Valor Restante:</span>
          <span class="text-lg font-bold text-dark-accent-green">
            {formatCurrency(remainingAmount)}
          </span>
        </div>
        <div class="flex justify-between items-center">
          <span class="text-sm text-dark-text-secondary">Progresso:</span>
          <span class="text-lg font-bold text-dark-text-primary">
            {progressPercentage}%
          </span>
        </div>
      </div>

      <div class="flex justify-end space-x-4 pt-4">
        {#if onCancel}
          <Button type="button" variant="ghost" onclick={handleCancel} disabled={loading}>
            Cancelar
          </Button>
        {/if}
        <Button type="submit" variant="primary" disabled={loading}>
          {#if loading}
            Salvando...
          {:else}
            {isEditing ? 'Atualizar' : 'Criar'}
          {/if}
        </Button>
      </div>
    </div>
  </form>
</Card>

