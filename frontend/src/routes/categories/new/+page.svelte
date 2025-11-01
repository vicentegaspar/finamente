<!-- New Category Page -->
<script lang="ts">
  import CategoryForm from '$lib/components/forms/CategoryForm.svelte';
  import { createCategory } from '$lib/api/categories';
  import { categoryStore } from '$lib/stores';
  import type { CategoryCreate } from '$lib/api/categories';

  async function handleSubmit(data: CategoryCreate) {
    const category = await createCategory(data);
    categoryStore.add(category);
    window.location.href = '/categories';
  }

  function handleCancel() {
    window.location.href = '/categories';
  }
</script>

<div class="space-y-6">
  <div>
    <h1 class="text-3xl font-bold text-dark-text-primary mb-2">Nova Categoria</h1>
    <p class="text-dark-text-secondary">Cadastre uma nova categoria de transações</p>
  </div>

  <CategoryForm onSubmit={handleSubmit} onCancel={handleCancel} />
</div>

