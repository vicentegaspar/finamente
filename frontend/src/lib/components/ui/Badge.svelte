<!-- Badge Component -->
<script lang="ts">
  interface Props {
    variant?: 'success' | 'warning' | 'danger' | 'info' | 'default';
    class?: string;
  }

  let {
    variant = 'default',
    class: className = '',
  }: Props = $props();

  const variantClasses = {
    success: 'bg-green-500/20 text-dark-accent-green border-green-500/50',
    warning: 'bg-yellow-500/20 text-yellow-400 border-yellow-500/50',
    danger: 'bg-dark-accent-red/20 text-dark-accent-red border-dark-accent-red/50',
    info: 'bg-dark-accent-blue/20 text-dark-accent-blue border-dark-accent-blue/50',
    default: 'bg-dark-bg-tertiary text-dark-text-secondary border-dark-bg-tertiary',
  };
</script>

<span
  class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border {variantClasses[variant]} {className}"
  {...$$restProps}
>
  <slot />
</span>

