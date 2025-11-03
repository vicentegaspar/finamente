<!-- Badge Component -->
<script lang="ts">
  interface Props {
    variant?: 'success' | 'warning' | 'danger' | 'info' | 'default';
    class?: string;
  }

  let {
    variant = 'default',
    class: className = '',
    ...restProps
  }: Props & Record<string, any> = $props();

  const variantClasses = {
    success: 'bg-green-500/20 text-light-accent-green dark:text-dark-accent-green border-green-500/50',
    warning: 'bg-yellow-500/20 text-yellow-600 dark:text-yellow-400 border-yellow-500/50',
    danger: 'bg-light-accent-red/20 dark:bg-dark-accent-red/20 text-light-accent-red dark:text-dark-accent-red border-light-accent-red/50 dark:border-dark-accent-red/50',
    info: 'bg-light-accent-blue/20 dark:bg-dark-accent-blue/20 text-light-accent-blue dark:text-dark-accent-blue border-light-accent-blue/50 dark:border-dark-accent-blue/50',
    default: 'bg-light-bg-tertiary dark:bg-dark-bg-tertiary text-light-text-secondary dark:text-dark-text-secondary border-light-bg-tertiary dark:border-dark-bg-tertiary',
  };
</script>

<span
  class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border {variantClasses[variant]} {className}"
  {...restProps}
>
  <slot />
</span>

