<!-- Category Detail Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Card, Button, Loading, Badge } from '$lib/components/ui';
  import CategoryForm from '$lib/components/forms/CategoryForm.svelte';
  import { getCategory, updateCategory, deleteCategory } from '$lib/api/categories';
  import { categoryStore } from '$lib/stores';
  import type { Category } from '../../../types';
  import type { CategoryUpdate } from '../../../lib/api/categories';

  interface Props {
    params: Promise<{ id: string }>;
  }

  let { params }: Props = $props();
  let id = $state<string>('');
  let category = $state<Category | null>(null);
  let loading = $state(true);
  let editing = $state(false);
  let error = $state('');

  $effect(() => {
    params.then((p) => {
      id = p.id;
      loadCategory();
    });
  });

  async function loadCategory() {
    if (!id) return;
    
    try {
      loading = true;
      error = '';
      category = await getCategory(id);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao carregar categoria';
    } finally {
      loading = false;
    }
  }

  async function handleUpdate(data: CategoryUpdate) {
    if (!id) return;
    
    try {
      const updated = await updateCategory(id, data);
      categoryStore.update(updated);
      category = updated;
      editing = false;
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao atualizar categoria';
      throw err;
    }
  }

  async function handleDelete() {
    if (!id || !confirm('Tem certeza que deseja excluir esta categoria?')) {
      return;
    }

    try {
      await deleteCategory(id);
      categoryStore.remove(id);
      window.location.href = '/categories';
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao excluir categoria';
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
{:else if error && !category}
  <Card>
    <p class="text-dark-accent-red">{error}</p>
  </Card>
{:else if category}
  {#if editing}
    <CategoryForm
      category={category}
      onSubmit={handleUpdate}
      onCancel={() => editing = false}
    />
  {:else}
    <div class="space-y-6">
      <div class="flex justify-between items-center">
        <div class="flex items-center gap-4">
          {#if category.icon}
            <span class="text-4xl">{category.icon}</span>
          {:else if category.color}
            <div
              class="w-12 h-12 rounded"
              style="background-color: {category.color};"
            ></div>
          {/if}
          <div>
            <h1 class="text-3xl font-bold text-dark-text-primary mb-2">{category.name}</h1>
            <p class="text-dark-text-secondary">Detalhes da categoria</p>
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
          <h2 class="text-xl font-bold text-dark-text-primary mb-4">Informações da Categoria</h2>
          <div class="space-y-3">
            <div>
              <p class="text-sm text-dark-text-secondary">Nome</p>
              <p class="text-lg font-medium text-dark-text-primary">{category.name}</p>
            </div>
            <div>
              <p class="text-sm text-dark-text-secondary">Tipo</p>
              <div class="mt-1">
                <Badge variant={getTypeBadgeVariant(category.type)}>
                  {getTypeLabel(category.type)}
                </Badge>
              </div>
            </div>
            {#if category.icon}
              <div>
                <p class="text-sm text-dark-text-secondary">Ícone</p>
                <p class="text-lg font-medium text-dark-text-primary">{category.icon}</p>
              </div>
            {/if}
            {#if category.color}
              <div>
                <p class="text-sm text-dark-text-secondary mb-2">Cor</p>
                <div class="flex items-center gap-3">
                  <div
                    class="w-8 h-8 rounded border border-dark-bg-tertiary"
                    style="background-color: {category.color};"
                  ></div>
                  <span class="text-lg font-medium text-dark-text-primary">{category.color}</span>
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
                {formatDate(category.created_at)}
              </p>
            </div>
            <div>
              <p class="text-sm text-dark-text-secondary">Atualizado em</p>
              <p class="text-lg font-medium text-dark-text-primary">
                {formatDate(category.updated_at)}
              </p>
            </div>
            {#if category.parent_id}
              <div>
                <p class="text-sm text-dark-text-secondary">Categoria Pai</p>
                <p class="text-lg font-medium text-dark-text-primary">
                  ID: {category.parent_id}
                </p>
              </div>
            {:else}
              <div>
                <p class="text-sm text-dark-text-secondary">Tipo de Categoria</p>
                <p class="text-lg font-medium text-dark-text-primary">Categoria Principal</p>
              </div>
            {/if}
          </div>
        </Card>
      </div>

      {#if category.subcategories && category.subcategories.length > 0}
        <Card>
          <h2 class="text-xl font-bold text-dark-text-primary mb-4">
            Subcategorias ({category.subcategories.length})
          </h2>
          <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {#each category.subcategories as subcategory}
              <div class="p-4 bg-dark-bg-tertiary rounded-lg hover:bg-dark-bg-quaternary transition-colors">
                <div class="flex items-center justify-between mb-2">
                  <h3 class="font-bold text-dark-text-primary">{subcategory.name}</h3>
                  <Badge variant={getTypeBadgeVariant(subcategory.type)} size="sm">
                    {getTypeLabel(subcategory.type)}
                  </Badge>
                </div>
                <div class="flex gap-2 mt-3">
                  <Button
                    variant="ghost"
                    size="sm"
                    onclick={() => window.location.href = `/categories/${subcategory.id}`}
                  >
                    Ver Detalhes
                  </Button>
                </div>
              </div>
            {/each}
          </div>
        </Card>
      {:else}
        <Card>
          <div class="text-center py-8">
            <p class="text-dark-text-secondary">Esta categoria não possui subcategorias</p>
          </div>
        </Card>
      {/if}
    </div>
  {/if}
{/if}

