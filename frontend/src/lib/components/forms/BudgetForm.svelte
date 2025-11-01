<!-- Budget Form Component -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Button, Input, Select, Card } from '$lib/components/ui';
  import { apiClient } from '$lib/api/client';
  import type { Wallet, Category } from '../../types';
  import type { Budget, BudgetWithSpent, BudgetCreate, BudgetUpdate } from '../../api/budgets';

  interface Props {
    budget?: Budget | BudgetWithSpent;
    onSubmit: (data: BudgetCreate | BudgetUpdate) => Promise<void>;
    onCancel?: () => void;
  }

  let {
    budget,
    onSubmit,
    onCancel,
  }: Props = $props();

  const isEditing = !!budget;

  // Form state
  let name = $state(budget?.name || '');
  let description = $state(budget?.description || '');
  let amount = $state(budget?.amount?.toString() || '0');
  let period = $state<(BudgetCreate | BudgetUpdate)['period']>(budget?.period || 'monthly');
  let startDate = $state(budget?.start_date ? budget.start_date.split('T')[0] : '');
  let endDate = $state(budget?.end_date ? budget.end_date.split('T')[0] : '');
  let alertThreshold = $state(budget?.alert_threshold?.toString() || '80');
  let walletId = $state(budget?.wallet_id || '');
  let categoryId = $state(budget?.category_id || '');
  let status = $state<(BudgetCreate | BudgetUpdate)['status']>(budget?.status || 'active');
  let isActive = $state(budget?.is_active ?? true);

  // Data for dropdowns
  let wallets = $state<Wallet[]>([]);
  let categories = $state<Category[]>([]);
  let loadingWallets = $state(false);
  let loadingCategories = $state(false);

  let loading = $state(false);
  let error = $state('');

  const periodOptions = [
    { value: 'monthly', label: 'Mensal' },
    { value: 'quarterly', label: 'Trimestral' },
    { value: 'yearly', label: 'Anual' },
    { value: 'custom', label: 'Personalizado' },
  ];

  const statusOptions = [
    { value: 'active', label: 'Ativo' },
    { value: 'exceeded', label: 'Excedido' },
    { value: 'completed', label: 'Concluído' },
    { value: 'cancelled', label: 'Cancelado' },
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
      const response = await apiClient.get<Category[]>('/categories');
      categories = response.data.filter(cat => cat.type === 'expense' || cat.type === 'both');
    } catch (err) {
      console.error('Erro ao carregar categorias:', err);
    } finally {
      loadingCategories = false;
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

  const categoryOptions = $derived.by(() => {
    return [
      { value: '', label: 'Nenhuma' },
      ...categories.map((category) => ({
        value: category.id,
        label: category.name,
      })),
    ];
  });

  async function handleSubmit() {
    error = '';
    
    // Validation
    if (!name.trim()) {
      error = 'Nome do orçamento é obrigatório';
      return;
    }

    const amountNum = parseFloat(amount);
    if (amountNum <= 0) {
      error = 'Valor deve ser maior que zero';
      return;
    }

    if (!startDate) {
      error = 'Data de início é obrigatória';
      return;
    }

    if (!endDate) {
      error = 'Data de fim é obrigatória';
      return;
    }

    const start = new Date(startDate);
    const end = new Date(endDate);
    if (end < start) {
      error = 'Data de fim deve ser posterior à data de início';
      return;
    }

    const alertThresholdNum = alertThreshold ? parseFloat(alertThreshold) : undefined;
    if (alertThresholdNum !== undefined && (alertThresholdNum < 0 || alertThresholdNum > 100)) {
      error = 'Limite de alerta deve estar entre 0 e 100';
      return;
    }

    try {
      loading = true;

      const formData: BudgetCreate | BudgetUpdate = {
        name: name.trim(),
        description: description.trim() || undefined,
        amount: amountNum,
        period,
        start_date: startDate,
        end_date: endDate,
        alert_threshold: alertThresholdNum,
        wallet_id: walletId || undefined,
        category_id: categoryId || undefined,
        status,
        is_active: isActive,
      };

      await onSubmit(formData);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao salvar orçamento';
    } finally {
      loading = false;
    }
  }

  function calculateDefaultEndDate() {
    if (!startDate) return;
    const start = new Date(startDate);
    
    if (period === 'monthly') {
      start.setMonth(start.getMonth() + 1);
    } else if (period === 'quarterly') {
      start.setMonth(start.getMonth() + 3);
    } else if (period === 'yearly') {
      start.setFullYear(start.getFullYear() + 1);
    }
    
    if (period !== 'custom') {
      const year = start.getFullYear();
      const month = String(start.getMonth() + 1).padStart(2, '0');
      const day = String(start.getDate()).padStart(2, '0');
      endDate = `${year}-${month}-${day}`;
    }
  }

  $effect(() => {
    if (period && startDate && !isEditing) {
      calculateDefaultEndDate();
    }
  });
</script>

<Card>
  <form onsubmit={(e) => { e.preventDefault(); handleSubmit(); }} class="space-y-6">
    {#if error}
      <div class="p-4 bg-red-50 border border-red-200 rounded-lg">
        <p class="text-sm text-red-600">{error}</p>
      </div>
    {/if}

    <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
      <!-- Name -->
      <div class="md:col-span-2">
        <label for="name" class="block text-sm font-medium text-dark-text-secondary mb-2">
          Nome <span class="text-red-500">*</span>
        </label>
        <Input
          id="name"
          type="text"
          bind:value={name}
          placeholder="Ex: Orçamento Mensal de Alimentação"
          required
        />
      </div>

      <!-- Description -->
      <div class="md:col-span-2">
        <label for="description" class="block text-sm font-medium text-dark-text-secondary mb-2">
          Descrição
        </label>
        <textarea
          id="description"
          bind:value={description}
          placeholder="Descrição do orçamento (opcional)"
          class="w-full px-3 py-2 border border-dark-bg-tertiary rounded-lg bg-dark-bg-primary text-dark-text-primary focus:outline-none focus:ring-2 focus:ring-blue-500"
          rows="3"
        />
      </div>

      <!-- Amount -->
      <div>
        <label for="amount" class="block text-sm font-medium text-dark-text-secondary mb-2">
          Valor Orçado <span class="text-red-500">*</span>
        </label>
        <Input
          id="amount"
          type="number"
          step="0.01"
          min="0"
          bind:value={amount}
          placeholder="0.00"
          required
        />
      </div>

      <!-- Period -->
      <div>
        <label for="period" class="block text-sm font-medium text-dark-text-secondary mb-2">
          Período
        </label>
        <Select
          id="period"
          bind:value={period}
          options={periodOptions}
        />
      </div>

      <!-- Start Date -->
      <div>
        <label for="startDate" class="block text-sm font-medium text-dark-text-secondary mb-2">
          Data de Início <span class="text-red-500">*</span>
        </label>
        <Input
          id="startDate"
          type="date"
          bind:value={startDate}
          required
        />
      </div>

      <!-- End Date -->
      <div>
        <label for="endDate" class="block text-sm font-medium text-dark-text-secondary mb-2">
          Data de Fim <span class="text-red-500">*</span>
        </label>
        <Input
          id="endDate"
          type="date"
          bind:value={endDate}
          required
        />
      </div>

      <!-- Alert Threshold -->
      <div>
        <label for="alertThreshold" class="block text-sm font-medium text-dark-text-secondary mb-2">
          Limite de Alerta (%)
        </label>
        <Input
          id="alertThreshold"
          type="number"
          step="0.01"
          min="0"
          max="100"
          bind:value={alertThreshold}
          placeholder="80"
        />
        <p class="text-xs text-dark-text-secondary mt-1">
          Alerta quando o gasto atingir esta porcentagem
        </p>
      </div>

      <!-- Wallet -->
      <div>
        <label for="walletId" class="block text-sm font-medium text-dark-text-secondary mb-2">
          Carteira
        </label>
        <Select
          id="walletId"
          bind:value={walletId}
          options={walletOptions}
          disabled={loadingWallets}
        />
      </div>

      <!-- Category -->
      <div>
        <label for="categoryId" class="block text-sm font-medium text-dark-text-secondary mb-2">
          Categoria
        </label>
        <Select
          id="categoryId"
          bind:value={categoryId}
          options={categoryOptions}
          disabled={loadingCategories}
        />
      </div>

      <!-- Status -->
      <div>
        <label for="status" class="block text-sm font-medium text-dark-text-secondary mb-2">
          Status
        </label>
        <Select
          id="status"
          bind:value={status}
          options={statusOptions}
        />
      </div>

      <!-- Is Active -->
      <div class="flex items-center pt-6">
        <input
          id="isActive"
          type="checkbox"
          bind:checked={isActive}
          class="w-4 h-4 text-blue-600 bg-dark-bg-primary border-dark-bg-tertiary rounded focus:ring-blue-500"
        />
        <label for="isActive" class="ml-2 text-sm font-medium text-dark-text-secondary">
          Ativo
        </label>
      </div>
    </div>

    <!-- Actions -->
    <div class="flex justify-end gap-4 pt-4 border-t border-dark-bg-tertiary">
      {#if onCancel}
        <Button type="button" variant="ghost" onclick={onCancel} disabled={loading}>
          Cancelar
        </Button>
      {/if}
      <Button type="submit" variant="primary" disabled={loading}>
        {loading ? 'Salvando...' : isEditing ? 'Atualizar' : 'Criar'}
      </Button>
    </div>
  </form>
</Card>

