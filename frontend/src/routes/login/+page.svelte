<!-- Login Page -->
<script lang="ts">
  import { Button, Input } from '$lib/components/ui';
  import { authStore } from '$lib/stores';
  import { login, getCurrentUser } from '$lib/api/auth';
  import { goto } from '$app/navigation';

  interface Props {
    params?: Promise<Record<string, string>>;
  }

  let { params }: Props = $props();

  let emailOrUsername = $state('');
  let password = $state('');
  let error = $state('');
  let loading = $state(false);

  async function handleSubmit() {
    error = '';
    loading = true;

    try {
      const loginData = {
        password,
        ...(emailOrUsername.includes('@')
          ? { email: emailOrUsername }
          : { username: emailOrUsername }),
      };

      const tokens = await login(loginData);
      
      // Store token first so getCurrentUser() can use it
      authStore.setToken(tokens.access_token);
      
      const user = await getCurrentUser();

      authStore.setAuth(user, tokens.access_token, tokens.refresh_token);
      goto('/dashboard');
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao fazer login';
    } finally {
      loading = false;
    }
  }
</script>

<div class="flex items-center justify-center min-h-screen bg-dark-bg-primary">
  <div class="w-full max-w-md">
    <div class="bg-dark-bg-secondary rounded-lg shadow-xl p-8 border border-dark-bg-tertiary">
      <h1 class="text-3xl font-bold mb-2 text-dark-text-primary">Login</h1>
      <p class="text-dark-text-secondary mb-6">Entre com suas credenciais</p>

      {#if error}
        <div class="mb-4 p-3 bg-dark-accent-red/20 border border-dark-accent-red/50 rounded-lg">
          <p class="text-sm text-dark-accent-red">{error}</p>
        </div>
      {/if}

      <form on:submit|preventDefault={handleSubmit} class="space-y-4">
        <Input
          label="Email ou Username"
          bind:value={emailOrUsername}
          required
          disabled={loading}
        />

        <Input
          label="Senha"
          type="password"
          bind:value={password}
          required
          disabled={loading}
        />

        <Button type="submit" variant="primary" class="w-full" disabled={loading}>
          {#if loading}
            Entrando...
          {:else}
            Entrar
          {/if}
        </Button>
      </form>

      <p class="mt-4 text-center text-sm text-dark-text-secondary">
        Não tem uma conta?
        <a href="/register" class="text-dark-accent-blue hover:underline ml-1">Registre-se</a>
      </p>
    </div>
  </div>
</div>

