<!-- New Income Source Page -->
<script lang="ts">
  import { Card, Button, Input, Select, Checkbox } from '$lib/components/ui';
  import { createIncomeSource } from '$lib/api/income_sources';
  import { incomeSourceStore } from '$lib/stores';
  import type { IncomeSourceCreate } from '$lib/api/income_sources';

  let formData = $state<IncomeSourceCreate>({
    name: '',
    description: '',
    income_type: 'other',
    expected_monthly_amount: 0,
    payment_frequency: 'monthly',
    status: 'active',
    start_date: new Date().toISOString().split('T')[0],
    end_date: undefined,
    is_active: true,
    is_taxable: true,
    wallet_id: undefined,
  });
  let loading = $state(false);
  let error = $state('');

  async function handleSubmit(e: Event) {
    e.preventDefault();
    if (!formData.name || !formData.expected_monthly_amount || !formData.start_date) {
      error = 'Preencha todos os campos obrigatórios';
      return;
    }

    try {
      loading = true;
      error = '';
      const source = await createIncomeSource(formData);
      incomeSourceStore.add(source);
      window.location.href = '/income-sources';
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao criar fonte de renda';
    } finally {
      loading = false;
    }
  }

  function handleCancel() {
    window.location.href = '/income-sources';
  }
</script>

<div class="space-y-6">
  <div>
    <h1 class="text-3xl font-bold text-dark-text-primary mb-2">Nova Fonte de Renda</h1>
    <p class="text-dark-text-secondary">Adicione uma nova fonte de renda</p>
  </div>

  <form onsubmit={handleSubmit}>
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
          placeholder="Ex: Salário CLT"
          required
        />

        <Input
          label="Descrição"
          type="text"
          bind:value={formData.description}
          placeholder="Descrição opcional"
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
          placeholder="0.00"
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
          <Button type="button" variant="ghost" onclick={handleCancel}>
            Cancelar
          </Button>
          <Button type="submit" variant="primary" disabled={loading}>
            {loading ? 'Criando...' : 'Criar Fonte de Renda'}
          </Button>
        </div>
      </div>
    </Card>
  </form>
</div>

