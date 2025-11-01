<!-- New Subcategory Page -->
<script lang="ts">
  import SubcategoryForm from '$lib/components/forms/SubcategoryForm.svelte';
  import { createSubcategory } from '$lib/api/subcategories';
  import { subcategoryStore } from '$lib/stores';
  import type { SubcategoryCreate } from '$lib/api/subcategories';

  async function handleSubmit(data: SubcategoryCreate) {
    const subcategory = await createSubcategory(data);
    subcategoryStore.add(subcategory);
    window.location.href = '/subcategories';
  }

  function handleCancel() {
    window.location.href = '/subcategories';
  }
</script>

<div class="space-y-6">
  <div>
    <h1 class="text-3xl font-bold text-dark-text-primary mb-2">Nova Subcategoria</h1>
    <p class="text-dark-text-secondary">Cadastre uma nova subcategoria de transações</p>
  </div>

  <SubcategoryForm onSubmit={handleSubmit} onCancel={handleCancel} />
</div>

