<!-- Subcategory Form Component -->
<script lang="ts">
  import { Button, Input, Select, Card } from '$lib/components/ui';
  import type { Subcategory } from '../../../types';
  import type { SubcategoryCreate, SubcategoryUpdate } from '../../../api/subcategories';
  import { getCategories } from '../../../api/categories';

  interface Props {
    subcategory?: Subcategory;
    onSubmit: (data: SubcategoryCreate | SubcategoryUpdate) => Promise<void>;
    onCancel?: () => void;
  }

  let {
    subcategory,
    onSubmit,
    onCancel,
  }: Props = $props();

  const isEditing = !!subcategory;

  // Form state
  let name = $state(subcategory?.name || '');
  let type = $state<'income' | 'expense' | 'both'>(subcategory?.type || 'both');
  let parentId = $state(subcategory?.parent_id || '');
  let icon = $state(subcategory?.icon || '');
  let color = $state(subcategory?.color || '#3B82F6');

  let loading = $state(false);
  let error = $state('');
  let parentCategories = $state<Array<{ id: string; name: string }>>([]);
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
      // Get only parent categories (not subcategories)
      const allCategories = await getCategories(undefined, false);
      // Filter out subcategories and the current subcategory's parent if editing
      parentCategories = allCategories
        .filter((cat) => !cat.parent_id)  // Only parent categories
        .map((cat) => ({
          id: cat.id,
          name: cat.name,
        }));
    } catch (err: any) {
      console.error('Erro ao carregar categorias pai:', err);
      error = 'Erro ao carregar categorias pai';
    } finally {
      loadingParents = false;
    }
  }

  $effect(() => {
    loadParentCategories();
  });

  const parentCategoryOptions = parentCategories.map((cat) => ({
    value: cat.id,
    label: cat.name,
  }));

  async function handleSubmit() {
    error = '';
    
    // Validation
    if (!name.trim()) {
      error = 'Nome da subcategoria é obrigatório';
      return;
    }

    if (name.length > 255) {
      error = 'Nome da subcategoria deve ter no máximo 255 caracteres';
      return;
    }

    if (!parentId) {
      error = 'Categoria pai é obrigatória';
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
      
      const formData: SubcategoryCreate | SubcategoryUpdate = {
        name: name.trim(),
        type: type,
        icon: icon.trim() || undefined,
        color: color || undefined,
        parent_id: parentId,
      };

      await onSubmit(formData);
    } catch (err: any) {
      error = err.response?.data?.detail || err.message || 'Erro ao salvar subcategoria';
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
        {isEditing ? 'Editar Subcategoria' : 'Nova Subcategoria'}
      </h2>

      {#if error}
        <div class="p-4 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg">
          <p class="text-sm text-dark-accent-red">{error}</p>
        </div>
      {/if}

      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <Input
          label="Nome da Subcategoria"
          bind:value={name}
          placeholder="Ex: Restaurantes"
          required
        />

        <Select
          label="Tipo"
          bind:value={type}
          options={typeOptions}
          required
        />

        <Select
          label="Categoria Pai"
          bind:value={parentId}
          options={parentCategoryOptions}
          disabled={loadingParents}
          required
          class="md:col-span-2"
        >
          {#if loadingParents}
            <option value="" disabled selected>Carregando categorias...</option>
          {:else if parentCategoryOptions.length === 0}
            <option value="" disabled selected>Nenhuma categoria disponível</option>
          {/if}
        </Select>

        <Input
          label="Ícone (Opcional)"
          bind:value={icon}
          placeholder="Ex: 🍽️ ou restaurant"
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
            {isEditing ? 'Atualizar' : 'Criar Subcategoria'}
          {/if}
        </Button>
      </div>
    </div>
  </form>
</Card>

