<!-- Transaction Form Component -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Button, Input, Select, Card } from '$lib/components/ui';
  import { apiClient } from '$lib/api/client';
  import type { Transaction } from '../../types';
  import type { TransactionCreate, TransactionUpdate } from '../../api/transactions';
  import type { Wallet, Category } from '../../types';

  interface Props {
    transaction?: Transaction;
    onSubmit: (data: TransactionCreate | TransactionUpdate) => Promise<void>;
    onCancel?: () => void;
  }

  let {
    transaction,
    onSubmit,
    onCancel,
  }: Props = $props();

  const isEditing = !!transaction;

  // Form state
  let walletId = $state(transaction?.wallet_id || '');
  let type = $state<'income' | 'expense'>(transaction?.type || 'expense');
  let classification = $state<'fixed' | 'variable'>(
    transaction?.classification || 'variable'
  );
  let categoryId = $state(transaction?.category_id || '');
  let subcategoryId = $state(transaction?.subcategory_id || '');
  let value = $state(transaction?.value?.toString() || '');
  let dueDate = $state(
    transaction?.due_date
      ? new Date(transaction.due_date).toISOString().split('T')[0]
      : new Date().toISOString().split('T')[0]
  );
  let paidDate = $state(
    transaction?.paid_date
      ? new Date(transaction.paid_date).toISOString().split('T')[0]
      : ''
  );
  let description = $state(transaction?.description || '');
  let notes = $state(transaction?.notes || '');
  let isRecurring = $state(transaction?.is_recurring || false);
  let recurrenceFrequency = $state<
    'daily' | 'weekly' | 'monthly' | 'yearly' | ''
  >(transaction?.recurrence_frequency || '');
  let status = $state<'pending' | 'paid' | 'overdue' | 'cancelled'>(
    transaction?.status || 'pending'
  );

  let loading = $state(false);
  let error = $state('');
  let wallets = $state<Wallet[]>([]);
  let categories = $state<Category[]>([]);
  let loadingWallets = $state(false);
  let loadingCategories = $state(false);

  const typeOptions = [
    { value: 'income', label: 'Receita' },
    { value: 'expense', label: 'Despesa' },
  ];

  const classificationOptions = [
    { value: 'fixed', label: 'Fixa' },
    { value: 'variable', label: 'Variável' },
  ];

  const recurrenceFrequencyOptions = [
    { value: '', label: 'Nenhuma' },
    { value: 'daily', label: 'Diária' },
    { value: 'weekly', label: 'Semanal' },
    { value: 'monthly', label: 'Mensal' },
    { value: 'yearly', label: 'Anual' },
  ];

  const statusOptions = [
    { value: 'pending', label: 'Pendente' },
    { value: 'paid', label: 'Paga' },
    { value: 'overdue', label: 'Vencida' },
    { value: 'cancelled', label: 'Cancelada' },
  ];

  onMount(async () => {
    await Promise.all([loadWallets(), loadCategories()]);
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

  async function loadCategories() {
    try {
      loadingCategories = true;
      const response = await apiClient.get<Category[]>('/categories', {
        params: {
          include_subcategories: true,
          type_filter: type === 'income' ? 'income' : 'expense',
        },
      });
      categories = response.data;
    } catch (err) {
      console.error('Erro ao carregar categorias:', err);
    } finally {
      loadingCategories = false;
    }
  }

  let previousType = $state<'income' | 'expense' | ''>('');
  
  $effect(() => {
    // Reload categories when type changes
    if (type && type !== previousType && previousType !== '') {
      loadCategories();
      categoryId = '';
      subcategoryId = '';
    }
    previousType = type;
  });

  const walletOptions = $derived.by(() => {
    return wallets.map((wallet) => ({
      value: wallet.id,
      label: wallet.name,
    }));
  });

  const categoryOptions = $derived.by(() => {
    const filteredCategories = categories.filter((cat) => {
      if (type === 'income') {
        return cat.type === 'income' || cat.type === 'both';
      } else {
        return cat.type === 'expense' || cat.type === 'both';
      }
    });

    return filteredCategories
      .filter((cat) => !cat.parent_id)
      .map((cat) => ({
        value: cat.id,
        label: cat.name,
      }));
  });

  const subcategoryOptions = $derived.by(() => {
    if (!categoryId) return [];

    const parentCategory = categories.find((cat) => cat.id === categoryId);
    if (!parentCategory) return [];

    return (parentCategory.subcategories || [])
      .map((subcat) => ({
        value: subcat.id,
        label: subcat.name,
      }));
  });

  async function handleSubmit() {
    error = '';

    // Validation
    if (!isEditing && !walletId) {
      error = 'Carteira é obrigatória';
      return;
    }

    if (!categoryId) {
      error = 'Categoria é obrigatória';
      return;
    }

    if (!value || parseFloat(value) <= 0) {
      error = 'Valor deve ser maior que zero';
      return;
    }

    if (!description.trim()) {
      error = 'Descrição é obrigatória';
      return;
    }

    if (!dueDate) {
      error = 'Data de vencimento é obrigatória';
      return;
    }

    if (isRecurring && !recurrenceFrequency) {
      error = 'Frequência de recorrência é obrigatória para transações recorrentes';
      return;
    }

    try {
      loading = true;

      const formData: TransactionCreate | TransactionUpdate = {
        ...(isEditing ? {} : { wallet_id: walletId }),
        type,
        classification,
        category_id: categoryId,
        ...(subcategoryId ? { subcategory_id: subcategoryId } : {}),
        value: parseFloat(value),
        due_date: dueDate,
        ...(paidDate ? { paid_date: paidDate } : {}),
        description: description.trim(),
        ...(notes.trim() ? { notes: notes.trim() } : {}),
        is_recurring: isRecurring,
        ...(isRecurring && recurrenceFrequency
          ? { recurrence_frequency: recurrenceFrequency }
          : {}),
        status,
      };

      await onSubmit(formData);
    } catch (err: any) {
      error =
        err.response?.data?.detail || err.message || 'Erro ao salvar transação';
    } finally {
      loading = false;
    }
  }

  function handleCancel() {
    if (onCancel) {
      onCancel();
    }
  }

  function formatCurrency(value: string) {
    const num = parseFloat(value) || 0;
    return new Intl.NumberFormat('pt-BR', {
      style: 'currency',
      currency: 'BRL',
    }).format(num);
  }
</script>

<Card>
  <form onsubmit={(e) => { e.preventDefault(); handleSubmit(); }}>
    <div class="space-y-4">
      <h2 class="text-2xl font-bold text-dark-text-primary mb-4">
        {isEditing ? 'Editar Transação' : 'Nova Transação'}
      </h2>

      {#if error}
        <div class="p-4 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg">
          <p class="text-sm text-dark-accent-red">{error}</p>
        </div>
      {/if}

      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        {#if !isEditing}
          <Select
            label="Carteira"
            bind:value={walletId}
            options={walletOptions}
            disabled={loadingWallets || loading}
            required
          />
        {/if}

        <Select
          label="Tipo"
          bind:value={type}
          options={typeOptions}
          disabled={loading}
          required
        />

        <Select
          label="Classificação"
          bind:value={classification}
          options={classificationOptions}
          disabled={loading}
          required
        />

        <Select
          label="Categoria"
          bind:value={categoryId}
          options={categoryOptions}
          disabled={loadingCategories || loading}
          required
        />

        {#if subcategoryOptions.length > 0}
          <Select
            label="Subcategoria"
            bind:value={subcategoryId}
            options={subcategoryOptions}
            disabled={loadingCategories || loading}
            placeholder="Nenhuma"
          />
        {/if}

        <Input
          label="Valor"
          bind:value={value}
          type="number"
          step="0.01"
          min="0.01"
          placeholder="0.00"
          required
        />

        <div class="p-2 bg-dark-bg-tertiary rounded-lg">
          <div class="flex justify-between items-center">
            <span class="text-sm text-dark-text-secondary">Valor:</span>
            <span class="text-lg font-bold text-dark-text-primary">
              {formatCurrency(value)}
            </span>
          </div>
        </div>

        <Input
          label="Data de Vencimento"
          bind:value={dueDate}
          type="date"
          required
        />

        <Input
          label="Data de Pagamento"
          bind:value={paidDate}
          type="date"
        />

        <Input
          label="Descrição"
          bind:value={description}
          placeholder="Ex: Compra no supermercado"
          required
        />

        <Select
          label="Status"
          bind:value={status}
          options={statusOptions}
          disabled={loading}
          required
        />
      </div>

      <div class="space-y-4">
        <div class="w-full">
          <label class="block text-sm font-medium text-dark-text-secondary mb-1">
            Observações
          </label>
          <textarea
            bind:value={notes}
            placeholder="Observações adicionais..."
            rows="3"
            disabled={loading}
            class="w-full px-4 py-2 bg-dark-bg-secondary border border-dark-bg-tertiary rounded-lg text-dark-text-primary placeholder-dark-text-tertiary focus:outline-none focus:ring-2 focus:ring-dark-accent-blue focus:border-transparent disabled:opacity-50 disabled:cursor-not-allowed"
          />
        </div>

        <div class="flex items-center space-x-2">
          <input
            type="checkbox"
            id="is_recurring"
            bind:checked={isRecurring}
            class="w-4 h-4 text-dark-accent-blue bg-dark-bg-secondary border-dark-bg-tertiary rounded focus:ring-dark-accent-blue"
          />
          <label for="is_recurring" class="text-sm font-medium text-dark-text-secondary">
            Transação Recorrente
          </label>
        </div>

        {#if isRecurring}
          <Select
            label="Frequência de Recorrência"
            bind:value={recurrenceFrequency}
            options={recurrenceFrequencyOptions}
            disabled={loading}
            required
          />
        {/if}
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

