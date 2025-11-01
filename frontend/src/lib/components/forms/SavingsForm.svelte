<!-- Savings Form Component -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Button, Input, Select, Card } from '$lib/components/ui';
  import { apiClient } from '$lib/api/client';
  import type { SavingsGoal } from '../../types';
  import type { SavingsGoalCreate, SavingsGoalUpdate } from '../../api/savings';
  import type { Wallet } from '../../types';

  interface Props {
    savingsGoal?: SavingsGoal;
    onSubmit: (data: SavingsGoalCreate | SavingsGoalUpdate) => Promise<void>;
    onCancel?: () => void;
  }

  let {
    savingsGoal,
    onSubmit,
    onCancel,
  }: Props = $props();

  const isEditing = !!savingsGoal;

  // Form state
  let name = $state(savingsGoal?.name || '');
  let description = $state(savingsGoal?.description || '');
  let targetAmount = $state(savingsGoal?.target_amount?.toString() || '0');
  let currentAmount = $state(savingsGoal?.current_amount?.toString() || '0');
  let targetDate = $state(savingsGoal?.target_date ? savingsGoal.target_date.split('T')[0] : '');
  let priority = $state<(SavingsGoalCreate | SavingsGoalUpdate)['priority']>(savingsGoal?.priority || 'medium');
  let status = $state<(SavingsGoalCreate | SavingsGoalUpdate)['status']>(savingsGoal?.status || 'active');
  let walletId = $state(savingsGoal?.wallet_id || '');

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

  const statusOptions = [
    { value: 'active', label: 'Ativa' },
    { value: 'completed', label: 'Concluída' },
    { value: 'paused', label: 'Pausada' },
    { value: 'cancelled', label: 'Cancelada' },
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
      error = 'Nome da meta é obrigatório';
      return;
    }

    const targetAmountNum = parseFloat(targetAmount);
    const currentAmountNum = parseFloat(currentAmount);

    if (targetAmountNum <= 0) {
      error = 'Valor alvo deve ser maior que zero';
      return;
    }

    if (currentAmountNum < 0) {
      error = 'Valor atual deve ser maior ou igual a zero';
      return;
    }

    if (currentAmountNum > targetAmountNum) {
      error = 'Valor atual não pode exceder o valor alvo';
      return;
    }

    try {
      loading = true;
      
      const formData: SavingsGoalCreate | SavingsGoalUpdate = {
        name: name.trim(),
        description: description.trim() || undefined,
        target_amount: targetAmountNum,
        current_amount: currentAmountNum,
        priority: priority,
        status: status,
        target_date: targetDate || undefined,
        wallet_id: walletId || undefined,
      };

      await onSubmit(formData);
    } catch (err: any) {
      error = err.response?.data?.detail || err.message || 'Erro ao salvar meta';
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
    const target = parseFloat(targetAmount) || 0;
    const current = parseFloat(currentAmount) || 0;
    return Math.max(0, target - current);
  });

  const progressPercentage = $derived.by(() => {
    const target = parseFloat(targetAmount) || 0;
    const current = parseFloat(currentAmount) || 0;
    if (target === 0) return 0;
    return Math.round((current / target) * 100);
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
        {isEditing ? 'Editar Meta de Economia' : 'Nova Meta de Economia'}
      </h2>

      {#if error}
        <div class="p-4 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg">
          <p class="text-sm text-dark-accent-red">{error}</p>
        </div>
      {/if}

      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <Input
          label="Nome da Meta"
          bind:value={name}
          placeholder="Ex: Férias na Europa"
          required
        />

        <Select
          label="Prioridade"
          bind:value={priority}
          options={priorityOptions}
          required
        />

        <Select
          label="Status"
          bind:value={status}
          options={statusOptions}
          required
        />

        <Select
          label="Carteira (Opcional)"
          bind:value={walletId}
          options={walletOptions}
        />

        <Input
          label="Valor Alvo"
          bind:value={targetAmount}
          type="number"
          step="0.01"
          min="0.01"
          placeholder="0.00"
          required
        />

        <Input
          label="Valor Atual"
          bind:value={currentAmount}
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
      </div>

      <Input
        label="Descrição (Opcional)"
        bind:value={description}
        placeholder="Descreva sua meta de economia..."
        multiline
      />

      {#if targetAmount && currentAmount}
        <div class="p-4 bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800 rounded-lg space-y-2">
          <div class="flex justify-between items-center">
            <span class="text-sm font-medium text-dark-text-primary">Progresso</span>
            <span class="text-sm font-bold text-dark-text-primary">{progressPercentage}%</span>
          </div>
          <div class="w-full bg-gray-200 dark:bg-gray-700 rounded-full h-2.5">
            <div
              class="bg-blue-600 h-2.5 rounded-full transition-all"
              style="width: {Math.min(progressPercentage, 100)}%"
            ></div>
          </div>
          <div class="grid grid-cols-2 gap-4 text-sm">
            <div>
              <span class="text-dark-text-secondary">Valor atual:</span>
              <span class="font-medium text-dark-text-primary ml-2">
                {formatCurrency(parseFloat(currentAmount) || 0)}
              </span>
            </div>
            <div>
              <span class="text-dark-text-secondary">Restante:</span>
              <span class="font-medium text-dark-text-primary ml-2">
                {formatCurrency(remainingAmount)}
              </span>
            </div>
          </div>
        </div>
      {/if}

      <div class="flex gap-4 justify-end pt-4">
        {#if onCancel}
          <Button type="button" variant="secondary" onclick={handleCancel}>
            Cancelar
          </Button>
        {/if}
        <Button type="submit" disabled={loading}>
          {loading ? 'Salvando...' : isEditing ? 'Atualizar' : 'Criar Meta'}
        </Button>
      </div>
    </div>
  </form>
</Card>

