<script lang="ts">
  import type { Stage } from '../../api'
  import { STAGES } from '../../constants'
  import ToggleButtons from '../ToggleButtons.svelte'

  let { stage, disabled, onchange }: { stage: Stage; disabled: boolean; onchange: (stage: Stage) => void } = $props()
  const options = STAGES.map(({ id, label }, index) => ({ id, label: `${index + 1}. ${label}` }))
</script>

<div class="tabs"><ToggleButtons {options} value={stage} {disabled} onselect={onchange} /></div>
