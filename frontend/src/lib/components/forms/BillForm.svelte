<!-- Bill Form Component -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Button, Input, Select, Card } from '$lib/components/ui';
  import { apiClient } from '$lib/api/client';
  import type { Bill, Wallet, Category } from '../../types';
  import type { BillCreate, BillUpdate } from '../../api/bills';

  interface Props {
    bill?: Bill;
    onSubmit: (data: BillCreate | BillUpdate) => Promise<void>;
    onCancel?: () => void;
  }

  let {
    bill,
    onSubmit,
    onCancel,
  }: Props = $props();

  const isEditing = !!bill;

  // Form state
  let name = $state(bill?.name || '');
  let description = $state(bill?.description || '');
  let billType = $state<(BillCreate | BillUpdate)['bill_type']>(bill?.bill_type || 'other');
  let amount = $state(bill?.amount?.toString() || '0');
  let paidAmount = $state(bill?.paid_amount?.toString() || '0');
  let dueDate = $state(bill?.due_date ? bill.due_date.split('T')[0] : '');
  let reminderDate = $state(bill?.reminder_date ? bill.reminder_date.split('T')[0] : '');
  let isRecurring = $state(bill?.is_recurring ?? false);
  let recurrenceFrequency = $state<(BillCreate | BillUpdate)['recurrence_frequency'] | ''>(bill?.recurrence_frequency || '');
  let walletId = $state(bill?.wallet_id || '');
  let categoryId = $state(bill?.category_id || '');
  let status = $state<(BillCreate | BillUpdate)['status']>(bill?.status || 'pending');
  let isActive = $state(bill?.is_active ?? true);

  // Data for dropdowns
  let wallets = $state<Wallet[]>([]);
  let categories = $state<Category[]>([]);
  let loadingWallets = $state(false);
  let loadingCategories = $state(false);

  let loading = $state(false);
  let error = $state('');

  const billTypeOptions = [
    { value: 'utility', label: 'Utilidade (Luz, Água, etc.)' },
    { value: 'rent', label: 'Aluguel' },
    { value: 'subscription', label: 'Assinatura' },
    { value: 'insurance', label: 'Seguro' },
    { value: 'tax', label: 'Imposto' },
    { value: 'medical', label: 'Médico' },
    { value: 'education', label: 'Educação' },
    { value: 'other', label: 'Outro' },
  ];

  const recurrenceFrequencyOptions = [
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
      error = 'Nome da conta é obrigatório';
      return;
    }

    const amountNum = parseFloat(amount);
    const paidAmountNum = parseFloat(paidAmount);

    if (amountNum <= 0) {
      error = 'Valor deve ser maior que zero';
      return;
    }

    if (paidAmountNum < 0) {
      error = 'Valor pago deve ser maior ou igual a zero';
      return;
    }

    if (paidAmountNum > amountNum) {
      error = 'Valor pago não pode exceder o valor total';
      return;
    }

    if (!dueDate) {
      error = 'Data de vencimento é obrigatória';
      return;
    }

    if (isRecurring && !recurrenceFrequency) {
      error = 'Frequência é obrigatória para contas recorrentes';
      return;
    }

    try {
      loading = true;
      
      const formData: BillCreate | BillUpdate = {
        name: name.trim(),
        description: description.trim() || undefined,
        bill_type: billType,
        amount: amountNum,
        paid_amount: paidAmountNum,
        due_date: dueDate,
        reminder_date: reminderDate || undefined,
        is_recurring: isRecurring,
        recurrence_frequency: isRecurring ? (recurrenceFrequency as any) : undefined,
        wallet_id: walletId || undefined,
        category_id: categoryId || undefined,
        status: status,
        is_active: isActive,
      };

      await onSubmit(formData);
    } catch (err: any) {
      error = err.response?.data?.detail || err.message || 'Erro ao salvar conta';
    } finally {
      loading = false;
    }
  }
</script>

