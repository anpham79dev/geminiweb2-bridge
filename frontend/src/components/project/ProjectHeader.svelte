<script lang="ts">
  import type { ProjectDetail } from '../../api'
  import { STATUS_LABEL } from '../../constants'

  interface Props {
    project: ProjectDetail
    closed: boolean
    building: boolean
    onreopen: () => void
    oncancel: () => void
  }
  let { project, closed, building, onreopen, oncancel }: Props = $props()
</script>

<div class="heading">
  <div>
    <h1>{project.name}</h1>
    <p class="muted">{project.prompt}</p>
  </div>
  <span class="tag" role="status">{STATUS_LABEL[project.status]}</span>
  {#if closed}
    <button onclick={onreopen}>Reopen</button>
  {:else}
    <button disabled={building} onclick={oncancel}>Cancel</button>
  {/if}
</div>
