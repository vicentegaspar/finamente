<!-- Root Layout -->
<script lang="ts">
  import '../styles/app.css';
  import { Sidebar, Header } from '$lib/components/layout';
  import { page } from '$app/stores';
  import { onMount } from 'svelte';
  import { authStore, themeStore } from '$lib/stores';
  import { goto } from '$app/navigation';
  import { browser } from '$app/environment';

  interface Props {
    params?: Promise<Record<string, string>>;
  }

  let { params }: Props = $props();

  let currentPath = $derived($page.url.pathname);
  let isAuthPage = $derived(currentPath === '/login' || currentPath === '/register');
  
  // Subscribe to theme changes
  $effect(() => {
    if (browser) {
      const theme = $themeStore;
      const root = document.documentElement;
      if (theme === 'dark') {
        root.classList.add('dark');
      } else {
        root.classList.remove('dark');
      }
    }
  });

  onMount(() => {
    // Redirecionar para login se não autenticado (exceto páginas públicas)
    if (!$authStore.isAuthenticated && !isAuthPage) {
      goto('/login');
    }
  });
</script>

<div class="min-h-screen bg-light-bg-primary dark:bg-dark-bg-primary">
  {#if !isAuthPage && $authStore.isAuthenticated}
    <Sidebar {currentPath} />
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

