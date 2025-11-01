<!-- Loan Form Component -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Button, Input, Select, Card } from '$lib/components/ui';
  import { apiClient } from '$lib/api/client';
  import type { Loan } from '../../types';
  import type { LoanCreate, LoanUpdate } from '../../api/loans';
  import type { Wallet } from '../../types';

  interface Props {
    loan?: Loan;
    onSubmit: (data: LoanCreate | LoanUpdate) => Promise<void>;
    onCancel?: () => void;
  }

  let {
    loan,
    onSubmit,
    onCancel,
  }: Props = $props();

  const isEditing = !!loan;

  // Form state
  let name = $state(loan?.name || '');
  let description = $state(loan?.description || '');
  let direction = $state<(LoanCreate | LoanUpdate)['direction']>(loan?.direction || 'given');
  let loanType = $state<(LoanCreate | LoanUpdate)['loan_type']>(loan?.loan_type || 'personal');
  let borrowerName = $state(loan?.borrower_name || '');
  let lenderName = $state(loan?.lender_name || '');
  let totalAmount = $state(loan?.total_amount?.toString() || '0');
  let currentBalance = $state(loan?.current_balance?.toString() || '0');
  let interestRate = $state(loan?.interest_rate?.toString() || '');
  let loanDate = $state(loan?.loan_date ? loan.loan_date.split('T')[0] : '');
  let dueDate = $state(loan?.due_date ? loan.due_date.split('T')[0] : '');
  let minimumPayment = $state(loan?.minimum_payment?.toString() || '');
  let paymentFrequency = $state<(LoanCreate | LoanUpdate)['payment_frequency'] | ''>(loan?.payment_frequency || '');
  let walletId = $state(loan?.wallet_id || '');
  let status = $state<(LoanCreate | LoanUpdate)['status']>(loan?.status || 'active');
  let isActive = $state(loan?.is_active ?? true);

  // Wallets for dropdown
  let wallets = $state<Wallet[]>([]);
  let loadingWallets = $state(false);

  let loading = $state(false);
  let error = $state('');

  const directionOptions = [
    { value: 'given', label: 'Emprestei (GIVEN)' },
    { value: 'received', label: 'Recebi (RECEIVED)' },
  ];

  const loanTypeOptions = [
    { value: 'personal', label: 'Pessoal' },
    { value: 'business', label: 'Negócios' },
    { value: 'family', label: 'Família' },
    { value: 'friend', label: 'Amigo' },
    { value: 'bank', label: 'Banco' },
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
    { value: 'active', label: 'Ativo' },
    { value: 'paid', label: 'Pago' },
    { value: 'defaulted', label: 'Inadimplente' },
    { value: 'settled', label: 'Quitado' },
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
      error = 'Nome do empréstimo é obrigatório';
      return;
    }

    if (direction === 'given' && !borrowerName.trim()) {
      error = 'Nome do devedor é obrigatório para empréstimos dados';
      return;
    }

    if (direction === 'received' && !lenderName.trim()) {
      error = 'Nome do credor é obrigatório para empréstimos recebidos';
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
      
      const formData: LoanCreate | LoanUpdate = {
        name: name.trim(),
        description: description.trim() || undefined,
        direction: direction,
        loan_type: loanType,
        borrower_name: direction === 'given' ? borrowerName.trim() : undefined,
        lender_name: direction === 'received' ? lenderName.trim() : undefined,
        total_amount: totalAmountNum,
        current_balance: currentBalanceNum,
        interest_rate: interestRate ? parseFloat(interestRate) : undefined,
        loan_date: loanDate || undefined,
        due_date: dueDate || undefined,
        minimum_payment: minimumPayment ? parseFloat(minimumPayment) : undefined,
        payment_frequency: paymentFrequency || undefined,
        wallet_id: walletId || undefined,
        status: status,
        is_active: isActive,
      };

      await onSubmit(formData);
    } catch (err: any) {
      error = err.response?.data?.detail || err.message || 'Erro ao salvar empréstimo';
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
        {isEditing ? 'Editar Empréstimo' : 'Novo Empréstimo'}
      </h2>

      {#if error}
        <div class="p-4 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg">
          <p class="text-sm text-dark-accent-red">{error}</p>
        </div>
      {/if}

      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <Input
          label="Nome do Empréstimo"
          bind:value={name}
          placeholder="Ex: Empréstimo para João"
          required
        />

        <Select
          label="Direção"
          bind:value={direction}
          options={directionOptions}
          required
        />

        {#if direction === 'given'}
          <Input
            label="Nome do Devedor"
            bind:value={borrowerName}
            placeholder="Ex: João Silva"
            required
          />
        {:else}
          <Input
            label="Nome do Credor"
            bind:value={lenderName}
            placeholder="Ex: Maria Santos"
            required
          />
        {/if}

        <Select
          label="Tipo de Empréstimo"
          bind:value={loanType}
          options={loanTypeOptions}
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
          label="Data do Empréstimo"
          bind:value={loanDate}
          type="date"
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
            Empréstimo Ativo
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

