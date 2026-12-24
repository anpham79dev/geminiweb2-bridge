<script lang="ts">
  import { api, fileUrl, type ProjectDetail } from '../../api'
  import { CONCEPT_STATUSES } from '../../constants'
  import { Action } from '../../state/action.svelte'
  import { Clipboard } from '../../state/clipboard.svelte'
  import ErrorText from '../ErrorText.svelte'

  let { project, onupdated }: { project: ProjectDetail; onupdated: (project: ProjectDetail) => void } = $props()

  const action = new Action()
  const clipboard = new Clipboard()
  let promptText = $state('')
  const latest = $derived(project.versions.filter((v) => v.kind === 'concept').at(-1))
  const pending = $derived(CONCEPT_STATUSES.includes(project.status))

  const change = (request: () => Promise<ProjectDetail>) => action.run(async () => onupdated(await request()))
  const skip = () => change(() => api.action(project.id, 'skip-concept'))

  const copyPrompt = () =>
    action.run(async () => {
      promptText = (await api.prompt(project.id, 'concept', null, '')).text
      await clipboard.copy(promptText)
    })

  function upload(event: Event & { currentTarget: HTMLInputElement }) {
    const input = event.currentTarget
    const file = input.files?.[0]
    input.value = ''
    if (file) change(() => api.uploadConcept(project.id, file))
  }
</script>

<section class="card">
  <h2>Concept</h2>
  {#if latest}
    <a href={fileUrl(latest.id, 'concept.png')} target="_blank">
      <img class="concept" src={fileUrl(latest.id, 'concept.png')} alt="Concept v{latest.number}" />
    </a>
  {/if}
  {#if pending}
    <button disabled={action.busy} onclick={copyPrompt}>Copy image prompt</button>
    <span class="muted" role="status"> {clipboard.message}</span>
    {#if promptText}<textarea value={promptText} readonly rows="4" class="code" aria-label="Image prompt"></textarea>{/if}
    <label>Upload image<input type="file" accept="image/png,image/jpeg,image/webp" onchange={upload} /></label>
    <div class="actions">
      {#if latest && project.status === 'waiting_concept_approval'}
        <button class="primary" disabled={action.busy} onclick={() => change(() => api.decide(project.id, latest.id, true))}>
          Approve concept v{latest.number}
        </button>
      {/if}
      <button disabled={action.busy} onclick={skip}>Skip concept</button>
    </div>
  {:else if !latest}
    <p class="muted">No concept used.</p>
  {/if}
  <ErrorText message={action.error} />
</section>
