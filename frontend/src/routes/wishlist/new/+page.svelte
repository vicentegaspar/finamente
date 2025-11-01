<!-- New Wishlist Item Page -->
<script lang="ts">
  import WishlistForm from '$lib/components/forms/WishlistForm.svelte';
  import { createWishlistItem } from '$lib/api/wishlist';
  import { wishlistStore } from '$lib/stores';
  import type { WishlistItemCreate } from '$lib/api/wishlist';

  async function handleSubmit(data: WishlistItemCreate) {
    const item = await createWishlistItem(data);
    wishlistStore.add(item);
    window.location.href = '/wishlist';
  }

  function handleCancel() {
    window.location.href = '/wishlist';
  }
</script>

<div class="space-y-6">
  <div>
    <h1 class="text-3xl font-bold text-dark-text-primary mb-2">Novo Item da Wishlist</h1>
    <p class="text-dark-text-secondary">Adicione um novo item à sua lista de desejos</p>
  </div>

  <WishlistForm onSubmit={handleSubmit} onCancel={handleCancel} />
</div>

