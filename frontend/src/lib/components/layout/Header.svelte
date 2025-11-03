<!-- Header Component -->
<script lang="ts">
  import { authStore } from '../../stores';
  import { goto } from '$app/navigation';
  import { Button, ThemeToggle } from '../ui';

  async function handleLogout() {
    await fetch('/api/v1/auth/logout', { method: 'POST' });
    authStore.logout();
    goto('/login');
  }

  let user = $derived($authStore.user);
</script>

<header class="bg-light-bg-secondary dark:bg-dark-bg-secondary border-b border-light-bg-tertiary dark:border-dark-bg-tertiary sticky top-0 z-10">
  <div class="px-6 py-4 flex items-center justify-between">
    <div class="flex items-center gap-4">
      {#if user}
        <div>
          <p class="text-sm text-light-text-secondary dark:text-dark-text-secondary">Olá,</p>
          <p class="font-medium text-light-text-primary dark:text-dark-text-primary">{user.username}</p>
        </div>
      {/if}
    </div>
    <div class="flex items-center gap-4">
      {#if user}
        <ThemeToggle />
        <Button variant="ghost" size="sm" on:click={handleLogout}>Sair</Button>
      {/if}
    </div>
  </div>
</header>

