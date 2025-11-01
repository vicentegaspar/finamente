<!-- Debt Form Component -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Button, Input, Select, Card } from '$lib/components/ui';
  import { apiClient } from '$lib/api/client';
  import type { Debt } from '../../types';
  import type { DebtCreate, DebtUpdate } from '../../api/debts';
  import type { Wallet } from '../../types';

  interface Props {
    debt?: Debt;
    onSubmit: (data: DebtCreate | DebtUpdate) => Promise<void>;
    onCancel?: () => void;
  }

  let {
    debt,
    onSubmit,
    onCancel,
  }: Props = $props();

  const isEditing = !!debt;

  // Form state
  let name = $state(debt?.name || '');
  let description = $state(debt?.description || '');
  let creditorName = $state(debt?.creditor_name || '');
  let debtType = $state<(DebtCreate | DebtUpdate)['debt_type']>(debt?.debt_type || 'loan');
  let totalAmount = $state(debt?.total_amount?.toString() || '0');
  let currentBalance = $state(debt?.current_balance?.toString() || '0');
  let interestRate = $state(debt?.interest_rate?.toString() || '');
  let dueDate = $state(debt?.due_date ? debt.due_date.split('T')[0] : '');
  let minimumPayment = $state(debt?.minimum_payment?.toString() || '');
  let paymentFrequency = $state<(DebtCreate | DebtUpdate)['payment_frequency'] | ''>(debt?.payment_frequency || '');
  let walletId = $state(debt?.wallet_id || '');
  let status = $state<(DebtCreate | DebtUpdate)['status']>(debt?.status || 'active');
  let isActive = $state(debt?.is_active ?? true);

  // Wallets for dropdown
  let wallets = $state<Wallet[]>([]);
  let loadingWallets = $state(false);

  let loading = $state(false);
  let error = $state('');

  const debtTypeOptions = [
    { value: 'loan', label: 'Empréstimo' },
    { value: 'credit_card', label: 'Cartão de Crédito' },
    { value: 'personal', label: 'Pessoal' },
    { value: 'mortgage', label: 'Hipoteca' },
    { value: 'student_loan', label: 'Empréstimo Estudantil' },
    { value: 'car_loan', label: 'Financiamento de Carro' },
    { value: 'other', label: 'Outro' },
  ];

  const paymentFrequencyOptions = [
    { value: 'weekly', label: 'Semanal' },
    { value: 'biweekly', label: 'Quinzenal' },
    { value: 'monthly', label: 'Mensal' },
    { value: 'quarterly', label: 'Trimestral' },
    { value: 'yearly', label: 'Anual' },
    { value: 'one_time', label: 'Única vez' },
  ];

  const statusOptions = [
    { value: 'active', label: 'Ativa' },
    { value: 'paid', label: 'Paga' },
    { value: 'defaulted', label: 'Inadimplente' },
    { value: 'settled', label: 'Quitada' },
    { value: 'in_collection', label: 'Em Cobrança' },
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
      error = 'Nome da dívida é obrigatório';
      return;
    }

    if (!creditorName.trim()) {
      error = 'Nome do credor é obrigatório';
      return;
    }

    const totalAmountNum = parseFloat(totalAmount);
    const currentBalanceNum = parseFloat(currentBalance);

    if (totalAmountNum < 0) {
      error = 'Valor total deve ser maior ou igual a zero';
      return;
    }

    if (currentBalanceNum < 0) {
      error = 'Saldo atual deve ser maior ou igual a zero';
      return;
    }

    if (currentBalanceNum > totalAmountNum) {
      error = 'Saldo atual não pode exceder o valor total';
      return;
    }

    if (interestRate) {
      const interestRateNum = parseFloat(interestRate);
      if (interestRateNum < 0 || interestRateNum > 100) {
        error = 'Taxa de juros deve ser entre 0 e 100';
        return;
      }
    }

    if (minimumPayment) {
      const minimumPaymentNum = parseFloat(minimumPayment);
      if (minimumPaymentNum < 0) {
        error = 'Pagamento mínimo deve ser maior ou igual a zero';
        return;
      }
    }

    try {
      loading = true;
      
      const formData: DebtCreate | DebtUpdate = {
        name: name.trim(),
        description: description.trim() || undefined,
        creditor_name: creditorName.trim(),
        debt_type: debtType,
        total_amount: totalAmountNum,
        current_balance: currentBalanceNum,
        interest_rate: interestRate ? parseFloat(interestRate) : undefined,
        due_date: dueDate || undefined,
        minimum_payment: minimumPayment ? parseFloat(minimumPayment) : undefined,
        payment_frequency: paymentFrequency || undefined,
        wallet_id: walletId || undefined,
        status: status,
        is_active: isActive,
      };

      await onSubmit(formData);
    } catch (err: any) {
      error = err.response?.data?.detail || err.message || 'Erro ao salvar dívida';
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
    const total = parseFloat(totalAmount) || 0;
    const balance = parseFloat(currentBalance) || 0;
    return Math.max(0, total - balance);
  });

  const progressPercentage = $derived.by(() => {
    const total = parseFloat(totalAmount) || 0;
    const balance = parseFloat(currentBalance) || 0;
    if (total === 0) return 0;
    return Math.round(((total - balance) / total) * 100);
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
        {isEditing ? 'Editar Dívida' : 'Nova Dívida'}
      </h2>

      {#if error}
        <div class="p-4 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg">
          <p class="text-sm text-dark-accent-red">{error}</p>
        </div>
      {/if}

      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <Input
          label="Nome da Dívida"
          bind:value={name}
          placeholder="Ex: Empréstimo Pessoal"
          required
        />

        <Input
          label="Nome do Credor"
          bind:value={creditorName}
          placeholder="Ex: Banco XYZ"
          required
        />

        <Select
          label="Tipo de Dívida"
          bind:value={debtType}
          options={debtTypeOptions}
          required
        />

        <Select
          label="Status"
          bind:value={status}
          options={statusOptions}
          required
        />

        <Input
          label="Valor Total"
          bind:value={totalAmount}
          type="number"
          step="0.01"
          min="0"
          placeholder="0.00"
          required
        />

        <Input
          label="Saldo Atual"
          bind:value={currentBalance}
          type="number"
          step="0.01"
          min="0"
          placeholder="0.00"
          required
        />

        <Input
          label="Taxa de Juros (%)"
          bind:value={interestRate}
          type="number"
          step="0.01"
          min="0"
          max="100"
          placeholder="0.00"
        />

        <Input
          label="Data de Vencimento"
          bind:value={dueDate}
          type="date"
        />

        <Input
          label="Pagamento Mínimo"
          bind:value={minimumPayment}
          type="number"
          step="0.01"
          min="0"
          placeholder="0.00"
        />

        <Select
          label="Frequência de Pagamento"
          bind:value={paymentFrequency}
          options={paymentFrequencyOptions}
          placeholder="Selecione..."
        />

        <Select
          label="Carteira (Opcional)"
          bind:value={walletId}
          options={walletOptions}
          placeholder="Nenhuma"
          disabled={loadingWallets}
        />

        <div class="flex items-center space-x-2">
          <input
            type="checkbox"
            id="is_active"
            bind:checked={isActive}
            class="w-4 h-4 text-dark-accent-blue bg-dark-bg-secondary border-dark-bg-tertiary rounded focus:ring-dark-accent-blue"
          />
          <label for="is_active" class="text-sm font-medium text-dark-text-secondary">
            Dívida Ativa
          </label>
        </div>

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

