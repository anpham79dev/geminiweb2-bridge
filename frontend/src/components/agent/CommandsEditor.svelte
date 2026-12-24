<script lang="ts">
  import { untrack } from 'svelte'
  import { Action } from '../../state/action.svelte'
  import { AllowedCommands } from '../../state/allowedCommands.svelte'
  import ErrorText from '../ErrorText.svelte'
  import CommandsField from './CommandsField.svelte'

  let { workspace }: { workspace: string } = $props()
  const action = new Action()
  const commands = new AllowedCommands()
  action.run(() => commands.load(untrack(() => workspace)))
</script>

<details class="card">
  <summary>Allowed commands</summary>
  <CommandsField {commands} />
  <button disabled={action.busy || !commands.workspace} onclick={() => action.run(commands.save)}>Save</button>
  <ErrorText message={action.error} />
</details>
