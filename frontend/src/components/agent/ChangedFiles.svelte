<script lang="ts">
  import { untrack } from 'svelte'
  import { autoApi, type ChangedFile } from '../../api/auto'
  import { FILE_STATUS_LABEL } from '../../constants'
  import { Action } from '../../state/action.svelte'
  import ErrorText from '../ErrorText.svelte'
  import DiffView from './DiffView.svelte'

  let { id }: { id: number } = $props()
  const action = new Action()
  let files = $state.raw<ChangedFile[]>([])
  let selected = $state<string[]>([])

  action.run(async () => {
    files = await autoApi.changes(untrack(() => id))
  })

  const restore = () =>
    action.run(async () => {
      files = await autoApi.restore(id, selected)
      selected = []
    })
</script>

{#if files.length}
  <h3>Changed files compared to before the run</h3>
  {#each files as file (file.path)}
    <div class="changed-file">
      <input type="checkbox" bind:group={selected} value={file.path} aria-label="Select {file.path}" />
      <details>
        <summary>
          <code>{file.path}</code>
          <span class="muted">{FILE_STATUS_LABEL[file.status]}{file.by_gemini ? '' : ', not by an edit from Gemini (a command, or you)'}</span>
        </summary>
        <DiffView diff={file.diff} />
      </details>
    </div>
  {/each}
  {#if selected.length}
    <button disabled={action.busy} onclick={restore}>
      Put {selected.length} selected {selected.length === 1 ? 'file' : 'files'} back to how they were before the run
    </button>
  {/if}
{/if}
<ErrorText message={action.error} />
