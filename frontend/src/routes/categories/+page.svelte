<!-- Categories List Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Card, Button, Loading, Badge, Select } from '$lib/components/ui';
  import { getCategories, deleteCategory } from '$lib/api/categories';
  import { categoryStore } from '$lib/stores';
  import type { Category } from '../../types';

  let categories = $state<Category[]>([]);
  let loading = $state(true);
  let error = $state('');
  let typeFilter = $state<string>('');
  let includeSubcategories = $state(true);
  let initialLoad = $state(true);

  $effect(() => {
    categoryStore.subscribe((categoriesList) => {
      categories = categoriesList;
    });
  });

  $effect(() => {
    // Skip initial reactive run, only reload when filters change
    if (!initialLoad) {
      // Explicitly reference reactive values to ensure they're tracked
      const filter = typeFilter;
      const includeSubs = includeSubcategories;
      loadCategories();
    }
  });

  async function loadCategories() {
    try {
      loading = true;
      error = '';
      const filter = typeFilter === '' ? undefined : typeFilter as 'income' | 'expense' | 'both';
      const categoriesList = await getCategories(filter, includeSubcategories);
      categoryStore.set(categoriesList);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao carregar categorias';
    } finally {
      loading = false;
    }
  }

  onMount(async () => {
    await loadCategories();
    initialLoad = false;
  });

  async function handleDelete(id: string) {
    if (!confirm('Tem certeza que deseja excluir esta categoria?')) {
      return;
    }

    try {
      await deleteCategory(id);
      categoryStore.remove(id);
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
    return new Date(dateString).toLocaleDateString('pt-BR');
  }

  const filterOptions = [
    { value: '', label: 'Todos os tipos' },
    { value: 'income', label: 'Receita' },
    { value: 'expense', label: 'Despesa' },
    { value: 'both', label: 'Ambos' },
  ];

</script>

<div class="space-y-6">
  <div class="flex justify-between items-center">
    <div>
      <h1 class="text-3xl font-bold text-dark-text-primary mb-2">Categorias</h1>
      <p class="text-dark-text-secondary">Gerencie suas categorias de transações</p>
    </div>
    <Button variant="primary" onclick={() => window.location.href = '/categories/new'}>
      + Nova Categoria
    </Button>
  </div>

  <div class="flex gap-4 items-end">
    <div class="flex-1">
      <Select
        label="Filtrar por tipo"
        bind:value={typeFilter}
        options={filterOptions}
      />
    </div>
    <div class="flex items-center space-x-2">
      <input
        type="checkbox"
        id="include_subcategories"
        bind:checked={includeSubcategories}
        class="w-4 h-4 text-dark-accent-blue bg-dark-bg-secondary border-dark-bg-tertiary rounded focus:ring-dark-accent-blue"
      />
      <label for="include_subcategories" class="text-sm font-medium text-dark-text-secondary">
        Incluir subcategorias
      </label>
    </div>
  </div>

  {#if loading}
    <div class="flex items-center justify-center py-12">
      <Loading size="lg" />
    </div>
  {:else if error}
    <Card>
      <p class="text-dark-accent-red">{error}</p>
    </Card>
  {:else if categories.length === 0}
    <Card>
      <div class="text-center py-12">
        <p class="text-dark-text-secondary mb-4">Nenhuma categoria cadastrada</p>
        <Button variant="primary" onclick={() => window.location.href = '/categories/new'}>
          Criar Primeira Categoria
        </Button>
      </div>
    </Card>
  {:else}
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      {#each categories as category}
        <Card hover>
          <div class="space-y-4">
            <div class="flex justify-between items-start">
              <div class="flex items-center gap-3 flex-1">
                {#if category.icon}
                  <span class="text-2xl">{category.icon}</span>
                {:else if category.color}
                  <div
                    class="w-8 h-8 rounded"
                    style="background-color: {category.color};"
                  ></div>
                {/if}
                <div class="flex-1">
                  <h3 class="text-xl font-bold text-dark-text-primary">{category.name}</h3>
                  {#if category.parent_id}
                    <p class="text-xs text-dark-text-secondary mt-1">Subcategoria</p>
                  {/if}
                </div>
              </div>
              <Badge variant={getTypeBadgeVariant(category.type)}>
                {getTypeLabel(category.type)}
              </Badge>
            </div>

            <div class="space-y-2">
              {#if category.color}
                <div class="flex justify-between text-sm">
                  <span class="text-dark-text-secondary">Cor:</span>
                  <div class="flex items-center gap-2">
                    <div
                      class="w-4 h-4 rounded border border-dark-bg-tertiary"
                      style="background-color: {category.color};"
                    ></div>
                    <span class="font-medium text-dark-text-primary">{category.color}</span>
                  </div>
                </div>
              {/if}
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Criado em:</span>
                <span class="font-medium text-dark-text-primary">
                  {formatDate(category.created_at)}
                </span>
              </div>
            </div>

            {#if category.subcategories && category.subcategories.length > 0}
              <div class="pt-2 border-t border-dark-bg-tertiary">
                <p class="text-xs text-dark-text-secondary mb-2">
                  Subcategorias ({category.subcategories.length}):
                </p>
                <div class="flex flex-wrap gap-2">
                  {#each category.subcategories as subcategory}
                    <Badge variant="default" size="sm">
                      {subcategory.name}
                    </Badge>
                  {/each}
                </div>
              </div>
            {/if}

            <div class="flex items-center justify-between pt-4 border-t border-dark-bg-tertiary">
              <div class="flex space-x-2">
                <Button
                  variant="ghost"
                  size="sm"
                  onclick={() => window.location.href = `/categories/${category.id}`}
                >
                  Ver
                </Button>
                <Button
                  variant="danger"
                  size="sm"
                  onclick={() => handleDelete(category.id)}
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

