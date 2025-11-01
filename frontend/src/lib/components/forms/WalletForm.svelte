<!-- Wallet Form Component -->
<script lang="ts">
  import { Button, Input, Select, Card } from '$lib/components/ui';
  import type { Wallet } from '../../types';
  import type { WalletCreate, WalletUpdate } from '../../api/wallets';

  interface Props {
    wallet?: Wallet;
    onSubmit: (data: WalletCreate | WalletUpdate) => Promise<void>;
    onCancel?: () => void;
  }

  let {
    wallet,
    onSubmit,
    onCancel,
  }: Props = $props();

  const isEditing = !!wallet;

  // Form state
  let name = $state(wallet?.name || '');
  let description = $state(wallet?.description || '');
  let initialBalance = $state(wallet?.initial_balance?.toString() || '0');
  let currency = $state(wallet?.currency || 'BRL');
  let isActive = $state(wallet?.is_active ?? false);

  let loading = $state(false);
  let error = $state('');

  const currencyOptions = [
    { value: 'BRL', label: 'BRL (Real Brasileiro)' },
    { value: 'USD', label: 'USD (Dólar Americano)' },
    { value: 'EUR', label: 'EUR (Euro)' },
    { value: 'GBP', label: 'GBP (Libra Esterlina)' },
    { value: 'JPY', label: 'JPY (Iene Japonês)' },
    { value: 'CNY', label: 'CNY (Yuan Chinês)' },
  ];

  async function handleSubmit() {
    error = '';
    
    // Validation
    if (!name.trim()) {
      error = 'Nome da carteira é obrigatório';
      return;
    }

    if (name.length > 255) {
      error = 'Nome da carteira deve ter no máximo 255 caracteres';
      return;
    }

    const initialBalanceNum = parseFloat(initialBalance);

    if (isNaN(initialBalanceNum)) {
      error = 'Saldo inicial deve ser um número válido';
      return;
    }

    if (!currency || currency.length !== 3) {
      error = 'Moeda deve ter 3 caracteres';
      return;
    }

    try {
      loading = true;
      
      const formData: WalletCreate | WalletUpdate = {
        name: name.trim(),
        description: description.trim() || undefined,
        initial_balance: initialBalanceNum,
        currency: currency,
        ...(isEditing && { is_active: isActive }),
      };

      await onSubmit(formData);
    } catch (err: any) {
      error = err.response?.data?.detail || err.message || 'Erro ao salvar carteira';
    } finally {
      loading = false;
    }
  }

  function handleCancel() {
    if (onCancel) {
      onCancel();
    }
  }

  function formatCurrency(value: number, currencyCode: string) {
    return new Intl.NumberFormat('pt-BR', {
      style: 'currency',
      currency: currencyCode,
    }).format(value);
  }
</script>

<Card>
  <form onsubmit={(e) => { e.preventDefault(); handleSubmit(); }}>
    <div class="space-y-4">
      <h2 class="text-2xl font-bold text-dark-text-primary mb-4">
        {isEditing ? 'Editar Carteira' : 'Nova Carteira'}
      </h2>

      {#if error}
        <div class="p-4 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg">
          <p class="text-sm text-dark-accent-red">{error}</p>
        </div>
      {/if}

      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <Input
          label="Nome da Carteira"
          bind:value={name}
          placeholder="Ex: Carteira Principal"
          required
        />

        <Select
          label="Moeda"
          bind:value={currency}
          options={currencyOptions}
          required
        />

        <Input
          label="Saldo Inicial"
          bind:value={initialBalance}
          type="number"
          step="0.01"
          placeholder="0.00"
          required
        />

        {#if isEditing}
          <div class="flex items-center space-x-2">
            <input
              type="checkbox"
              id="is_active"
              bind:checked={isActive}
              class="w-4 h-4 text-dark-accent-blue bg-dark-bg-secondary border-dark-bg-tertiary rounded focus:ring-dark-accent-blue"
            />
            <label for="is_active" class="text-sm font-medium text-dark-text-secondary">
              Carteira Ativa
            </label>
          </div>
        {/if}
      </div>

      <Input
        label="Descrição (Opcional)"
        bind:value={description}
        placeholder="Descreva sua carteira..."
      />

      {#if initialBalance && currency}
        <div class="p-4 bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800 rounded-lg">
          <div class="flex justify-between items-center">
            <span class="text-sm font-medium text-dark-text-primary">Saldo Inicial:</span>
            <span class="text-lg font-bold text-dark-text-primary">
              {formatCurrency(parseFloat(initialBalance) || 0, currency)}
            </span>
          </div>
        </div>
      {/if}

      <div class="flex gap-4 justify-end pt-4">
        {#if onCancel}
          <Button type="button" variant="secondary" onclick={handleCancel} disabled={loading}>
            Cancelar
          </Button>
        {/if}
        <Button type="submit" variant="primary" disabled={loading}>
          {#if loading}
            Salvando...
          {:else}
            {isEditing ? 'Atualizar' : 'Criar Carteira'}
          {/if}
        </Button>
      </div>
    </div>
  </form>
</Card>

