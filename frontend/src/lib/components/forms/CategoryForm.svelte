<!-- Category Form Component -->
<script lang="ts">
  import { Button, Input, Select, Card } from '$lib/components/ui';
  import type { Category } from '../../../types';
  import type { CategoryCreate, CategoryUpdate } from '../../../api/categories';
  import { getCategories } from '../../../api/categories';
  import { categoryStore } from '../../../stores';

  interface Props {
    category?: Category;
    onSubmit: (data: CategoryCreate | CategoryUpdate) => Promise<void>;
    onCancel?: () => void;
  }

  let {
    category,
    onSubmit,
    onCancel,
  }: Props = $props();

  const isEditing = !!category;

  // Form state
  let name = $state(category?.name || '');
  let type = $state<'income' | 'expense' | 'both'>(category?.type || 'both');
  let parentId = $state(category?.parent_id || '');
  let icon = $state(category?.icon || '');
  let color = $state(category?.color || '#3B82F6');

  let loading = $state(false);
  let error = $state('');
  let parentCategories = $state<Category[]>([]);
  let loadingParents = $state(false);

  const typeOptions = [
    { value: 'income', label: 'Receita' },
    { value: 'expense', label: 'Despesa' },
    { value: 'both', label: 'Ambos' },
  ];

  async function loadParentCategories() {
    if (loadingParents) return;
    
    try {
      loadingParents = true;
      const allCategories = await getCategories(undefined, true);
      // Filter out the current category and its subcategories when editing
      parentCategories = allCategories.filter((cat) => {
        if (isEditing && cat.id === category?.id) return false;
        // Prevent selecting a category that is a subcategory of the current category
        if (isEditing && category?.subcategories?.some(sub => sub.id === cat.id)) {
          return false;
        }
        return true;
      });
    } catch (err: any) {
      console.error('Erro ao carregar categorias pai:', err);
    } finally {
      loadingParents = false;
    }
  }

  $effect(() => {
    loadParentCategories();
  });

  const parentCategoryOptions = [
    { value: '', label: 'Nenhuma (categoria principal)' },
    ...parentCategories.map((cat) => ({
      value: cat.id,
      label: cat.name,
    })),
  ];

  async function handleSubmit() {
    error = '';
    
    // Validation
    if (!name.trim()) {
      error = 'Nome da categoria é obrigatório';
      return;
    }

    if (name.length > 255) {
      error = 'Nome da categoria deve ter no máximo 255 caracteres';
      return;
    }

    if (color && !/^#[0-9A-Fa-f]{6}$/.test(color)) {
      error = 'Cor deve estar no formato hexadecimal (ex: #3B82F6)';
      return;
    }

    if (icon && icon.length > 100) {
      error = 'Ícone deve ter no máximo 100 caracteres';
      return;
    }

    try {
      loading = true;
      
      const formData: CategoryCreate | CategoryUpdate = {
        name: name.trim(),
        type: type,
        icon: icon.trim() || undefined,
        color: color || undefined,
        parent_id: parentId || undefined,
      };

      await onSubmit(formData);
    } catch (err: any) {
      error = err.response?.data?.detail || err.message || 'Erro ao salvar categoria';
    } finally {
      loading = false;
    }
  }

  function handleCancel() {
    if (onCancel) {
      onCancel();
    }
  }
</script>

<Card>
  <form onsubmit={(e) => { e.preventDefault(); handleSubmit(); }}>
    <div class="space-y-4">
      <h2 class="text-2xl font-bold text-dark-text-primary mb-4">
        {isEditing ? 'Editar Categoria' : 'Nova Categoria'}
      </h2>

      {#if error}
        <div class="p-4 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg">
          <p class="text-sm text-dark-accent-red">{error}</p>
        </div>
      {/if}

      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <Input
          label="Nome da Categoria"
          bind:value={name}
          placeholder="Ex: Alimentação"
          required
        />

        <Select
          label="Tipo"
          bind:value={type}
          options={typeOptions}
          required
        />

        <Select
          label="Categoria Pai (Opcional)"
          bind:value={parentId}
          options={parentCategoryOptions}
          disabled={loadingParents}
        />

        <Input
          label="Ícone (Opcional)"
          bind:value={icon}
          placeholder="Ex: 🍔 ou food"
        />

        <div class="md:col-span-2">
          <label class="block text-sm font-medium text-dark-text-secondary mb-2">
            Cor (Opcional)
          </label>
          <div class="flex items-center gap-3">
            <input
              type="color"
              bind:value={color}
              class="w-16 h-10 rounded border border-dark-bg-tertiary cursor-pointer"
            />
            <Input
              bind:value={color}
              placeholder="#3B82F6"
              class="flex-1"
            />
          </div>
          <p class="text-xs text-dark-text-secondary mt-1">
            Use uma cor em formato hexadecimal (ex: #3B82F6)
          </p>
        </div>
      </div>

      {#if color}
        <div class="p-4 bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800 rounded-lg">
          <div class="flex items-center gap-3">
            <div
              class="w-8 h-8 rounded"
              style="background-color: {color};"
            ></div>
            <span class="text-sm font-medium text-dark-text-primary">
              Pré-visualização da cor
            </span>
          </div>
        </div>
      {/if}

      <div class="flex gap-4 justify-end pt-4">
        {#if onCancel}
          <Button type="button" variant="secondary" onclick={handleCancel} disabled={loading}>
            Cancelar
          </Button>
        {/if}
        <Button type="submit" variant="primary" disabled={loading}>
          {#if loading}
            Salvando...
          {:else}
            {isEditing ? 'Atualizar' : 'Criar Categoria'}
          {/if}
        </Button>
      </div>
    </div>
  </form>
</Card>

