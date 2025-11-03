<!-- Register Page -->
<script lang="ts">
  import { Button, Input } from '$lib/components/ui';
  import { authStore } from '$lib/stores';
  import { register, login, getCurrentUser } from '$lib/api/auth';
  import { goto } from '$app/navigation';

  interface Props {
    params?: Promise<Record<string, string>>;
  }

  let { params }: Props = $props();

  let email = $state('');
  let username = $state('');
  let password = $state('');
  let confirmPassword = $state('');
  let error = $state('');
  let loading = $state(false);

  async function handleSubmit() {
    error = '';

    if (password !== confirmPassword) {
      error = 'As senhas não coincidem';
      return;
    }

    if (password.length < 8) {
      error = 'A senha deve ter no mínimo 8 caracteres';
      return;
    }

    loading = true;

    try {
      await register({ email, username, password });
      const tokens = await login({ email, password });
      const user = await getCurrentUser();

      authStore.setAuth(user, tokens.access_token, tokens.refresh_token);
      goto('/dashboard');
    } catch (err: any) {
      error = err.response?.data?.detail || 'Erro ao criar conta';
    } finally {
      loading = false;
    }
  }
</script>

<div class="flex items-center justify-center min-h-screen bg-dark-bg-primary">
  <div class="w-full max-w-md">
    <div class="bg-dark-bg-secondary rounded-lg shadow-xl p-8 border border-dark-bg-tertiary">
      <h1 class="text-3xl font-bold mb-2 text-dark-text-primary">Registrar</h1>
      <p class="text-dark-text-secondary mb-6">Crie sua conta</p>

      {#if error}
        <div class="mb-4 p-3 bg-dark-accent-red/20 border border-dark-accent-red/50 rounded-lg">
          <p class="text-sm text-dark-accent-red">{error}</p>
        </div>
      {/if}

      <form on:submit|preventDefault={handleSubmit} class="space-y-4">
        <Input label="Email" type="email" bind:value={email} required disabled={loading} />

        <Input label="Username" bind:value={username} required disabled={loading} />

        <Input
          label="Senha"
          type="password"
          bind:value={password}
          required
          disabled={loading}
        />

        <Input
          label="Confirmar Senha"
          type="password"
          bind:value={confirmPassword}
          required
          disabled={loading}
        />

        <Button type="submit" variant="primary" class="w-full" disabled={loading}>
          {#if loading}
            Criando conta...
          {:else}
            Criar Conta
          {/if}
        </Button>
      </form>

      <p class="mt-4 text-center text-sm text-dark-text-secondary">
        Já tem uma conta?
        <a href="/login" class="text-dark-accent-blue hover:underline ml-1">Faça login</a>
      </p>
    </div>
  </div>
</div>

