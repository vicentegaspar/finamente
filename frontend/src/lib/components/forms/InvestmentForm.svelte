<!-- Investment Form Component -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Button, Input, Select, Card } from '$lib/components/ui';
  import { apiClient } from '$lib/api/client';
  import type { Investment } from '../../../types';
  import type { InvestmentCreate, InvestmentUpdate } from '../../api/investments';
  import type { Wallet } from '../../../types';

  interface Props {
    investment?: Investment;
    onSubmit: (data: InvestmentCreate | InvestmentUpdate) => Promise<void>;
    onCancel?: () => void;
  }

  let {
    investment,
    onSubmit,
    onCancel,
  }: Props = $props();

  const isEditing = !!investment;

  // Form state
  let name = $state(investment?.name || '');
  let symbol = $state(investment?.symbol || '');
  let investmentType = $state<(InvestmentCreate | InvestmentUpdate)['investment_type']>(
    investment?.investment_type || 'stocks'
  );
  let purchaseDate = $state(
    investment?.purchase_date ? investment.purchase_date.split('T')[0] : ''
  );
  let purchasePrice = $state(investment?.purchase_price?.toString() || '0');
  let quantity = $state(investment?.quantity?.toString() || '0');
  let currentPrice = $state(investment?.current_price?.toString() || '');
  let currency = $state(investment?.currency || 'BRL');
  let brokerPlatform = $state(investment?.broker_platform || '');
  let status = $state<(InvestmentCreate | InvestmentUpdate)['status']>(
    investment?.status || 'active'
  );
  let notes = $state(investment?.notes || '');
  let dividendYield = $state(investment?.dividend_yield?.toString() || '');
  let walletId = $state(investment?.wallet_id || '');

  // Wallets for dropdown
  let wallets = $state<Wallet[]>([]);
  let loadingWallets = $state(false);

  let loading = $state(false);
  let error = $state('');

  const investmentTypeOptions = [
    { value: 'stocks', label: 'Ações' },
    { value: 'fixed_income', label: 'Renda Fixa' },
    { value: 'real_estate', label: 'Imóveis' },
    { value: 'cryptocurrency', label: 'Criptomoedas' },
  ];

  const statusOptions = [
    { value: 'active', label: 'Ativo' },
    { value: 'sold', label: 'Vendido' },
    { value: 'matured', label: 'Vencido' },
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
      error = 'Nome do investimento é obrigatório';
      return;
    }

    const purchasePriceNum = parseFloat(purchasePrice);
    const quantityNum = parseFloat(quantity);

    if (purchasePriceNum <= 0) {
      error = 'Preço de compra deve ser maior que zero';
      return;
    }

    if (quantityNum <= 0) {
      error = 'Quantidade deve ser maior que zero';
      return;
    }

    if (!purchaseDate) {
      error = 'Data de compra é obrigatória';
      return;
    }

    try {
      loading = true;

      const formData: InvestmentCreate | InvestmentUpdate = {
        name: name.trim(),
        symbol: symbol.trim() || undefined,
        investment_type: investmentType,
        purchase_date: purchaseDate,
        purchase_price: purchasePriceNum,
        quantity: quantityNum,
        current_price: currentPrice ? parseFloat(currentPrice) : undefined,
        currency: currency,
        broker_platform: brokerPlatform.trim() || undefined,
        status: status,
        notes: notes.trim() || undefined,
        dividend_yield: dividendYield ? parseFloat(dividendYield) : undefined,
        wallet_id: walletId || undefined,
      };

      await onSubmit(formData);
    } catch (err: any) {
      error = err.response?.data?.detail || err.message || 'Erro ao salvar investimento';
    } finally {
      loading = false;
    }
  }

  function handleCancel() {
    if (onCancel) {
      onCancel();
    }
  }

  const totalPurchaseValue = $derived.by(() => {
    const price = parseFloat(purchasePrice) || 0;
    const qty = parseFloat(quantity) || 0;
    return price * qty;
  });

  const currentValue = $derived.by(() => {
    const price = parseFloat(currentPrice) || 0;
    const qty = parseFloat(quantity) || 0;
    return price * qty;
  });

  const totalReturn = $derived.by(() => {
    return currentValue - totalPurchaseValue;
  });

  const returnPercentage = $derived.by(() => {
    if (totalPurchaseValue === 0) return 0;
    return ((totalReturn / totalPurchaseValue) * 100).toFixed(2);
  });

  function formatCurrency(value: number) {
    return new Intl.NumberFormat('pt-BR', {
      style: 'currency',
      currency: currency || 'BRL',
    }).format(value);
  }
