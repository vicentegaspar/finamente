<!-- Card Component -->
<script lang="ts">
  interface Props {
    class?: string;
    hover?: boolean;
  }

  let {
    class: className = '',
    hover = false,
    ...restProps
  }: Props & Record<string, any> = $props();
</script>

<div
  class="bg-light-bg-secondary dark:bg-dark-bg-secondary rounded-lg p-6 shadow-lg border border-light-bg-tertiary dark:border-dark-bg-tertiary {hover ? 'hover:shadow-xl transition-shadow duration-200' : ''} {className}"
  {...restProps}
>
  <slot />
</div>

