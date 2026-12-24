<script lang="ts">
  import { fileUrl } from '../../api'

  let { versionId, sheets }: { versionId: number; sheets: string[] } = $props()
</script>

<section class="card">
  <h2>Renders</h2>
  {#each sheets as name (name)}
    <a href={fileUrl(versionId, name)} target="_blank">
      <img class="sheet" src={fileUrl(versionId, name)} alt={name} loading="lazy" />
    </a>
  {/each}
</section>
