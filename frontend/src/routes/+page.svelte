<!-- Home Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { goto } from '$app/navigation';
  import { authStore } from '$lib/stores';

  interface Props {
    params?: Promise<Record<string, string>>;
  }

  let { params }: Props = $props();

  onMount(() => {
    if ($authStore.isAuthenticated) {
      goto('/dashboard');
    } else {
      goto('/login');
    }
  });
</script>

<div class="flex items-center justify-center min-h-screen">
  <div class="text-center">
    <h1 class="text-4xl font-bold mb-4">Finamente</h1>
    <p class="text-dark-text-secondary">Carregando...</p>
  </div>
</div>

