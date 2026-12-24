<script lang="ts">
  import { untrack } from 'svelte'
  import { agentApi, type AgentTurn } from '../api/agent'
  import CommandsEditor from '../components/agent/CommandsEditor.svelte'
  import ExchangePanel from '../components/agent/ExchangePanel.svelte'
  import MessageBox from '../components/agent/MessageBox.svelte'
  import RunPanel from '../components/agent/RunPanel.svelte'
  import TurnCard from '../components/agent/TurnCard.svelte'
  import ErrorText from '../components/ErrorText.svelte'
  import ToggleButtons from '../components/ToggleButtons.svelte'
  import { AGENT_MODES } from '../constants'
  import { AgentSessionState } from '../state/agentSession.svelte'

  let { id }: { id: number } = $props()
  // The app recreates this page for another id
  const view = new AgentSessionState(untrack(() => id))
  const { action, change } = view
  const session = $derived(view.session)
  const run = $derived(session?.run)
  const firstStep = $derived(run?.first_turn ?? Infinity)
</script>

{#snippet turnCard(turn: AgentTurn)}
  <TurnCard
    {turn}
    busy={action.busy || view.running}
    onapprove={(actionId) => change(() => agentApi.approve(actionId))}
    onreject={(actionId, reason) => change(() => agentApi.reject(actionId, reason))}
    onundo={(actionId) => change(() => agentApi.undo(actionId))}
  />
{/snippet}

<div class="conversation">
  {#if session}
    <div class="heading">
      <div>
        <h1>{session.title}</h1>
        <p class="muted">{session.workspace}</p>
      </div>
      <ToggleButtons
        options={AGENT_MODES}
        value={session.mode}
        disabled={action.busy || view.running || session.state === 'reviewing'}
        onselect={(mode) => change(() => agentApi.setMode(view.id, mode))}
      />
    </div>
    {#each session.turns.filter((turn) => turn.number < firstStep) as turn (turn.id)}{@render turnCard(turn)}{/each}
    {#if run}
      <RunPanel {session} {run} busy={action.busy} onchange={change} />
      <details class="steps" open={session.state === 'reviewing' || session.mode !== 'auto'}>
        <summary>All steps of this run</summary>
        {#each session.turns.filter((turn) => turn.number >= firstStep) as turn (turn.id)}{@render turnCard(turn)}{/each}
      </details>
    {/if}
    {#if view.pendingChanges.length > 1 && !view.running}
      <button class="primary" disabled={action.busy} onclick={() => change(() => agentApi.approveChanges(view.id))}>
        Apply all {view.pendingChanges.length} file changes
      </button>
    {/if}
    {#if session.mode === 'auto'}<CommandsEditor workspace={session.workspace} />{/if}
    {#if session.state === 'waiting_reply'}<ExchangePanel {session} onupdated={view.update} />{/if}
    {#if session.state === 'waiting_reply' || session.state === 'waiting_user'}
      <MessageBox
        busy={action.busy}
        extra={session.state === 'waiting_reply'}
        onsend={(text) => change(() => agentApi.send(view.id, text))}
      />
    {/if}
  {/if}
  <ErrorText message={action.error} />
</div>
