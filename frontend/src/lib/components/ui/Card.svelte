<!-- Card Component -->
<script lang="ts">
  interface Props {
    class?: string;
    hover?: boolean;
  }

  let {
    class: className = '',
    hover = false,
  }: Props = $props();
</script>

<div
  class="bg-dark-bg-secondary rounded-lg p-6 shadow-lg border border-dark-bg-tertiary {hover ? 'hover:shadow-xl transition-shadow duration-200' : ''} {className}"
  {...$$restProps}
>
  <slot />
</div>

