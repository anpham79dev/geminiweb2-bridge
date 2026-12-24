<script lang="ts">
  import type { PromptKind } from '../../api'

  interface Props {
    kind: PromptKind
    canRevise: boolean
    canCritic: boolean
  }
  let { kind = $bindable(), canRevise, canCritic }: Props = $props()

  const options = $derived<{ id: PromptKind; label: string; enabled: boolean }[]>([
    { id: 'initial', label: 'First turn', enabled: true },
    { id: 'revision', label: 'Revision', enabled: canRevise },
    { id: 'critic', label: 'Score', enabled: canCritic },
  ])
</script>

<div class="tabs">
  {#each options as option (option.id)}
    <button
      class={{ active: kind === option.id }}
      aria-pressed={kind === option.id}
      disabled={!option.enabled}
      onclick={() => (kind = option.id)}
    >
      {option.label}
    </button>
  {/each}
</div>
