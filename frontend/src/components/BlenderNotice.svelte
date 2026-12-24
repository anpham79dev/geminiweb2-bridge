<script lang="ts">
  import { onMount } from 'svelte'
  import { api } from '../api'

  let missing = $state(false)
  onMount(async () => {
    missing = await api.health().then(
      (h) => !h.blender,
      () => false,
    )
  })
</script>

{#if missing}
  <p class="banner" role="alert">
    Blender mode needs Blender 4.5 LTS. Without it you can still create prompts but cannot build models.
  </p>
{/if}
