<script lang="ts">
  import { onDestroy, untrack } from 'svelte'
  import { api } from '../api'
  import ErrorText from '../components/ErrorText.svelte'
  import GeminiPanel from '../components/gemini/GeminiPanel.svelte'
  import ModelPanel from '../components/model/ModelPanel.svelte'
  import VersionBar from '../components/model/VersionBar.svelte'
  import ConceptPanel from '../components/project/ConceptPanel.svelte'
  import GlbImport from '../components/project/GlbImport.svelte'
  import ProjectHeader from '../components/project/ProjectHeader.svelte'
  import StageTabs from '../components/project/StageTabs.svelte'
  import { ProjectState } from '../state/project.svelte'

  let { id }: { id: number } = $props()
  // The app recreates this page for another id
  const view = new ProjectState(untrack(() => id))
  const { run, update } = view
  const project = $derived(view.project)
  const selected = $derived(view.selected)
  onDestroy(view.stop)
</script>

<ErrorText message={view.error} />
{#if project}
  <ProjectHeader
    {project}
    closed={view.closed}
    building={view.building}
    onreopen={() => run(() => api.action(view.id, 'reopen'))}
    oncancel={() => run(() => api.action(view.id, 'cancel'))}
  />
  {#if project.kind === 'hard'}
    <StageTabs
      stage={project.stage}
      disabled={!view.editable}
      onchange={(stage) => run(() => api.patch(view.id, { stage }))}
    />
  {/if}
  {#if project.stalled}
    <p class="banner">
      The last three turns brought no improvement. Go back to the best version, give more specific feedback or change stage.
    </p>
  {/if}

  <div class="workspace">
    <div>
      <ConceptPanel {project} onupdated={update} />
      {#if view.conceptDone && view.editable}
        {#if project.kind === 'hard'}
          <GeminiPanel {project} version={selected} onupdated={update} />
        {:else}
          <GlbImport {project} onupdated={update} />
        {/if}
      {/if}
    </div>
    <div>
      {#if view.models.length}
        <VersionBar
          versions={view.models}
          selectedId={view.selectedId}
          bestId={project.best_version_id}
          onselect={(versionId) => (view.selectedId = versionId)}
        />
      {/if}
      {#if selected}
        <ModelPanel
          {project}
          version={selected}
          editable={view.editable}
          onapprove={() => run(() => api.decide(view.id, selected.id, true))}
          onlock={(locked_parts) => run(() => api.patch(view.id, { locked_parts }))}
        />
      {:else}
        <p class="card muted">No model yet. Complete the step on the left to build the first version.</p>
      {/if}
    </div>
  </div>
{/if}
