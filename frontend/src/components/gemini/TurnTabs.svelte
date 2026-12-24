<script lang="ts">
  import type { PromptKind } from '../../api'
  import ToggleButtons from '../ToggleButtons.svelte'

  interface Props {
    kind: PromptKind
    canRevise: boolean
    canCritic: boolean
  }
  let { kind = $bindable(), canRevise, canCritic }: Props = $props()

  const options = $derived<{ id: PromptKind; label: string; disabled?: boolean }[]>([
    { id: 'initial', label: 'First turn' },
    { id: 'revision', label: 'Revision', disabled: !canRevise },
    { id: 'critic', label: 'Score', disabled: !canCritic },
  ])
</script>

<div class="tabs"><ToggleButtons {options} value={kind} onselect={(id) => (kind = id)} /></div>