</script>

<Card>
  <form onsubmit={(e) => { e.preventDefault(); handleSubmit(); }}>
    <div class="space-y-4">
      <h2 class="text-2xl font-bold text-dark-text-primary mb-4">
        {isEditing ? 'Editar Investimento' : 'Novo Investimento'}
      </h2>

      {#if error}
        <div class="p-4 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg">
          <p class="text-sm text-dark-accent-red">{error}</p>
        </div>
      {/if}

      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <Input
          label="Nome do Investimento"
          bind:value={name}
          placeholder="Ex: PETR4, Tesouro IPCA+"
          required
        />

        <Input
          label="Símbolo/Ticker (Opcional)"
          bind:value={symbol}
          placeholder="Ex: PETR4, BTC"
        />

        <Select
          label="Tipo de Investimento"
          bind:value={investmentType}
          options={investmentTypeOptions}
          required
        />

        <Input
          label="Data de Compra"
          bind:value={purchaseDate}
          type="date"
          required
        />

        <Input
          label="Preço de Compra"
          bind:value={purchasePrice}
          type="number"
          step="0.000001"
          min="0.000001"
          placeholder="0.00"
          required
        />

        <Input
          label="Quantidade"
          bind:value={quantity}
          type="number"
          step="0.000001"
          min="0.000001"
          placeholder="0.00"
          required
        />

        <Input
          label="Preço Atual (Opcional)"
          bind:value={currentPrice}
          type="number"
          step="0.000001"
          min="0"
          placeholder="0.00"
        />

        <Input
          label="Moeda"
          bind:value={currency}
          placeholder="BRL"
          required
        />

        <Input
          label="Corretora/Plataforma (Opcional)"
          bind:value={brokerPlatform}
          placeholder="Ex: XP Investimentos, Binance"
        />

        <Select
          label="Status"
          bind:value={status}
          options={statusOptions}
          required
        />

        <Input
          label="Dividend Yield % (Opcional)"
          bind:value={dividendYield}
          type="number"
          step="0.01"
          min="0"
          max="100"
          placeholder="0.00"
        />

        <Select
          label="Carteira (Opcional)"
          bind:value={walletId}
          options={walletOptions}
        />
      </div>

      <Input
        label="Notas (Opcional)"
        bind:value={notes}
        placeholder="Anotações sobre o investimento..."
        multiline
      />

      {#if purchasePrice && quantity && currentPrice}
        <div class="p-4 bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800 rounded-lg space-y-2">
          <h3 class="text-sm font-bold text-dark-text-primary">Performance Calculada</h3>
          <div class="grid grid-cols-2 gap-4 text-sm">
            <div>
              <span class="text-dark-text-secondary">Valor de Compra:</span>
              <span class="font-medium text-dark-text-primary ml-2">
                {formatCurrency(totalPurchaseValue)}
              </span>
            </div>
            <div>
              <span class="text-dark-text-secondary">Valor Atual:</span>
              <span class="font-medium text-dark-text-primary ml-2">
                {formatCurrency(currentValue)}
              </span>
            </div>
            <div>
              <span class="text-dark-text-secondary">Retorno Total:</span>
              <span
                class="font-medium ml-2"
                class:text-dark-accent-green={totalReturn >= 0}
                class:text-dark-accent-red={totalReturn < 0}
              >
                {formatCurrency(totalReturn)}
              </span>
            </div>
            <div>
              <span class="text-dark-text-secondary">Retorno %:</span>
              <span
                class="font-medium ml-2"
                class:text-dark-accent-green={parseFloat(returnPercentage) >= 0}
                class:text-dark-accent-red={parseFloat(returnPercentage) < 0}
              >
                {returnPercentage}%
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
          {loading ? 'Salvando...' : isEditing ? 'Atualizar' : 'Criar Investimento'}
        </Button>
      </div>
    </div>
  </form>
</Card>

