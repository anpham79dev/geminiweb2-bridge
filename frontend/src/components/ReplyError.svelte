<script lang="ts">
  import type { Attempt } from '../state/attempt.svelte'
  import type { Clipboard } from '../state/clipboard.svelte'

  let { attempt, clipboard }: { attempt: Attempt; clipboard: Clipboard } = $props()
</script>

{#if attempt.error}
  <div class="error" role="alert">
    <pre>{attempt.error}</pre>
    {#if attempt.repairPrompt}
      <button onclick={() => clipboard.copy(attempt.repairPrompt, 'Fix request copied')}>Copy fix request for Gemini</button>
      <details>
        <summary>View request</summary>
        <pre class="code">{attempt.repairPrompt}</pre>
      </details>
    {/if}
  </div>
{/if}
