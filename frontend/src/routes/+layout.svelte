<!-- Root Layout -->
<script lang="ts">
  import '../styles/app.css';
  import { Sidebar, Header } from '$lib/components/layout';
  import { page } from '$app/stores';
  import { onMount } from 'svelte';
  import { authStore } from '$lib/stores';
  import { goto } from '$app/navigation';

  $: currentPath = $page.url.pathname;
  $: isAuthPage = currentPath === '/login' || currentPath === '/register';

  onMount(() => {
    // Redirecionar para login se não autenticado (exceto páginas públicas)
    if (!$authStore.isAuthenticated && !isAuthPage) {
      goto('/login');
    }
  });
</script>

<div class="min-h-screen bg-dark-bg-primary">
  {#if !isAuthPage && $authStore.isAuthenticated}
    <Sidebar bind:currentPath={currentPath} />
    <div class="ml-64">
      <Header />
      <main class="p-6">
        <slot />
      </main>
    </div>
  {:else}
    <slot />
  {/if}
</div>

