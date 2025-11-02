<!-- Settings Page -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { Card, Button, Input, Select } from '$lib/components/ui';
  import { userSettingsStore } from '$lib/stores';
  import { authStore } from '$lib/stores';
  import { themeStore } from '$lib/stores';
  import {
    updateProfile,
    changePassword,
  } from '$lib/api/users';
  import {
    CURRENCY_OPTIONS,
    DATE_FORMAT_OPTIONS,
    LANGUAGE_OPTIONS,
  } from '$lib/constants';
  import type {
    UserSettingsUpdate,
    ProfileUpdate,
    PasswordChange,
  } from '../../types';

  // State
  let activeTab = $state<'profile' | 'preferences' | 'notifications'>('profile');
  let loading = $state(false);
  let successMessage = $state('');
  let errorMessage = $state('');

  // Profile form
  let profileEmail = $state('');
  let profileUsername = $state('');
  let currentPassword = $state('');
  let newPassword = $state('');
  let confirmPassword = $state('');
  let profileErrors = $state<Record<string, string>>({});

  // Preferences form
  let currency = $state('BRL');
  let dateFormat = $state('DD/MM/YYYY');
  let language = $state('pt-BR');
  let theme = $state<'light' | 'dark'>('dark');
  let preferencesErrors = $state<Record<string, string>>({});

  // Notifications form
  let notificationsEnabled = $state(true);

  // Load initial data
  onMount(async () => {
    loadUserData();
    await loadSettings();
  });

  function loadUserData() {
    let user = null;
    const unsubscribe = authStore.subscribe((state) => {
      user = state.user;
    });
    unsubscribe();

    if (user) {
      profileEmail = user.email;
      profileUsername = user.username;
    }

    // Load current theme from theme store
    let currentTheme: 'light' | 'dark' = 'dark';
    const themeUnsubscribe = themeStore.subscribe((t) => {
      currentTheme = t;
      theme = t;
    });
    themeUnsubscribe();
  }

  async function loadSettings() {
    loading = true;
    errorMessage = '';
    try {
      const settings = await userSettingsStore.loadSettings();
      if (settings) {
        currency = settings.currency;
        dateFormat = settings.date_format;
        language = settings.language;
        theme = settings.theme;
        notificationsEnabled = settings.notifications_enabled;
      }
    } catch (error: any) {
      errorMessage = error?.message || 'Erro ao carregar configurações';
    } finally {
      loading = false;
    }
  }

  function clearMessages() {
    successMessage = '';
    errorMessage = '';
    profileErrors = {};
    preferencesErrors = {};
  }

  async function handleProfileUpdate() {
    clearMessages();
    profileErrors = {};

    if (!profileEmail && !profileUsername) {
      profileErrors.form = 'Pelo menos um campo deve ser preenchido';
      return;
    }

    if (profileEmail && !/\S+@\S+\.\S+/.test(profileEmail)) {
      profileErrors.email = 'Email inválido';
      return;
    }

    loading = true;
    try {
      const updateData: ProfileUpdate = {};
      if (profileEmail) updateData.email = profileEmail;
      if (profileUsername) updateData.username = profileUsername;

      const updatedUser = await updateProfile(updateData);
      authStore.setUser(updatedUser);

      successMessage = 'Perfil atualizado com sucesso!';
      
      // Reload user data
      profileEmail = updatedUser.email;
      profileUsername = updatedUser.username;
    } catch (error: any) {
      errorMessage = error?.response?.data?.detail || error?.message || 'Erro ao atualizar perfil';
    } finally {
      loading = false;
    }
  }

  async function handlePasswordChange() {
    clearMessages();
    profileErrors = {};

    if (!currentPassword || !newPassword || !confirmPassword) {
      profileErrors.form = 'Todos os campos são obrigatórios';
      return;
    }

    if (newPassword.length < 8) {
      profileErrors.newPassword = 'A senha deve ter no mínimo 8 caracteres';
      return;
    }

    if (newPassword !== confirmPassword) {
      profileErrors.confirmPassword = 'As senhas não coincidem';
      return;
    }

    if (!/[A-Za-z]/.test(newPassword)) {
      profileErrors.newPassword = 'A senha deve conter pelo menos uma letra';
      return;
    }

    if (!/\d/.test(newPassword)) {
      profileErrors.newPassword = 'A senha deve conter pelo menos um número';
      return;
    }

    loading = true;
    try {
      const passwordData: PasswordChange = {
        current_password: currentPassword,
        new_password: newPassword,
      };

      await changePassword(passwordData);
      successMessage = 'Senha alterada com sucesso!';

      // Clear password fields
      currentPassword = '';
      newPassword = '';
      confirmPassword = '';
    } catch (error: any) {
      errorMessage = error?.response?.data?.detail || error?.message || 'Erro ao alterar senha';
    } finally {
      loading = false;
    }
  }

  async function handlePreferencesUpdate() {
    clearMessages();
    preferencesErrors = {};

    loading = true;
    try {
      const updateData: UserSettingsUpdate = {
        currency,
        date_format: dateFormat,
        language,
        theme,
      };

      const updatedSettings = await userSettingsStore.updateSettings(updateData);

      if (updatedSettings) {
        successMessage = 'Preferências atualizadas com sucesso!';

        // Update theme if changed
        if (updatedSettings.theme !== theme) {
          themeStore.setTheme(updatedSettings.theme);
        }
      }
    } catch (error: any) {
      errorMessage = error?.response?.data?.detail || error?.message || 'Erro ao atualizar preferências';
    } finally {
      loading = false;
    }
  }

  async function handleNotificationsUpdate() {
    clearMessages();

    loading = true;
    try {
      const updateData: UserSettingsUpdate = {
        notifications_enabled: notificationsEnabled,
      };

      await userSettingsStore.updateSettings(updateData);
      successMessage = 'Configurações de notificações atualizadas com sucesso!';
    } catch (error: any) {
      errorMessage = error?.response?.data?.detail || error?.message || 'Erro ao atualizar notificações';
    } finally {
      loading = false;
    }
  }

