<!-- Loading Component -->
<script lang="ts">
  interface Props {
    size?: 'sm' | 'md' | 'lg';
    class?: string;
  }

  let {
    size = 'md',
    class: className = '',
  }: Props = $props();

  const sizeClasses = {
    sm: 'w-4 h-4',
    md: 'w-8 h-8',
    lg: 'w-12 h-12',
  };
</script>

<div class="flex items-center justify-center {className}">
  <div
    class="border-4 border-dark-bg-tertiary border-t-dark-accent-blue rounded-full animate-spin {sizeClasses[size]}"
  ></div>
</div>

