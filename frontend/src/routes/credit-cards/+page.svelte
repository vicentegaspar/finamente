<!-- Credit Cards List Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Card, Button, Loading, Badge } from '$lib/components/ui';
  import { getCreditCards, deleteCreditCard } from '$lib/api/credit_cards';
  import { creditCardStore } from '$lib/stores';
  import type { CreditCard } from '../../types';

  let creditCards = $state<CreditCard[]>([]);
  let loading = $state(true);
  let error = $state('');

  $effect(() => {
    creditCardStore.subscribe((cards) => {
      creditCards = cards;
    });
  });

  onMount(async () => {
    try {
      loading = true;
      const cards = await getCreditCards();
      creditCardStore.set(cards);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao carregar cartões de crédito';
    } finally {
      loading = false;
    }
  });

  async function handleDelete(id: string) {
    if (!confirm('Tem certeza que deseja excluir este cartão?')) {
      return;
    }

    try {
      await deleteCreditCard(id);
      creditCardStore.remove(id);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao excluir cartão';
    }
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

  function calculateAvailableCredit(card: CreditCard) {
    return Math.max(0, card.credit_limit - card.current_balance);
  }

  function formatCurrency(value: number) {
    return new Intl.NumberFormat('pt-BR', {
      style: 'currency',
      currency: 'BRL',
    }).format(value);
  }
</script>

<div class="space-y-6">
  <div class="flex justify-between items-center">
    <div>
      <h1 class="text-3xl font-bold text-dark-text-primary mb-2">Cartões de Crédito</h1>
      <p class="text-dark-text-secondary">Gerencie seus cartões de crédito</p>
    </div>
    <Button variant="primary" onclick={() => window.location.href = '/credit-cards/new'}>
      + Novo Cartão
    </Button>
  </div>

  {#if loading}
    <div class="flex items-center justify-center py-12">
      <Loading size="lg" />
    </div>
  {:else if error}
    <Card>
      <p class="text-dark-accent-red">{error}</p>
    </Card>
  {:else if creditCards.length === 0}
    <Card>
      <div class="text-center py-12">
        <p class="text-dark-text-secondary mb-4">Nenhum cartão de crédito cadastrado</p>
        <Button variant="primary" onclick={() => window.location.href = '/credit-cards/new'}>
          Criar Primeiro Cartão
        </Button>
      </div>
    </Card>
  {:else}
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      {#each creditCards as card}
        <Card hover>
          <div class="space-y-4">
            <div class="flex justify-between items-start">
              <div>
                <h3 class="text-xl font-bold text-dark-text-primary">{card.name}</h3>
                <p class="text-sm text-dark-text-secondary">
                  •••• {card.last_four_digits}
                </p>
              </div>
              <Badge class={getBrandColor(card.brand)}>
                {card.brand.toUpperCase()}
              </Badge>
            </div>

            <div class="space-y-2">
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Limite:</span>
                <span class="font-medium text-dark-text-primary">
                  {formatCurrency(card.credit_limit)}
                </span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Saldo:</span>
                <span class="font-medium text-dark-text-primary">
                  {formatCurrency(card.current_balance)}
                </span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Disponível:</span>
                <span class="font-medium text-dark-accent-green">
                  {formatCurrency(calculateAvailableCredit(card))}
                </span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Vencimento:</span>
                <span class="font-medium text-dark-text-primary">
                  Dia {card.due_day}
                </span>
              </div>
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Validade:</span>
                <span class="font-medium text-dark-text-primary">
                  {card.expiration_month.toString().padStart(2, '0')}/{card.expiration_year}
                </span>
              </div>
            </div>

            <div class="flex items-center justify-between pt-4 border-t border-dark-bg-tertiary">
              {#if card.is_active}
                <Badge variant="success">Ativo</Badge>
              {:else}
                <Badge variant="default">Inativo</Badge>
              {/if}

              <div class="flex space-x-2">
                <Button
                  variant="ghost"
                  size="sm"
                  onclick={() => window.location.href = `/credit-cards/${card.id}`}
                >
                  Ver
                </Button>
                <Button
                  variant="danger"
                  size="sm"
                  onclick={() => handleDelete(card.id)}
                >
                  Excluir
                </Button>
              </div>
            </div>
          </div>
        </Card>
      {/each}
    </div>
  {/if}
</div>