</script>

<div class="container mx-auto px-4 py-8 max-w-4xl">
  <div class="mb-8">
    <h1 class="text-3xl font-bold text-light-text-primary dark:text-dark-text-primary mb-2">
      Configurações
    </h1>
    <p class="text-light-text-secondary dark:text-dark-text-secondary">
      Gerencie suas preferências e informações da conta
    </p>
  </div>

  {#if successMessage}
    <div
      class="mb-6 p-4 bg-green-100 dark:bg-green-900 border border-green-400 dark:border-green-700 text-green-700 dark:text-green-200 rounded-lg"
    >
      {successMessage}
    </div>
  {/if}

  {#if errorMessage}
    <div
      class="mb-6 p-4 bg-red-100 dark:bg-red-900 border border-red-400 dark:border-red-700 text-red-700 dark:text-red-200 rounded-lg"
    >
      {errorMessage}
    </div>
  {/if}

  <!-- Tabs -->
  <div class="mb-6 border-b border-light-bg-tertiary dark:border-dark-bg-tertiary">
    <nav class="flex space-x-8">
      <button
        class="py-4 px-1 border-b-2 font-medium text-sm transition-colors {activeTab === 'profile'
          ? 'border-light-accent-blue dark:border-dark-accent-blue text-light-accent-blue dark:text-dark-accent-blue'
          : 'border-transparent text-light-text-secondary dark:text-dark-text-secondary hover:text-light-text-primary dark:hover:text-dark-text-primary hover:border-light-bg-tertiary dark:hover:border-dark-bg-tertiary'}"
        on:click={() => {
          activeTab = 'profile';
          clearMessages();
        }}
      >
        Perfil
      </button>
      <button
        class="py-4 px-1 border-b-2 font-medium text-sm transition-colors {activeTab === 'preferences'
          ? 'border-light-accent-blue dark:border-dark-accent-blue text-light-accent-blue dark:text-dark-accent-blue'
          : 'border-transparent text-light-text-secondary dark:text-dark-text-secondary hover:text-light-text-primary dark:hover:text-dark-text-primary hover:border-light-bg-tertiary dark:hover:border-dark-bg-tertiary'}"
        on:click={() => {
          activeTab = 'preferences';
          clearMessages();
        }}
      >
        Preferências
      </button>
      <button
        class="py-4 px-1 border-b-2 font-medium text-sm transition-colors {activeTab === 'notifications'
          ? 'border-light-accent-blue dark:border-dark-accent-blue text-light-accent-blue dark:text-dark-accent-blue'
          : 'border-transparent text-light-text-secondary dark:text-dark-text-secondary hover:text-light-text-primary dark:hover:text-dark-text-primary hover:border-light-bg-tertiary dark:hover:border-dark-bg-tertiary'}"
        on:click={() => {
          activeTab = 'notifications';
          clearMessages();
        }}
      >
        Notificações
      </button>
    </nav>
  </div>

  <!-- Profile Tab -->
  {#if activeTab === 'profile'}
    <Card>
      <h2 class="text-2xl font-semibold text-light-text-primary dark:text-dark-text-primary mb-6">
        Informações do Perfil
      </h2>

      <div class="space-y-6">
        <Input
          label="Email"
          type="email"
          bind:value={profileEmail}
          error={profileErrors.email}
        />

        <Input
          label="Nome de usuário"
          bind:value={profileUsername}
          error={profileErrors.username}
        />

        {#if profileErrors.form}
          <p class="text-sm text-light-accent-red dark:text-dark-accent-red">
            {profileErrors.form}
          </p>
        {/if}

        <Button
          on:click={handleProfileUpdate}
          disabled={loading}
        >
          {loading ? 'Salvando...' : 'Salvar alterações'}
        </Button>
      </div>

      <div class="mt-8 pt-8 border-t border-light-bg-tertiary dark:border-dark-bg-tertiary">
        <h3 class="text-xl font-semibold text-light-text-primary dark:text-dark-text-primary mb-6">
          Alterar Senha
        </h3>

        <div class="space-y-6">
          <Input
            label="Senha atual"
            type="password"
            bind:value={currentPassword}
            error={profileErrors.currentPassword}
          />

          <Input
            label="Nova senha"
            type="password"
            bind:value={newPassword}
            error={profileErrors.newPassword}
          />

          <Input
            label="Confirmar nova senha"
            type="password"
            bind:value={confirmPassword}
            error={profileErrors.confirmPassword}
          />

          <Button
            variant="secondary"
            on:click={handlePasswordChange}
            disabled={loading}
          >
            {loading ? 'Alterando...' : 'Alterar senha'}
          </Button>
        </div>
      </div>
    </Card>
  {/if}

  <!-- Preferences Tab -->
  {#if activeTab === 'preferences'}
    <Card>
      <h2 class="text-2xl font-semibold text-light-text-primary dark:text-dark-text-primary mb-6">
        Preferências
      </h2>

      <div class="space-y-6">
        <Select
          label="Moeda padrão"
          options={CURRENCY_OPTIONS}
          bind:value={currency}
          error={preferencesErrors.currency}
        />

        <Select
          label="Formato de data"
          options={DATE_FORMAT_OPTIONS}
          bind:value={dateFormat}
          error={preferencesErrors.dateFormat}
        />

        <Select
          label="Idioma"
          options={LANGUAGE_OPTIONS}
          bind:value={language}
          error={preferencesErrors.language}
        />

        <Select
          label="Tema"
          options={[
            { value: 'light', label: 'Claro' },
            { value: 'dark', label: 'Escuro' },
          ]}
          bind:value={theme}
          error={preferencesErrors.theme}
        />

        <Button
          on:click={handlePreferencesUpdate}
          disabled={loading}
        >
          {loading ? 'Salvando...' : 'Salvar preferências'}
        </Button>
      </div>
    </Card>
  {/if}

  <!-- Notifications Tab -->
  {#if activeTab === 'notifications'}
    <Card>
      <h2 class="text-2xl font-semibold text-light-text-primary dark:text-dark-text-primary mb-6">
        Notificações
      </h2>

      <div class="space-y-6">
        <div class="flex items-center justify-between">
          <div>
            <label class="block text-sm font-medium text-light-text-primary dark:text-dark-text-primary mb-1">
              Habilitar notificações
            </label>
            <p class="text-sm text-light-text-secondary dark:text-dark-text-secondary">
              Receba alertas e lembretes sobre suas finanças
            </p>
          </div>
          <label class="relative inline-flex items-center cursor-pointer">
            <input
              type="checkbox"
              class="sr-only peer"
              bind:checked={notificationsEnabled}
              on:change={handleNotificationsUpdate}
            />
            <div
              class="w-11 h-6 bg-light-bg-tertiary dark:bg-dark-bg-tertiary peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-light-accent-blue dark:peer-focus:ring-dark-accent-blue rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-light-accent-blue dark:peer-checked:bg-dark-accent-blue"
            ></div>
          </label>
        </div>
      </div>
    </Card>
  {/if}
</div>

