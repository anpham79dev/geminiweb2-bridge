<script lang="ts">
  import BlenderNotice from './components/BlenderNotice.svelte'
  import ErrorText from './components/ErrorText.svelte'
  import { router } from './router.svelte'
  import AgentHome from './views/AgentHome.svelte'
  import AgentSessionView from './views/AgentSessionView.svelte'

  const LOAD_ERROR = 'Could not load this page. Check that the backend is running, then reload.'
  const route = $derived(router.route)
  const id = $derived('id' in route ? route.id : 0)
  const blender = $derived(route.page === 'models' || route.page === 'project')
</script>

<header class="topbar">
  <strong>Gemini Bridge</strong>
  <nav>
    <a href="#/" class={{ current: !blender }} aria-current={route.page === 'agent' ? 'page' : undefined}>Agent code</a>
    <a href="#/blender" class={{ current: blender }} aria-current={route.page === 'models' ? 'page' : undefined}>Blender</a>
  </nav>
</header>
{#if blender}<BlenderNotice />{/if}
<main>
  {#key route}
    {#if route.page === 'agent'}
      <AgentHome />
    {:else if route.page === 'session'}
      <AgentSessionView {id} />
    {:else if route.page === 'models'}
      {#await import('./views/ProjectList.svelte') then { default: ProjectList }}
        <ProjectList />
      {:catch}
        <ErrorText message={LOAD_ERROR} />
      {/await}
    {:else}
      <!-- Loads only when opened, because Three.js is heavy -->
      {#await import('./views/ProjectView.svelte') then { default: ProjectView }}
        <ProjectView {id} />
      {:catch}
        <ErrorText message={LOAD_ERROR} />
      {/await}
    {/if}
  {/key}
</main>
