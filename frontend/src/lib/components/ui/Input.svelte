<!-- Input Component -->
<script lang="ts">
  interface Props {
    label?: string;
    type?: string;
    placeholder?: string;
    value?: string | number;
    error?: string;
    disabled?: boolean;
    required?: boolean;
    class?: string;
  }

  let {
    label,
    type = 'text',
    placeholder,
    value = $bindable(),
    error,
    disabled = false,
    required = false,
    class: className = '',
  }: Props = $props();
</script>

<div class="w-full">
  {#if label}
    <label class="block text-sm font-medium text-dark-text-secondary mb-1">
      {label}
      {#if required}
        <span class="text-dark-accent-red">*</span>
      {/if}
    </label>
  {/if}
  <input
    type={type}
    {placeholder}
    bind:value
    {disabled}
    {required}
    class="w-full px-4 py-2 bg-dark-bg-secondary border border-dark-bg-tertiary rounded-lg text-dark-text-primary placeholder-dark-text-tertiary focus:outline-none focus:ring-2 focus:ring-dark-accent-blue focus:border-transparent disabled:opacity-50 disabled:cursor-not-allowed {className}"
    class:border-red-500={!!error}
    {...$$restProps}
  />
  {#if error}
    <p class="mt-1 text-sm text-dark-accent-red">{error}</p>
  {/if}
</div>

