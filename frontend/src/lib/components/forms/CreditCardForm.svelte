<!-- Credit Card Form Component -->
<script lang="ts">
  import { Button, Input, Select, Card } from '$lib/components/ui';
  import type { CreditCard } from '../../types';
  import type { CreditCardCreate, CreditCardUpdate } from '../../api/credit_cards';

  interface Props {
    creditCard?: CreditCard;
    onSubmit: (data: CreditCardCreate | CreditCardUpdate) => Promise<void>;
    onCancel?: () => void;
  }

  let {
    creditCard,
    onSubmit,
    onCancel,
  }: Props = $props();

  const isEditing = !!creditCard;

  // Form state
  let name = $state(creditCard?.name || '');
  let brand = $state<(CreditCardCreate | CreditCardUpdate)['brand']>(creditCard?.brand || 'visa');
  let lastFourDigits = $state(creditCard?.last_four_digits || '');
  let expirationMonth = $state(creditCard?.expiration_month || new Date().getMonth() + 1);
  let expirationYear = $state(creditCard?.expiration_year || new Date().getFullYear());
  let creditLimit = $state(creditCard?.credit_limit?.toString() || '0');
  let currentBalance = $state(creditCard?.current_balance?.toString() || '0');
  let dueDay = $state(creditCard?.due_day?.toString() || '15');
  let isActive = $state(creditCard?.is_active ?? true);

  let loading = $state(false);
  let error = $state('');

  const brandOptions = [
    { value: 'visa', label: 'Visa' },
    { value: 'mastercard', label: 'Mastercard' },
    { value: 'amex', label: 'American Express' },
    { value: 'elo', label: 'Elo' },
    { value: 'hipercard', label: 'Hipercard' },
    { value: 'diners', label: 'Diners Club' },
    { value: 'discover', label: 'Discover' },
    { value: 'jcb', label: 'JCB' },
    { value: 'other', label: 'Outro' },
  ];

  const monthOptions = Array.from({ length: 12 }, (_, i) => ({
    value: (i + 1).toString(),
    label: (i + 1).toString().padStart(2, '0'),
  }));

  const currentYear = new Date().getFullYear();
  const yearOptions = Array.from({ length: 15 }, (_, i) => ({
    value: (currentYear + i).toString(),
    label: (currentYear + i).toString(),
  }));

  const dayOptions = Array.from({ length: 31 }, (_, i) => ({
    value: (i + 1).toString(),
    label: (i + 1).toString(),
  }));

  async function handleSubmit() {
    error = '';
    
    // Validation
    if (!name.trim()) {
      error = 'Nome do cartão é obrigatório';
      return;
    }

    if (!lastFourDigits || lastFourDigits.length !== 4 || !/^\d{4}$/.test(lastFourDigits)) {
      error = 'Últimos 4 dígitos devem ser um número de 4 dígitos';
      return;
    }

    const creditLimitNum = parseFloat(creditLimit);
    const currentBalanceNum = parseFloat(currentBalance);
    const dueDayNum = parseInt(dueDay);

    if (creditLimitNum < 0) {
      error = 'Limite de crédito deve ser maior ou igual a zero';
      return;
    }

    if (currentBalanceNum < 0) {
      error = 'Saldo atual deve ser maior ou igual a zero';
      return;
    }

    if (currentBalanceNum > creditLimitNum) {
      error = 'Saldo atual não pode exceder o limite de crédito';
      return;
    }

    if (dueDayNum < 1 || dueDayNum > 31) {
      error = 'Dia de vencimento deve ser entre 1 e 31';
      return;
    }

    try {
      loading = true;
      
      const formData = {
        name: name.trim(),
        brand,
        last_four_digits: lastFourDigits,
        expiration_month: parseInt(expirationMonth.toString()),
        expiration_year: parseInt(expirationYear.toString()),
        credit_limit: creditLimitNum,
        current_balance: currentBalanceNum,
        due_day: dueDayNum,
        is_active: isActive,
      };

      await onSubmit(formData);
    } catch (err: any) {
      error = err.response?.data?.detail || err.message || 'Erro ao salvar cartão';
    } finally {
      loading = false;
    }
  }

  function handleCancel() {
    if (onCancel) {
      onCancel();
    }
  }

  const availableCredit = $derived.by(() => {
    const limit = parseFloat(creditLimit) || 0;
    const balance = parseFloat(currentBalance) || 0;
    return Math.max(0, limit - balance);
  });
</script>

<Card>
  <form onsubmit={(e) => { e.preventDefault(); handleSubmit(); }}>
    <div class="space-y-4">
      <h2 class="text-2xl font-bold text-dark-text-primary mb-4">
        {isEditing ? 'Editar Cartão de Crédito' : 'Novo Cartão de Crédito'}
      </h2>

      {#if error}
        <div class="p-4 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg">
          <p class="text-sm text-dark-accent-red">{error}</p>
        </div>
      {/if}

      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <Input
          label="Nome do Cartão"
          bind:value={name}
          placeholder="Ex: Cartão Principal"
          required
        />

        <Select
          label="Bandeira"
          bind:value={brand}
          options={brandOptions}
          required
        />

        <Input
          label="Últimos 4 Dígitos"
          bind:value={lastFourDigits}
          placeholder="1234"
          type="text"
          maxlength="4"
          required
        />

        <div class="grid grid-cols-2 gap-4">
          <Select
            label="Mês de Vencimento"
            bind:value={expirationMonth}
            options={monthOptions}
            required
          />

          <Select
            label="Ano de Vencimento"
            bind:value={expirationYear}
            options={yearOptions}
            required
          />
        </div>

        <Input
          label="Limite de Crédito"
          bind:value={creditLimit}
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
          label="Dia de Vencimento"
          bind:value={dueDay}
          type="number"
          min="1"
          max="31"
          placeholder="15"
          required
        />

        <div class="flex items-center space-x-2">
          <input
            type="checkbox"
            id="is_active"
            bind:checked={isActive}
            class="w-4 h-4 text-dark-accent-blue bg-dark-bg-secondary border-dark-bg-tertiary rounded focus:ring-dark-accent-blue"
          />
          <label for="is_active" class="text-sm font-medium text-dark-text-secondary">
            Cartão Ativo
          </label>
        </div>
      </div>

      <div class="p-4 bg-dark-bg-tertiary rounded-lg">
        <div class="flex justify-between items-center">
          <span class="text-sm text-dark-text-secondary">Crédito Disponível:</span>
          <span class="text-lg font-bold text-dark-accent-green">
            R$ {availableCredit.toFixed(2)}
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

