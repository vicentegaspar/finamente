<!-- Button Component -->
<script lang="ts">
  interface Props {
    variant?: 'primary' | 'secondary' | 'danger' | 'ghost';
    size?: 'sm' | 'md' | 'lg';
    disabled?: boolean;
    type?: 'button' | 'submit' | 'reset';
    class?: string;
  }

  let {
    variant = 'primary',
    size = 'md',
    disabled = false,
    type = 'button',
    class: className = '',
  }: Props = $props();

  const variantClasses = {
    primary: 'bg-dark-accent-blue hover:bg-blue-600 text-white',
    secondary: 'bg-dark-bg-tertiary hover:bg-dark-bg-secondary text-dark-text-primary',
    danger: 'bg-dark-accent-red hover:bg-red-600 text-white',
    ghost: 'bg-transparent hover:bg-dark-bg-tertiary text-dark-text-primary',
  };

  const sizeClasses = {
    sm: 'px-3 py-1.5 text-sm',
    md: 'px-4 py-2 text-base',
    lg: 'px-6 py-3 text-lg',
  };
</script>

<button
  type={type}
  disabled={disabled}
  class="rounded-lg font-medium transition-colors duration-200 disabled:opacity-50 disabled:cursor-not-allowed {variantClasses[variant]} {sizeClasses[size]} {className}"
  {...$$restProps}
>
  <slot />
</button>

