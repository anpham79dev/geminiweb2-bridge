<script lang="ts">
  import { agentApi, type AgentSessionDetail, type AgentTurn, type AutoRun } from '../../api/agent'
  import { autoApi } from '../../api/auto'
  import { ACTION_LABEL, ACTION_STATUS_LABEL, FILE_CHANGES } from '../../constants'
  import ChangedFiles from './ChangedFiles.svelte'

  interface Props {
    session: AgentSessionDetail
    run: AutoRun
    turns: AgentTurn[]
    busy: boolean
    onchange: (action: () => Promise<AgentSessionDetail>) => Promise<void>
  }
  let { session, run, turns, busy, onchange }: Props = $props()

  let kept = $state<string[]>([])
  const actions = $derived(turns.flatMap((turn) => turn.actions))
  const commands = $derived(actions.filter((a) => a.type === 'run_command'))
  const changes = $derived(actions.filter((a) => FILE_CHANGES.includes(a.type) && a.status === 'done'))

  const undoAll = () =>
    onchange(async () => {
      kept = (await autoApi.undoAll(session.id)).kept
      return agentApi.session(session.id)
    })
</script>

{#if run.has_snapshot}
  {#key changes.length}<ChangedFiles id={session.id} />{/key}
{:else if changes.length}
  <h3>Files</h3>
  <ul>
    {#each changes as action (action.id)}<li>{ACTION_LABEL[action.type]} <code>{action.payload.path}</code></li>{/each}
  </ul>
{/if}
{#if commands.length}
  <h3>Commands</h3>
  <ul>
    {#each commands as action (action.id)}
      <li>
        <code>{action.payload.command}</code>
        <span class="tag">{ACTION_STATUS_LABEL[action.status]}</span>
        {#if action.status === 'skipped'}<span class="muted">{action.result}</span>{/if}
      </li>
    {/each}
  </ul>
{/if}
{#if changes.length}
  <button disabled={busy} onclick={undoAll}>Undo all file changes since this run started</button>
  <p class="muted">Other effects of commands, such as installed packages or changed data, cannot be undone.</p>
{/if}
{#if kept.length}<p class="warning">Changed again since, so left as they are: {kept.join(', ')}</p>{/if}
