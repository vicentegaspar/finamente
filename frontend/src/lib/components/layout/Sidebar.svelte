<!-- Sidebar Component -->
<script lang="ts">
  import { ROUTES } from '../../constants';

  let currentPath = $state('/');

  const menuItems = [
    { label: 'Dashboard', path: ROUTES.DASHBOARD, icon: '📊' },
    { label: 'Carteiras', path: ROUTES.WALLETS, icon: '💼' },
    { label: 'Transações', path: ROUTES.TRANSACTIONS, icon: '💰' },
    { label: 'Transações Recorrentes', path: ROUTES.RECURRING_TRANSACTIONS, icon: '🔄' },
    { label: 'Categorias', path: ROUTES.CATEGORIES, icon: '📁' },
    { label: 'Subcategorias', path: ROUTES.SUBCATEGORIES, icon: '📂' },
    { label: 'Dívidas', path: ROUTES.DEBTS, icon: '📋' },
    { label: 'Wishlist', path: ROUTES.WISHLIST, icon: '💝' },
    { label: 'Exportar', path: ROUTES.EXPORTS, icon: '📤' },
  ];
</script>

<aside class="w-64 bg-dark-bg-secondary border-r border-dark-bg-tertiary h-screen fixed left-0 top-0 overflow-y-auto">
  <div class="p-6">
    <h1 class="text-2xl font-bold text-dark-text-primary mb-8">Finamente</h1>
    <nav class="space-y-2">
      {#each menuItems as item}
        <a
          href={item.path}
          class="flex items-center gap-3 px-4 py-3 rounded-lg text-dark-text-secondary hover:bg-dark-bg-tertiary hover:text-dark-text-primary transition-colors duration-200"
          class:text-dark-accent-blue={currentPath === item.path}
          class:bg-dark-bg-tertiary={currentPath === item.path}
        >
          <span class="text-xl">{item.icon}</span>
          <span class="font-medium">{item.label}</span>
        </a>
      {/each}
    </nav>
  </div>
</aside>

