<script lang="ts">
  import { agentApi, type AgentMode, type AgentSession } from '../../api/agent'
  import { allowNotifications } from '../../notify'
  import { Action } from '../../state/action.svelte'
  import { AllowedCommands } from '../../state/allowedCommands.svelte'
  import ErrorText from '../ErrorText.svelte'
  import CommandsField from './CommandsField.svelte'
  import ExtensionStatus from './ExtensionStatus.svelte'

  let { recent, oncreated }: { recent: string[]; oncreated: (session: AgentSession) => void } = $props()
  const action = new Action()
  const commands = new AllowedCommands()
  let workspace = $state('')
  let mode = $state<AgentMode>('auto')
  let message = $state('')
  const auto = $derived(mode === 'auto')

  const loadCommands = () => action.run(() => commands.load(workspace.trim()))

  function create(event: SubmitEvent) {
    event.preventDefault()
    if (auto) allowNotifications()
    action.run(async () => {
      const folder = workspace.trim()
      if (auto && commands.workspace === folder) await commands.save()
      oncreated(await agentApi.create({ workspace: folder, mode, message: message.trim() }))
    })
  }
</script>

<form class="card" onsubmit={create}>
  <h2>New task</h2>
  <label>
    Project folder
    <input
      bind:value={workspace}
      onchange={loadCommands}
      required
      list="recent"
      placeholder="D:\Code\my-app"
      spellcheck="false"
    />
  </label>
  <datalist id="recent">{#each recent as path (path)}<option value={path}></option>{/each}</datalist>
  <label>
    Mode
    <select bind:value={mode}>
      <option value="auto">Auto: work alone, show the result</option>
      <option value="edit">Edit: you approve each change and command</option>
      <option value="ask">Ask: only read code and answer</option>
    </select>
  </label>
  <label>
    What do you want to do?
    <textarea bind:value={message} required rows="5" placeholder="Add pagination to the product list API"></textarea>
  </label>
  {#if auto}
    <CommandsField {commands} />
    <ExtensionStatus />
  {/if}
  <button class="primary" disabled={action.busy}>Start</button>
  <ErrorText message={action.error} />
</form>
