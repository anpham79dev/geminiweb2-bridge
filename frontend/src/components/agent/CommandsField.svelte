<script lang="ts">
  import type { AllowedCommands } from '../../state/allowedCommands.svelte'

  let { commands }: { commands: AllowedCommands } = $props()
</script>

<label>
  Commands that may run without asking, one per line
  <textarea
    bind:value={commands.text}
    disabled={!commands.workspace}
    rows="3"
    class="code"
    placeholder={commands.workspace ? 'npm test' : 'Choose the project folder first'}
    spellcheck="false"
  ></textarea>
</label>
<p class="muted">
  Only exact matches run. They run with your permissions, including on code Gemini has just written. Leave empty to run nothing.
</p>
