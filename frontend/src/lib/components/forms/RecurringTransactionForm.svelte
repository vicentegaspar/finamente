<!-- Recurring Transaction Form Component -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Button, Input, Select, Card } from '$lib/components/ui';
  import { apiClient } from '$lib/api/client';
  import type { RecurringTransaction } from '../../../types';
  import type {
    RecurringTransactionCreate,
    RecurringTransactionUpdate,
  } from '../../api/recurring_transactions';
  import type { Wallet, Category } from '../../../types';

  interface Props {
    recurringTransaction?: RecurringTransaction;
    onSubmit: (
      data: RecurringTransactionCreate | RecurringTransactionUpdate
    ) => Promise<void>;
    onCancel?: () => void;
  }

  let { recurringTransaction, onSubmit, onCancel }: Props = $props();

  const isEditing = !!recurringTransaction;

  // Form state
  let walletId = $state(recurringTransaction?.wallet_id || '');
  let categoryId = $state(recurringTransaction?.category_id || '');
  let subcategoryId = $state(recurringTransaction?.subcategory_id || '');
  let type = $state<'income' | 'expense'>(recurringTransaction?.type || 'expense');
  let classification = $state<'fixed' | 'variable'>(
    recurringTransaction?.classification || 'fixed'
  );
  let value = $state(recurringTransaction?.value?.toString() || '');
  let description = $state(recurringTransaction?.description || '');
  let notes = $state(recurringTransaction?.notes || '');
  let frequency = $state<'daily' | 'weekly' | 'monthly' | 'yearly'>(
    recurringTransaction?.frequency || 'monthly'
  );
  let startDate = $state(
    recurringTransaction?.start_date
      ? recurringTransaction.start_date.split('T')[0]
      : new Date().toISOString().split('T')[0]
  );
  let endDate = $state(
    recurringTransaction?.end_date
      ? recurringTransaction.end_date.split('T')[0]
      : ''
  );
  let dayOfMonth = $state(
    recurringTransaction?.day_of_month?.toString() || ''
  );
  let dayOfWeek = $state(
    recurringTransaction?.day_of_week?.toString() || ''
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

  const frequencyOptions = [
    { value: 'daily', label: 'Diária' },
    { value: 'weekly', label: 'Semanal' },
    { value: 'monthly', label: 'Mensal' },
    { value: 'yearly', label: 'Anual' },
  ];

  const dayOfWeekOptions = [
    { value: '0', label: 'Segunda-feira' },
    { value: '1', label: 'Terça-feira' },
    { value: '2', label: 'Quarta-feira' },
    { value: '3', label: 'Quinta-feira' },
    { value: '4', label: 'Sexta-feira' },
    { value: '5', label: 'Sábado' },
    { value: '6', label: 'Domingo' },
  ];

  const dayOfMonthOptions = Array.from({ length: 31 }, (_, i) => ({
    value: String(i + 1),
    label: String(i + 1),
  }));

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

    return (parentCategory.subcategories || []).map((subcat) => ({
      value: subcat.id,
      label: subcat.name,
    }));
  });

  const showDayOfMonth = $derived(frequency === 'monthly');
  const showDayOfWeek = $derived(frequency === 'weekly');

  async function handleSubmit() {
    error = '';

    // Validation
    if (!walletId) {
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

    if (!startDate) {
      error = 'Data de início é obrigatória';
      return;
    }

    if (endDate && new Date(endDate) < new Date(startDate)) {
      error = 'Data de término deve ser após a data de início';
      return;
    }

    if (frequency === 'weekly' && !dayOfWeek) {
      error = 'Dia da semana é obrigatório para frequência semanal';
      return;
    }

    if (frequency === 'monthly' && !dayOfMonth) {
      error = 'Dia do mês é obrigatório para frequência mensal';
      return;
    }

    try {
      loading = true;

      const formData: RecurringTransactionCreate | RecurringTransactionUpdate = {
        ...(isEditing ? {} : { wallet_id: walletId }),
        ...(isEditing && walletId ? { wallet_id: walletId } : {}),
        category_id: categoryId,
        ...(subcategoryId ? { subcategory_id: subcategoryId } : {}),
        type,
        classification,
        value: parseFloat(value),
        description: description.trim(),
        ...(notes.trim() ? { notes: notes.trim() } : {}),
        frequency,
        start_date: startDate,
        ...(endDate ? { end_date: endDate } : {}),
        ...(dayOfMonth ? { day_of_month: parseInt(dayOfMonth) } : {}),
        ...(dayOfWeek ? { day_of_week: parseInt(dayOfWeek) } : {}),
      };

      await onSubmit(formData);
    } catch (err: any) {
      error =
        err.response?.data?.detail ||
        err.message ||
        'Erro ao salvar transação recorrente';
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
        {isEditing ? 'Editar Transação Recorrente' : 'Nova Transação Recorrente'}
      </h2>

      {#if error}
        <div class="p-4 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg">
          <p class="text-sm text-dark-accent-red">{error}</p>
        </div>
      {/if}

      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <Select
          label="Carteira"
          bind:value={walletId}
          options={walletOptions}
          disabled={loadingWallets || loading}
          required
        />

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
          label="Descrição"
          bind:value={description}
          placeholder="Ex: Aluguel mensal"
          required
        />

        <Select
          label="Frequência"
          bind:value={frequency}
          options={frequencyOptions}
          disabled={loading}
          required
        />

        <Input
          label="Data de Início"
          bind:value={startDate}
          type="date"
          required
        />

        <Input label="Data de Término (opcional)" bind:value={endDate} type="date" />

        {#if showDayOfWeek}
          <Select
            label="Dia da Semana"
            bind:value={dayOfWeek}
            options={dayOfWeekOptions}
            disabled={loading}
            required
          />
        {/if}

        {#if showDayOfMonth}
          <Select
            label="Dia do Mês"
            bind:value={dayOfMonth}
            options={dayOfMonthOptions}
            disabled={loading}
            required
          />
        {/if}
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

