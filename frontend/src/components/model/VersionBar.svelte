<script lang="ts">
  import type { Version } from '../../api'

  interface Props {
    versions: Version[]
    selectedId: number | null
    bestId: number | null
    onselect: (id: number) => void
  }
  let { versions, selectedId, bestId, onselect }: Props = $props()

  function summary(version: Version) {
    if (version.status !== 'ready') return version.status
    return version.critic_score === null ? `${version.score}` : `${version.score} / ${version.critic_score}`
  }
</script>

<section class="card">
  <div class="versions">
    {#each versions as version (version.id)}
      <button
        class={{ active: version.id === selectedId }}
        aria-pressed={version.id === selectedId}
        onclick={() => onselect(version.id)}
      >
        v{version.number}
        {#if version.id === bestId}<span title="Best of the current stage">★</span>{/if}
        {#if version.approved}<span title="Approved">✓</span>{/if}
        <small>{summary(version)}</small>
      </button>
    {/each}
  </div>
  <p class="muted">Score from code checks / score from Gemini. ★ marks the best version of the current stage.</p>
</section>
