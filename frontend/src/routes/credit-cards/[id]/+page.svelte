<!-- Credit Card Detail Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Card, Button, Loading, Badge } from '$lib/components/ui';
  import CreditCardForm from '$lib/components/forms/CreditCardForm.svelte';
  import { getCreditCard, updateCreditCard, deleteCreditCard, getAvailableCredit } from '$lib/api/credit_cards';
  import { creditCardStore } from '$lib/stores';
  import type { CreditCard } from '../../../types';
  import type { CreditCardUpdate } from '../../../lib/api/credit_cards';

  interface Props {
    params: Promise<{ id: string }>;
  }

  let { params }: Props = $props();
  let id = $state<string>('');
  let creditCard = $state<CreditCard | null>(null);
  let availableCredit = $state<number | null>(null);
  let loading = $state(true);
  let editing = $state(false);
  let error = $state('');

  $effect(() => {
    params.then((p) => {
      id = p.id;
      loadCreditCard();
    });
  });

  async function loadCreditCard() {
    if (!id) return;
    
    try {
      loading = true;
      creditCard = await getCreditCard(id);
      
      try {
        const creditInfo = await getAvailableCredit(id);
        availableCredit = creditInfo.available_credit;
      } catch {
        // Se falhar, calcular manualmente
        if (creditCard) {
          availableCredit = Math.max(0, creditCard.credit_limit - creditCard.current_balance);
        }
      }
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao carregar cartão de crédito';
    } finally {
      loading = false;
    }
  }

  async function handleUpdate(data: CreditCardUpdate) {
    if (!id) return;
    
    try {
      const updated = await updateCreditCard(id, data);
      creditCardStore.update(updated);
      creditCard = updated;
      editing = false;
      
      // Recarregar crédito disponível
      try {
        const creditInfo = await getAvailableCredit(id);
        availableCredit = creditInfo.available_credit;
      } catch {
        if (creditCard) {
          availableCredit = Math.max(0, creditCard.credit_limit - creditCard.current_balance);
        }
      }
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao atualizar cartão';
      throw err;
    }
  }

  async function handleDelete() {
    if (!id || !confirm('Tem certeza que deseja excluir este cartão?')) {
      return;
    }

    try {
      await deleteCreditCard(id);
      creditCardStore.remove(id);
      window.location.href = '/credit-cards';
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao excluir cartão';
    }
  }

  function formatCurrency(value: number) {
    return new Intl.NumberFormat('pt-BR', {
      style: 'currency',
      currency: 'BRL',
    }).format(value);
  }

  function getBrandColor(brand: string) {
    const colors: Record<string, string> = {
      visa: 'bg-blue-500',
      mastercard: 'bg-red-500',
      amex: 'bg-green-500',
      elo: 'bg-purple-500',
      hipercard: 'bg-orange-500',
      diners: 'bg-yellow-500',
      discover: 'bg-indigo-500',
      jcb: 'bg-pink-500',
      other: 'bg-gray-500',
    };
    return colors[brand] || colors.other;
  }
</script>

{#if loading}
  <div class="flex items-center justify-center py-12">
    <Loading size="lg" />
  </div>
{:else if error && !creditCard}
  <Card>
    <p class="text-dark-accent-red">{error}</p>
  </Card>
{:else if creditCard}
  {#if editing}
    <CreditCardForm
      creditCard={creditCard}
      onSubmit={handleUpdate}
      onCancel={() => editing = false}
    />
  {:else}
    <div class="space-y-6">
      <div class="flex justify-between items-center">
        <div>
          <h1 class="text-3xl font-bold text-dark-text-primary mb-2">{creditCard.name}</h1>
          <p class="text-dark-text-secondary">Detalhes do cartão de crédito</p>
        </div>
        <div class="flex space-x-2">
          <Button variant="secondary" onclick={() => editing = true}>
            Editar
          </Button>
          <Button variant="danger" onclick={handleDelete}>
            Excluir
          </Button>
        </div>
      </div>

      {#if error}
        <Card>
          <p class="text-dark-accent-red">{error}</p>
        </Card>
      {/if}

      <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
        <Card>
          <h2 class="text-xl font-bold text-dark-text-primary mb-4">Informações do Cartão</h2>
          <div class="space-y-3">
            <div>
              <p class="text-sm text-dark-text-secondary">Bandeira</p>
              <Badge class={getBrandColor(creditCard.brand)}>
                {creditCard.brand.toUpperCase()}
              </Badge>
            </div>
            <div>
              <p class="text-sm text-dark-text-secondary">Número</p>
              <p class="text-lg font-medium text-dark-text-primary">
                •••• {creditCard.last_four_digits}
              </p>
            </div>
            <div>
              <p class="text-sm text-dark-text-secondary">Validade</p>
              <p class="text-lg font-medium text-dark-text-primary">
                {creditCard.expiration_month.toString().padStart(2, '0')}/{creditCard.expiration_year}
              </p>
            </div>
            <div>
              <p class="text-sm text-dark-text-secondary">Status</p>
              {#if creditCard.is_active}
                <Badge variant="success">Ativo</Badge>
              {:else}
                <Badge variant="default">Inativo</Badge>
              {/if}
            </div>
          </div>
        </Card>

        <Card>
          <h2 class="text-xl font-bold text-dark-text-primary mb-4">Limites e Saldo</h2>
          <div class="space-y-3">
            <div class="flex justify-between">
              <span class="text-sm text-dark-text-secondary">Limite de Crédito</span>
              <span class="text-lg font-bold text-dark-text-primary">
                {formatCurrency(creditCard.credit_limit)}
              </span>
            </div>
            <div class="flex justify-between">
              <span class="text-sm text-dark-text-secondary">Saldo Atual</span>
              <span class="text-lg font-bold text-dark-text-primary">
                {formatCurrency(creditCard.current_balance)}
              </span>
            </div>
            <div class="pt-3 border-t border-dark-bg-tertiary">
              <div class="flex justify-between">
                <span class="text-sm text-dark-text-secondary">Crédito Disponível</span>
                <span class="text-lg font-bold text-dark-accent-green">
                  {availableCredit !== null ? formatCurrency(availableCredit) : 'Carregando...'}
                </span>
              </div>
            </div>
            <div class="flex justify-between">
              <span class="text-sm text-dark-text-secondary">Dia de Vencimento</span>
              <span class="text-lg font-medium text-dark-text-primary">
                Dia {creditCard.due_day}
              </span>
            </div>
          </div>
        </Card>
      </div>

      <Card>
        <h2 class="text-xl font-bold text-dark-text-primary mb-4">Informações Adicionais</h2>
        <div class="grid grid-cols-2 gap-4 text-sm">
          <div>
            <p class="text-dark-text-secondary">Criado em</p>
            <p class="text-dark-text-primary">
              {new Date(creditCard.created_at).toLocaleDateString('pt-BR')}
            </p>
          </div>
          <div>
            <p class="text-dark-text-secondary">Atualizado em</p>
            <p class="text-dark-text-primary">
              {new Date(creditCard.updated_at).toLocaleDateString('pt-BR')}
            </p>
          </div>
        </div>
      </Card>
    </div>
  {/if}
{/if}

