<script lang="ts">
  import { api, type ProjectDetail } from '../../api'
  import { Action } from '../../state/action.svelte'
  import ErrorText from '../ErrorText.svelte'

  let { project, onupdated }: { project: ProjectDetail; onupdated: (project: ProjectDetail) => void } = $props()

  const action = new Action()
  let files = $state<FileList>()
  let height = $state(1)
  let triangles = $state(100000)
  const file = $derived(files?.[0])

  function submit(event: SubmitEvent) {
    event.preventDefault()
    action.run(async () => {
      if (file) onupdated(await api.uploadGlb(project.id, file, height, triangles))
    })
  }
</script>

<form class="card" onsubmit={submit}>
  <h2>Import GLB</h2>
  <p class="muted">
    Create the model in Tripo or Hunyuan 3D, then upload it. Blender will scale it, place it on the floor and reduce the
    polygon count.
  </p>
  <label>GLB file<input type="file" accept=".glb" required bind:files /></label>
  <label>Height (m)<input bind:value={height} type="number" min="0.001" max="1000" step="any" required /></label>
  <label>Maximum triangles<input bind:value={triangles} type="number" min="100" max="2000000" required /></label>
  <button class="primary" disabled={action.busy || !file}>Upload and process</button>
  <ErrorText message={action.error} />
</form>
