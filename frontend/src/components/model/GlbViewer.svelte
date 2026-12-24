<script lang="ts">
  import { onMount } from 'svelte'
  import { ModelStage } from '../../three/ModelStage'
  import ErrorText from '../ErrorText.svelte'

  let { url }: { url: string } = $props()
  let host: HTMLDivElement
  let stage = $state.raw<ModelStage>()
  let wireframe = $state(false)
  let error = $state('')

  async function load(viewer: ModelStage, source: string) {
    error = ''
    try {
      await viewer.load(source)
    } catch {
      // Ignore a failure of a model the user has already left
      if (source === url) error = 'Could not open the GLB file'
    }
  }

  onMount(() => {
    try {
      stage = new ModelStage(host)
    } catch {
      error = 'The browser does not support WebGL'
    }
    return () => stage?.dispose()
  })
  $effect(() => {
    if (stage) load(stage, url)
  })
  $effect(() => stage?.setWireframe(wireframe))
</script>

<div class="viewer">
  <div bind:this={host} class="viewer-canvas"></div>
  <label class="viewer-toggle"><input bind:checked={wireframe} type="checkbox" /> Wireframe</label>
  <ErrorText message={error} />
</div>