<Card>
  <div class="space-y-4">
    <h2 class="text-2xl font-bold mb-4">
      {isEditing ? 'Editar Conta' : 'Nova Conta'}
    </h2>

    {#if error}
      <div class="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded">
        {error}
      </div>
    {/if}

    <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
      <!-- Nome -->
      <div class="md:col-span-2">
        <label for="name" class="block text-sm font-medium mb-1">
          Nome <span class="text-red-500">*</span>
        </label>
        <Input
          id="name"
          bind:value={name}
          placeholder="Ex: Conta de Luz"
          required
        />
      </div>

      <!-- Descrição -->
      <div class="md:col-span-2">
        <label for="description" class="block text-sm font-medium mb-1">
          Descrição
        </label>
        <textarea
          id="description"
          bind:value={description}
          class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
          rows="3"
          placeholder="Descrição opcional da conta"
        />
      </div>

      <!-- Tipo de Conta -->
      <div>
        <label for="billType" class="block text-sm font-medium mb-1">
          Tipo de Conta
        </label>
        <Select
          id="billType"
          options={billTypeOptions}
          bind:selected={billType}
        />
      </div>

      <!-- Valor -->
      <div>
        <label for="amount" class="block text-sm font-medium mb-1">
          Valor <span class="text-red-500">*</span>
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

      <!-- Valor Pago -->
      <div>
        <label for="paidAmount" class="block text-sm font-medium mb-1">
          Valor Pago
        </label>
        <Input
          id="paidAmount"
          type="number"
          step="0.01"
          min="0"
          bind:value={paidAmount}
          placeholder="0.00"
        />
      </div>

      <!-- Data de Vencimento -->
      <div>
        <label for="dueDate" class="block text-sm font-medium mb-1">
          Data de Vencimento <span class="text-red-500">*</span>
        </label>
        <Input
          id="dueDate"
          type="date"
          bind:value={dueDate}
          required
        />
      </div>

      <!-- Data de Lembrete -->
      <div>
        <label for="reminderDate" class="block text-sm font-medium mb-1">
          Data de Lembrete
        </label>
        <Input
          id="reminderDate"
          type="date"
          bind:value={reminderDate}
        />
      </div>

      <!-- Carteira -->
      <div>
        <label for="walletId" class="block text-sm font-medium mb-1">
          Carteira
        </label>
        <Select
          id="walletId"
          options={walletOptions}
          bind:selected={walletId}
          disabled={loadingWallets}
        />
      </div>

      <!-- Categoria -->
      <div>
        <label for="categoryId" class="block text-sm font-medium mb-1">
          Categoria
        </label>
        <Select
          id="categoryId"
          options={categoryOptions}
          bind:selected={categoryId}
          disabled={loadingCategories}
        />
      </div>

      <!-- Status -->
      <div>
        <label for="status" class="block text-sm font-medium mb-1">
          Status
        </label>
        <Select
          id="status"
          options={statusOptions}
          bind:selected={status}
        />
      </div>

      <!-- Ativo -->
      <div class="flex items-center">
        <input
          id="isActive"
          type="checkbox"
          bind:checked={isActive}
          class="w-4 h-4 text-blue-600 border-gray-300 rounded focus:ring-blue-500"
        />
        <label for="isActive" class="ml-2 text-sm font-medium">
          Conta Ativa
        </label>
      </div>

      <!-- Recorrente -->
      <div class="md:col-span-2">
        <div class="flex items-center mb-2">
          <input
            id="isRecurring"
            type="checkbox"
            bind:checked={isRecurring}
            class="w-4 h-4 text-blue-600 border-gray-300 rounded focus:ring-blue-500"
          />
          <label for="isRecurring" class="ml-2 text-sm font-medium">
            Conta Recorrente
          </label>
        </div>
        {#if isRecurring}
          <div class="ml-6">
            <label for="recurrenceFrequency" class="block text-sm font-medium mb-1">
              Frequência <span class="text-red-500">*</span>
            </label>
            <Select
              id="recurrenceFrequency"
              options={recurrenceFrequencyOptions}
              bind:selected={recurrenceFrequency}
            />
          </div>
        {/if}
      </div>
    </div>

    <div class="flex justify-end gap-2 pt-4">
      {#if onCancel}
        <Button variant="secondary" onclick={onCancel} disabled={loading}>
          Cancelar
        </Button>
      {/if}
      <Button onclick={handleSubmit} disabled={loading}>
        {loading ? 'Salvando...' : isEditing ? 'Atualizar' : 'Criar'}
      </Button>
    </div>
  </div>
</Card>

