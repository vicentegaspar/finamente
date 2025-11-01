<!-- Subcategory Detail Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Card, Button, Loading, Badge } from '$lib/components/ui';
  import SubcategoryForm from '$lib/components/forms/SubcategoryForm.svelte';
  import { getSubcategory, updateSubcategory, deleteSubcategory } from '$lib/api/subcategories';
  import { subcategoryStore } from '$lib/stores';
  import type { Subcategory } from '../../../types';
  import type { SubcategoryUpdate } from '../../../lib/api/subcategories';

  interface Props {
    params: Promise<{ id: string }>;
  }

  let { params }: Props = $props();
  let id = $state<string>('');
  let subcategory = $state<Subcategory | null>(null);
  let loading = $state(true);
  let editing = $state(false);
  let error = $state('');

  $effect(() => {
    params.then((p) => {
      id = p.id;
      loadSubcategory();
    });
  });

  async function loadSubcategory() {
    if (!id) return;
    
    try {
      loading = true;
      error = '';
      subcategory = await getSubcategory(id);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao carregar subcategoria';
    } finally {
      loading = false;
    }
  }

  async function handleUpdate(data: SubcategoryUpdate) {
    if (!id) return;
    
    try {
      const updated = await updateSubcategory(id, data);
      subcategoryStore.update(updated);
      subcategory = updated;
      editing = false;
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao atualizar subcategoria';
      throw err;
    }
  }

  async function handleDelete() {
    if (!id || !confirm('Tem certeza que deseja excluir esta subcategoria?')) {
      return;
    }

    try {
      await deleteSubcategory(id);
      subcategoryStore.remove(id);
      window.location.href = '/subcategories';
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao excluir subcategoria';
    }
  }

  function getTypeLabel(type: string) {
    const labels: Record<string, string> = {
      income: 'Receita',
      expense: 'Despesa',
      both: 'Ambos',
    };
    return labels[type] || type;
  }

  function getTypeBadgeVariant(type: string) {
    const variants: Record<string, 'success' | 'danger' | 'default'> = {
      income: 'success',
      expense: 'danger',
      both: 'default',
    };
    return variants[type] || 'default';
  }

  function formatDate(dateString: string) {
    return new Date(dateString).toLocaleDateString('pt-BR', {
      day: '2-digit',
      month: '2-digit',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  }
</script>

{#if loading}
  <div class="flex items-center justify-center py-12">
    <Loading size="lg" />
  </div>
{:else if error && !subcategory}
  <Card>
    <p class="text-dark-accent-red">{error}</p>
  </Card>
{:else if subcategory}
  {#if editing}
    <SubcategoryForm
      subcategory={subcategory}
      onSubmit={handleUpdate}
      onCancel={() => editing = false}
    />
  {:else}
    <div class="space-y-6">
      <div class="flex justify-between items-center">
        <div class="flex items-center gap-4">
          {#if subcategory.icon}
            <span class="text-4xl">{subcategory.icon}</span>
          {:else if subcategory.color}
            <div
              class="w-12 h-12 rounded"
              style="background-color: {subcategory.color};"
            ></div>
          {/if}
          <div>
            <h1 class="text-3xl font-bold text-dark-text-primary mb-2">{subcategory.name}</h1>
            <p class="text-dark-text-secondary">Detalhes da subcategoria</p>
          </div>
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
          <h2 class="text-xl font-bold text-dark-text-primary mb-4">Informações da Subcategoria</h2>
          <div class="space-y-3">
            <div>
              <p class="text-sm text-dark-text-secondary">Nome</p>
              <p class="text-lg font-medium text-dark-text-primary">{subcategory.name}</p>
            </div>
            <div>
              <p class="text-sm text-dark-text-secondary">Tipo</p>
              <div class="mt-1">
                <Badge variant={getTypeBadgeVariant(subcategory.type)}>
                  {getTypeLabel(subcategory.type)}
                </Badge>
              </div>
            </div>
            {#if subcategory.icon}
              <div>
                <p class="text-sm text-dark-text-secondary">Ícone</p>
                <p class="text-lg font-medium text-dark-text-primary">{subcategory.icon}</p>
              </div>
            {/if}
            {#if subcategory.color}
              <div>
                <p class="text-sm text-dark-text-secondary mb-2">Cor</p>
                <div class="flex items-center gap-3">
                  <div
                    class="w-8 h-8 rounded border border-dark-bg-tertiary"
                    style="background-color: {subcategory.color};"
                  ></div>
                  <span class="text-lg font-medium text-dark-text-primary">{subcategory.color}</span>
                </div>
              </div>
            {/if}
          </div>
        </Card>

        <Card>
          <h2 class="text-xl font-bold text-dark-text-primary mb-4">Informações Adicionais</h2>
          <div class="space-y-3">
            <div>
              <p class="text-sm text-dark-text-secondary">Criado em</p>
              <p class="text-lg font-medium text-dark-text-primary">
                {formatDate(subcategory.created_at)}
              </p>
            </div>
            <div>
              <p class="text-sm text-dark-text-secondary">Atualizado em</p>
              <p class="text-lg font-medium text-dark-text-primary">
                {formatDate(subcategory.updated_at)}
              </p>
            </div>
            {#if subcategory.parent}
              <div>
                <p class="text-sm text-dark-text-secondary">Categoria Pai</p>
                <div class="mt-1">
                  <Button
                    variant="ghost"
                    size="sm"
                    onclick={() => window.location.href = `/categories/${subcategory.parent_id}`}
                  >
                    {subcategory.parent.name}
                  </Button>
                </div>
              </div>
            {:else if subcategory.parent_id}
              <div>
                <p class="text-sm text-dark-text-secondary">Categoria Pai</p>
                <p class="text-lg font-medium text-dark-text-primary">
                  ID: {subcategory.parent_id}
                </p>
              </div>
            {/if}
          </div>
        </Card>
      </div>
    </div>
  {/if}
{/if}

