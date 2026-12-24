<script lang="ts">
  import { fileUrl, type Version } from '../../api'
  import GlbViewer from './GlbViewer.svelte'

  interface Props {
    version: Version
    candidates: Version[]
    canApprove: boolean
    onapprove: () => void
  }
  let { version, candidates, canApprove, onapprove }: Props = $props()

  let compareId = $state<number | null>(null)
  const others = $derived(candidates.filter((v) => v.id !== version.id))
  const compared = $derived(others.find((v) => v.id === compareId))
</script>

<section class="card">
  <div class="viewers">
    {#each compared ? [version, compared] : [version] as shown}
      <figure>
        <GlbViewer url={fileUrl(shown.id, 'model.glb')} />
        <figcaption>v{shown.number}</figcaption>
      </figure>
    {/each}
  </div>
  <div class="actions">
    {#if others.length}
      <label class="inline">
        Compare with
        <select bind:value={compareId}>
          <option value={null}>None</option>
          {#each others as other (other.id)}<option value={other.id}>v{other.number}</option>{/each}
        </select>
      </label>
    {/if}
    <a class="button" href={fileUrl(version.id, 'model.glb')} download="model_v{version.number}.glb">Download GLB</a>
    {#if canApprove}<button class="primary" onclick={onapprove}>Approve v{version.number}</button>{/if}
  </div>
</section>
