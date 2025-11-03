<!-- Theme Toggle Component -->
<script lang="ts">
  import { themeStore } from '$lib/stores';
  
  let theme = $derived($themeStore);
  
  function toggleTheme() {
    themeStore.toggle();
  }
</script>

<button
  type="button"
  on:click={toggleTheme}
  class="p-2 rounded-lg bg-light-bg-tertiary dark:bg-dark-bg-tertiary hover:bg-light-bg-secondary dark:hover:bg-dark-bg-secondary transition-colors duration-200 text-light-text-primary dark:text-dark-text-primary"
  title={theme === 'dark' ? 'Mudar para tema claro' : 'Mudar para tema escuro'}
  aria-label={theme === 'dark' ? 'Mudar para tema claro' : 'Mudar para tema escuro'}
>
  {#if theme === 'dark'}
    <!-- Sun icon for light mode -->
    <svg
      xmlns="http://www.w3.org/2000/svg"
      class="h-5 w-5"
      viewBox="0 0 20 20"
      fill="currentColor"
    >
      <path
        fill-rule="evenodd"
        d="M10 2a1 1 0 011 1v1a1 1 0 11-2 0V3a1 1 0 011-1zm4 8a4 4 0 11-8 0 4 4 0 018 0zm-.464 4.95l.707.707a1 1 0 001.414-1.414l-.707-.707a1 1 0 00-1.414 1.414zm2.637-.536a1 1 0 001.415 0l.707-.707a1 1 0 00-1.414-1.415l-.707.707a1 1 0 000 1.415zM17 11a1 1 0 100-2h-1a1 1 0 100 2h1zm-7 4a1 1 0 011 1v1a1 1 0 11-2 0v-1a1 1 0 011-1zM5.05 6.464A1 1 0 106.464 5.05l-.708-.707a1 1 0 00-1.414 1.414l.707.707zm1.414 8.486l-.707.707a1 1 0 01-1.414-1.414l.707-.707a1 1 0 011.414 1.414zM4 11a1 1 0 100-2H3a1 1 0 000 2h1z"
        clip-rule="evenodd"
      />
    </svg>
  {:else}
    <!-- Moon icon for dark mode -->
    <svg
      xmlns="http://www.w3.org/2000/svg"
      class="h-5 w-5"
      viewBox="0 0 20 20"
      fill="currentColor"
    >
      <path d="M17.293 13.293A8 8 0 016.707 2.707a8.001 8.001 0 1010.586 10.586z" />
    </svg>
  {/if}
</button>

