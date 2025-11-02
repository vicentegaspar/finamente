<!-- Sidebar Component -->
<script lang="ts">
  import { ROUTES } from '../../constants';

  interface Props {
    currentPath: string;
  }

  let { currentPath }: Props = $props();

  // Helper function to check if current path matches menu item
  function isActive(path: string): boolean {
    if (currentPath === path) return true;
    // Handle nested routes (e.g., /transactions/[id] should highlight /transactions)
    if (currentPath.startsWith(path + '/')) return true;
    return false;
  }

  const menuItems = [
    // Core
    { label: 'Dashboard', path: ROUTES.DASHBOARD, icon: '📊' },
    { label: 'Relatórios', path: ROUTES.REPORTS, icon: '📈' },
    { label: 'Carteiras', path: ROUTES.WALLETS, icon: '💼' },
    
    // Transações
    { label: 'Transações', path: ROUTES.TRANSACTIONS, icon: '💰' },
    { label: 'Transações Recorrentes', path: ROUTES.RECURRING_TRANSACTIONS, icon: '🔄' },
    
    // Organização
    { label: 'Categorias', path: ROUTES.CATEGORIES, icon: '📁' },
    { label: 'Subcategorias', path: ROUTES.SUBCATEGORIES, icon: '📂' },
    
    // Passivos
    { label: 'Dívidas', path: ROUTES.DEBTS, icon: '📋' },
    { label: 'Cartões de Crédito', path: ROUTES.CREDIT_CARDS, icon: '💳' },
    { label: 'Empréstimos', path: ROUTES.LOANS, icon: '🏦' },
    { label: 'Contas a Pagar', path: ROUTES.BILLS, icon: '📄' },
    { label: 'Assinaturas', path: ROUTES.SUBSCRIPTIONS, icon: '📺' },
    
    // Ativos
    { label: 'Investimentos', path: ROUTES.INVESTMENTS, icon: '📈' },
    { label: 'Metas de Poupança', path: ROUTES.SAVINGS, icon: '💰' },
    
    // Planejamento
    { label: 'Orçamentos', path: ROUTES.BUDGETS, icon: '📋' },
    { label: 'Fontes de Renda', path: ROUTES.INCOME_SOURCES, icon: '💵' },
    { label: 'Wishlist', path: ROUTES.WISHLIST, icon: '💝' },
    
    // Calendário e Lembretes
    { label: 'Calendário', path: ROUTES.CALENDAR, icon: '📅' },
    { label: 'Lembretes', path: ROUTES.REMINDERS, icon: '⏰' },
    
    // Exportação
    { label: 'Exportar', path: ROUTES.EXPORTS, icon: '📤' },
    
    // Configurações
    { label: 'Configurações', path: ROUTES.SETTINGS, icon: '⚙️' },
  ];
</script>

<aside class="w-64 bg-light-bg-secondary dark:bg-dark-bg-secondary border-r border-light-bg-tertiary dark:border-dark-bg-tertiary h-screen fixed left-0 top-0 overflow-y-auto">
  <div class="p-6">
    <h1 class="text-2xl font-bold text-light-text-primary dark:text-dark-text-primary mb-8">Finamente</h1>
    <nav class="space-y-2">
      {#each menuItems as item}
        <a
          href={item.path}
          class="flex items-center gap-3 px-4 py-3 rounded-lg text-light-text-secondary dark:text-dark-text-secondary hover:bg-light-bg-tertiary dark:hover:bg-dark-bg-tertiary hover:text-light-text-primary dark:hover:text-dark-text-primary transition-colors duration-200"
          class:text-light-accent-blue={isActive(item.path)}
          class:dark:text-dark-accent-blue={isActive(item.path)}
          class:bg-light-bg-tertiary={isActive(item.path)}
          class:dark:bg-dark-bg-tertiary={isActive(item.path)}
        >
          <span class="text-xl">{item.icon}</span>
          <span class="font-medium">{item.label}</span>
        </a>
      {/each}
    </nav>
  </div>
</aside>

