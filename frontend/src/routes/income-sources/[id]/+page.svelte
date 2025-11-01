<!-- Income Source Detail Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Card, Button, Loading, Badge, Input, Select, Checkbox } from '$lib/components/ui';
  import { getIncomeSource, updateIncomeSource, deleteIncomeSource } from '$lib/api/income_sources';
  import { incomeSourceStore } from '$lib/stores';
  import type { IncomeSource } from '../../../types';
  import type { IncomeSourceUpdate } from '../../../lib/api/income_sources';

  interface Props {
    params: Promise<{ id: string }>;
  }

  let { params }: Props = $props();
  let id = $state<string>('');
  let source = $state<IncomeSource | null>(null);
  let loading = $state(true);
  let editing = $state(false);
  let error = $state('');
  let formData = $state<IncomeSourceUpdate>({});

  $effect(() => {
    params.then((p) => {
      id = p.id;
      loadSource();
    });
  });

  async function loadSource() {
    if (!id) return;
    
    try {
      loading = true;
      source = await getIncomeSource(id);
      if (source) {
        formData = {
          name: source.name,
          description: source.description,
          income_type: source.income_type,
          expected_monthly_amount: source.expected_monthly_amount,
          payment_frequency: source.payment_frequency,
          status: source.status,
          start_date: source.start_date,
          end_date: source.end_date,
          is_active: source.is_active,
          is_taxable: source.is_taxable,
        };
      }
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao carregar fonte de renda';
    } finally {
      loading = false;
    }
  }

  async function handleUpdate(e: Event) {
    e.preventDefault();
    if (!id) return;
    
    try {
      const updated = await updateIncomeSource(id, formData);
      incomeSourceStore.update(updated);
      source = updated;
      editing = false;
      error = '';
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao atualizar fonte de renda';
      throw err;
    }
  }

  async function handleDelete() {
    if (!id || !confirm('Tem certeza que deseja excluir esta fonte de renda?')) {
      return;
    }

    try {
      await deleteIncomeSource(id);
      incomeSourceStore.remove(id);
      window.location.href = '/income-sources';
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao excluir fonte de renda';
    }
  }

  function getTypeLabel(type: string) {
    const labels: Record<string, string> = {
      salary: 'Salário',
      freelance: 'Freelance',
      business: 'Negócio',
      investment: 'Investimento',
      rental: 'Aluguel',
      pension: 'Pensão',
      other: 'Outro',
    };
    return labels[type] || type;
  }

  function getStatusLabel(status: string) {
    const labels: Record<string, string> = {
      active: 'Ativa',
      inactive: 'Inativa',
      on_hold: 'Em espera',
    };
    return labels[status] || status;
  }

  function getStatusColor(status: string) {
    const colors: Record<string, string> = {
      active: 'bg-green-500',
      inactive: 'bg-gray-500',
      on_hold: 'bg-yellow-500',
    };
    return colors[status] || 'bg-gray-500';
  }

  function getFrequencyLabel(frequency: string) {
    const labels: Record<string, string> = {
      daily: 'Diário',
      weekly: 'Semanal',
      biweekly: 'Quinzenal',
      monthly: 'Mensal',
      quarterly: 'Trimestral',
      yearly: 'Anual',
      irregular: 'Irregular',
    };
    return labels[frequency] || frequency;
  }

  function formatCurrency(value: number) {
    return new Intl.NumberFormat('pt-BR', {
      style: 'currency',
      currency: 'BRL',
    }).format(value);
  }

  function formatDate(dateString?: string) {
    if (!dateString) return '-';
    return new Date(dateString).toLocaleDateString('pt-BR');
  }
</script>

