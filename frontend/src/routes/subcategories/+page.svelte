<!-- Subcategories List Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Card, Button, Loading, Badge, Select } from '$lib/components/ui';
  import { getSubcategories, deleteSubcategory } from '$lib/api/subcategories';
  import { getCategories } from '$lib/api/categories';
  import { subcategoryStore } from '$lib/stores';
  import type { Subcategory } from '../../types';
  import type { Category } from '../../types';

  let subcategories = $state<Subcategory[]>([]);
  let parentCategories = $state<Category[]>([]);
  let loading = $state(true);
  let error = $state('');
  let typeFilter = $state<string>('');
  let parentFilter = $state<string>('');
  let initialLoad = $state(true);

  $effect(() => {
    subcategoryStore.subscribe((subcategoriesList) => {
      subcategories = subcategoriesList;
    });
  });

  $effect(() => {
    // Skip initial reactive run, only reload when filters change
    if (!initialLoad) {
      // Explicitly reference reactive values to ensure they're tracked
      const filter = typeFilter;
      const parent = parentFilter;
      loadSubcategories();
    }
  });

  async function loadParentCategories() {
    try {
      // Get only parent categories (not subcategories)
      const allCategories = await getCategories(undefined, false);
      parentCategories = allCategories.filter((cat) => !cat.parent_id);
    } catch (err: any) {
      console.error('Erro ao carregar categorias pai:', err);
    }
  }

  async function loadSubcategories() {
    try {
      loading = true;
      error = '';
      const parentId = parentFilter === '' ? undefined : parentFilter;
      const type = typeFilter === '' ? undefined : typeFilter as 'income' | 'expense' | 'both';
      const subcategoriesList = await getSubcategories(parentId, type);
      subcategoryStore.set(subcategoriesList);
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao carregar subcategorias';
    } finally {
      loading = false;
    }
  }

  onMount(async () => {
    await loadParentCategories();
    await loadSubcategories();
    initialLoad = false;
  });

  async function handleDelete(id: string) {
    if (!confirm('Tem certeza que deseja excluir esta subcategoria?')) {
      return;
    }

    try {
      await deleteSubcategory(id);
      subcategoryStore.remove(id);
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
    return new Date(dateString).toLocaleDateString('pt-BR');
  }

  const filterOptions = [
    { value: '', label: 'Todos os tipos' },
    { value: 'income', label: 'Receita' },
    { value: 'expense', label: 'Despesa' },
    { value: 'both', label: 'Ambos' },
  ];

  const parentFilterOptions = [
    { value: '', label: 'Todas as categorias' },
    ...parentCategories.map((cat) => ({
      value: cat.id,
      label: cat.name,
    })),
  ];
</script>

<div class="space-y-6">
  <div class="flex justify-between items-center">
    <div>
      <h1 class="text-3xl font-bold text-dark-text-primary mb-2">Subcategorias</h1>
      <p class="text-dark-text-secondary">Gerencie suas subcategorias de transações</p>
    </div>
    <Button variant="primary" onclick={() => window.location.href = '/subcategories/new'}>
      + Nova Subcategoria
    </Button>
  </div>

  <div class="flex gap-4 items-end">
    <div class="flex-1">
      <Select
        label="Filtrar por categoria pai"
        bind:value={parentFilter}
        options={parentFilterOptions}
      />
    </div>
    <div class="flex-1">
      <Select
        label="Filtrar por tipo"
        bind:value={typeFilter}
        options={filterOptions}
      />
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
  {:else if subcategories.length === 0}
    <Card>
      <div class="text-center py-12">
        <p class="text-dark-text-secondary mb-4">Nenhuma subcategoria cadastrada</p>
        <Button variant="primary" onclick={() => window.location.href = '/subcategories/new'}>
          Criar Primeira Subcategoria
        </Button>
      </div>
    </Card>
  {:else}
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      {#each subcategories as subcategory}
        <Card hover>
          <div class="space-y-4">
            <div class="flex justify-between items-start">
              <div class="flex items-center gap-3 flex-1">
                {#if subcategory.icon}
                  <span class="text-2xl">{subcategory.icon}</span>
                {:else if subcategory.color}
                  <div
                    class="w-8 h-8 rounded"
                    style="background-color: {subcategory.color};"
                  ></div>
                {/if}
                <div class="flex-1">
                  <h3 class="text-xl font-bold text-dark-text-primary">{subcategory.name}</h3>
                  {#if subcategory.parent}
                    <p class="text-xs text-dark-text-secondary mt-1">
                      Categoria: {subcategory.parent.name}
                    </p>
                  {:else if subcategory.parent_id}
                    <p class="text-xs text-dark-text-secondary mt-1">Subcategoria</p>
                  {/if}
                </div>
              </div>
              <Badge variant={getTypeBadgeVariant(subcategory.type)}>
                {getTypeLabel(subcategory.type)}
              </Badge>
            </div>

            <div class="space-y-2">
              {#if subcategory.color}
                <div class="flex justify-between text-sm">
                  <span class="text-dark-text-secondary">Cor:</span>
                  <div class="flex items-center gap-2">
                    <div
                      class="w-4 h-4 rounded border border-dark-bg-tertiary"
                      style="background-color: {subcategory.color};"
                    ></div>
                    <span class="font-medium text-dark-text-primary">{subcategory.color}</span>
                  </div>
                </div>
              {/if}
              <div class="flex justify-between text-sm">
                <span class="text-dark-text-secondary">Criado em:</span>
                <span class="font-medium text-dark-text-primary">
                  {formatDate(subcategory.created_at)}
                </span>
              </div>
            </div>

            <div class="flex items-center justify-between pt-4 border-t border-dark-bg-tertiary">
              <div class="flex space-x-2">
                <Button
                  variant="ghost"
                  size="sm"
                  onclick={() => window.location.href = `/subcategories/${subcategory.id}`}
                >
                  Ver
                </Button>
                <Button
                  variant="danger"
                  size="sm"
                  onclick={() => handleDelete(subcategory.id)}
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

