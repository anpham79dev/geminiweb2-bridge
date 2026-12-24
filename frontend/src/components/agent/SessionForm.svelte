<script lang="ts">
  import { agentApi, type AgentMode, type AgentSession } from '../../api/agent'
  import { Action } from '../../state/action.svelte'
  import ErrorText from '../ErrorText.svelte'

  let { recent, oncreated }: { recent: string[]; oncreated: (session: AgentSession) => void } = $props()
  const action = new Action()
  let workspace = $state('')
  let mode = $state<AgentMode>('edit')
  let message = $state('')

  function create(event: SubmitEvent) {
    event.preventDefault()
    const body = { workspace: workspace.trim(), mode, message: message.trim() }
    action.run(async () => oncreated(await agentApi.create(body)))
  }
</script>

<form class="card" onsubmit={create}>
  <h2>New task</h2>
  <label>
    Project folder
    <input bind:value={workspace} required list="recent" placeholder="D:\Code\my-app" spellcheck="false" />
  </label>
  <datalist id="recent">{#each recent as path (path)}<option value={path}></option>{/each}</datalist>
  <label>
    Mode
    <select bind:value={mode}>
      <option value="edit">Edit: read and edit code, run commands</option>
      <option value="ask">Ask: only read code and answer</option>
    </select>
  </label>
  <label>
    What do you want to do?
    <textarea bind:value={message} required rows="5" placeholder="Add pagination to the product list API"></textarea>
  </label>
  <button class="primary" disabled={action.busy}>Start</button>
  <ErrorText message={action.error} />
</form>