{#if loading}
  <div class="flex items-center justify-center py-12">
    <Loading size="lg" />
  </div>
{:else if error && !source}
  <Card>
    <p class="text-dark-accent-red">{error}</p>
  </Card>
{:else if source}
  {#if editing}
    <div class="space-y-6">
      <div>
        <h1 class="text-3xl font-bold text-dark-text-primary mb-2">Editar Fonte de Renda</h1>
        <p class="text-dark-text-secondary">Atualize as informações da fonte de renda</p>
      </div>

      <form onsubmit={handleUpdate}>
        <Card>
          <div class="space-y-4">
            {#if error}
              <div class="p-4 bg-dark-accent-red/10 border border-dark-accent-red rounded-md">
                <p class="text-dark-accent-red">{error}</p>
              </div>
            {/if}

            <Input
              label="Nome *"
              type="text"
              bind:value={formData.name}
              required
            />

            <Input
              label="Descrição"
              type="text"
              bind:value={formData.description}
            />

            <Select
              label="Tipo de Renda *"
              bind:value={formData.income_type}
              required
            >
              <option value="salary">Salário</option>
              <option value="freelance">Freelance</option>
              <option value="business">Negócio</option>
              <option value="investment">Investimento</option>
              <option value="rental">Aluguel</option>
              <option value="pension">Pensão</option>
              <option value="other">Outro</option>
            </Select>

            <Input
              label="Valor Mensal Esperado *"
              type="number"
              step="0.01"
              min="0"
              bind:value={formData.expected_monthly_amount}
              required
            />

            <Select
              label="Frequência de Pagamento *"
              bind:value={formData.payment_frequency}
              required
            >
              <option value="daily">Diário</option>
              <option value="weekly">Semanal</option>
              <option value="biweekly">Quinzenal</option>
              <option value="monthly">Mensal</option>
              <option value="quarterly">Trimestral</option>
              <option value="yearly">Anual</option>
              <option value="irregular">Irregular</option>
            </Select>

            <Select
              label="Status *"
              bind:value={formData.status}
              required
            >
              <option value="active">Ativa</option>
              <option value="inactive">Inativa</option>
              <option value="on_hold">Em Espera</option>
            </Select>

            <Input
              label="Data de Início *"
              type="date"
              bind:value={formData.start_date}
              required
            />

            <Input
              label="Data de Término"
              type="date"
              bind:value={formData.end_date}
            />

            <div class="flex flex-col gap-4">
              <Checkbox
                label="Fonte ativa"
                bind:checked={formData.is_active}
              />
              <Checkbox
                label="Sujeito a impostos"
                bind:checked={formData.is_taxable}
              />
            </div>

            <div class="flex justify-end gap-4 pt-4">
              <Button type="button" variant="ghost" onclick={() => { editing = false; loadSource(); }}>
                Cancelar
              </Button>
              <Button type="submit" variant="primary">
                Salvar Alterações
              </Button>
            </div>
          </div>
        </Card>
      </form>
    </div>
  {:else}
    <div class="space-y-6">
      <div class="flex justify-between items-center">
        <div>
          <h1 class="text-3xl font-bold text-dark-text-primary mb-2">{source.name}</h1>
          <p class="text-dark-text-secondary">Detalhes da fonte de renda</p>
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
          <h2 class="text-xl font-bold text-dark-text-primary mb-4">Informações Gerais</h2>
          <div class="space-y-3">
            <div>
              <p class="text-sm text-dark-text-secondary">Nome</p>
              <p class="text-lg font-medium text-dark-text-primary">{source.name}</p>
            </div>
            {#if source.description}
              <div>
                <p class="text-sm text-dark-text-secondary">Descrição</p>
                <p class="text-lg font-medium text-dark-text-primary">{source.description}</p>
              </div>
            {/if}
            <div>
              <p class="text-sm text-dark-text-secondary">Tipo</p>
              <p class="text-lg font-medium text-dark-text-primary">
                {getTypeLabel(source.income_type)}
              </p>
            </div>
            <div>
              <p class="text-sm text-dark-text-secondary">Status</p>
              <Badge class={getStatusColor(source.status)}>
                {getStatusLabel(source.status)}
              </Badge>
            </div>
            <div>
              <p class="text-sm text-dark-text-secondary">Frequência de Pagamento</p>
              <p class="text-lg font-medium text-dark-text-primary">
                {getFrequencyLabel(source.payment_frequency)}
              </p>
            </div>
          </div>
        </Card>

        <Card>
          <h2 class="text-xl font-bold text-dark-text-primary mb-4">Valores e Datas</h2>
          <div class="space-y-3">
            <div class="flex justify-between">
              <span class="text-sm text-dark-text-secondary">Renda Mensal Esperada</span>
              <span class="text-lg font-bold text-dark-accent-green">
                {formatCurrency(source.expected_monthly_amount)}
              </span>
            </div>
            <div>
              <p class="text-sm text-dark-text-secondary">Data de Início</p>
              <p class="text-lg font-medium text-dark-text-primary">
                {formatDate(source.start_date)}
              </p>
            </div>
            {#if source.end_date}
              <div>
                <p class="text-sm text-dark-text-secondary">Data de Término</p>
                <p class="text-lg font-medium text-dark-text-primary">
                  {formatDate(source.end_date)}
                </p>
              </div>
            {/if}
            {#if source.last_payment_date}
              <div>
                <p class="text-sm text-dark-text-secondary">Último Pagamento</p>
                <p class="text-lg font-medium text-dark-text-primary">
                  {formatDate(source.last_payment_date)}
                </p>
              </div>
            {/if}
          </div>
        </Card>
      </div>

      <Card>
        <h2 class="text-xl font-bold text-dark-text-primary mb-4">Configurações</h2>
        <div class="grid grid-cols-2 gap-4">
          <div>
            <p class="text-sm text-dark-text-secondary">Fonte Ativa</p>
            <Badge class={source.is_active ? 'bg-green-500' : 'bg-gray-500'}>
              {source.is_active ? 'Sim' : 'Não'}
            </Badge>
          </div>
          <div>
            <p class="text-sm text-dark-text-secondary">Sujeito a Impostos</p>
            <Badge class={source.is_taxable ? 'bg-yellow-500' : 'bg-gray-500'}>
              {source.is_taxable ? 'Sim' : 'Não'}
            </Badge>
          </div>
        </div>
      </Card>

      <Card>
        <h2 class="text-xl font-bold text-dark-text-primary mb-4">Informações Adicionais</h2>
        <div class="grid grid-cols-2 gap-4 text-sm">
          <div>
            <p class="text-dark-text-secondary">Criado em</p>
            <p class="text-dark-text-primary">
              {formatDate(source.created_at)}
            </p>
          </div>
          <div>
            <p class="text-dark-text-secondary">Atualizado em</p>
            <p class="text-dark-text-primary">
              {formatDate(source.updated_at)}
            </p>
          </div>
        </div>
      </Card>
    </div>
  {/if}
{/if}

