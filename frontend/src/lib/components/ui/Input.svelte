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
    ...restProps
  }: Props & Record<string, any> = $props();

  // Generate unique ID for accessibility
  const inputId = `input-${Math.random().toString(36).substring(2, 11)}`;
</script>

<div class="w-full">
  {#if label}
    <label for={inputId} class="block text-sm font-medium text-light-text-secondary dark:text-dark-text-secondary mb-1">
      {label}
      {#if required}
        <span class="text-light-accent-red dark:text-dark-accent-red">*</span>
      {/if}
    </label>
  {/if}
  <input
    id={inputId}
    type={type}
    {placeholder}
    value={value ?? ''}
    oninput={(e) => {
      const target = e.currentTarget;
      if (target.type === 'number' || target.type === 'range') {
        value = target.valueAsNumber || 0;
      } else {
        value = target.value;
      }
    }}
    {disabled}
    {required}
    class="w-full px-4 py-2 bg-light-bg-secondary dark:bg-dark-bg-secondary border border-light-bg-tertiary dark:border-dark-bg-tertiary rounded-lg text-light-text-primary dark:text-dark-text-primary placeholder-light-text-tertiary dark:placeholder-dark-text-tertiary focus:outline-none focus:ring-2 focus:ring-light-accent-blue dark:focus:ring-dark-accent-blue focus:border-transparent disabled:opacity-50 disabled:cursor-not-allowed {className}"
    class:border-red-500={!!error}
    {...restProps}
  />
  {#if error}
    <p class="mt-1 text-sm text-light-accent-red dark:text-dark-accent-red">{error}</p>
  {/if}
</div>

