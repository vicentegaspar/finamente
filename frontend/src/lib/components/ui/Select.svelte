<!-- Select Component -->
<script lang="ts">
  interface Props {
    label?: string;
    value?: string | number;
    options: Array<{ value: string | number; label: string }>;
    placeholder?: string;
    error?: string;
    disabled?: boolean;
    required?: boolean;
    class?: string;
  }

  let {
    label,
    value = $bindable(),
    options,
    placeholder = 'Selecione...',
    error,
    disabled = false,
    required = false,
    class: className = '',
    ...restProps
  }: Props & Record<string, any> = $props();

  // Generate unique ID for accessibility
  const selectId = `select-${Math.random().toString(36).substring(2, 11)}`;
</script>

<div class="w-full">
  {#if label}
    <label for={selectId} class="block text-sm font-medium text-light-text-secondary dark:text-dark-text-secondary mb-1">
      {label}
      {#if required}
        <span class="text-light-accent-red dark:text-dark-accent-red">*</span>
      {/if}
    </label>
  {/if}
  <select
    id={selectId}
    bind:value
    {disabled}
    {required}
    class="w-full px-4 py-2 bg-light-bg-secondary dark:bg-dark-bg-secondary border border-light-bg-tertiary dark:border-dark-bg-tertiary rounded-lg text-light-text-primary dark:text-dark-text-primary focus:outline-none focus:ring-2 focus:ring-light-accent-blue dark:focus:ring-dark-accent-blue focus:border-transparent disabled:opacity-50 disabled:cursor-not-allowed {className}"
    class:border-red-500={!!error}
    {...restProps}
  >
    {#if placeholder}
      <option value="">{placeholder}</option>
    {/if}
    {#each options as option}
      <option value={option.value}>{option.label}</option>
    {/each}
  </select>
  {#if error}
    <p class="mt-1 text-sm text-light-accent-red dark:text-dark-accent-red">{error}</p>
  {/if}
</div>

