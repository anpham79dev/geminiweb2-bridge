<script lang="ts">
  import type { Stage } from '../../api'
  import { STAGES } from '../../constants'

  let { stage, disabled, onchange }: { stage: Stage; disabled: boolean; onchange: (stage: Stage) => void } = $props()
</script>

<div class="tabs">
  {#each STAGES as item, index (item.id)}
    <button class={{ active: stage === item.id }} aria-pressed={stage === item.id} {disabled} onclick={() => onchange(item.id)}>
      {index + 1}. {item.label}
    </button>
  {/each}
</div>
