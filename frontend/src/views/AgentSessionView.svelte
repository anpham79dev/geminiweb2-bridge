<script lang="ts">
  import { untrack } from 'svelte'
  import { agentApi } from '../api/agent'
  import ExchangePanel from '../components/agent/ExchangePanel.svelte'
  import MessageBox from '../components/agent/MessageBox.svelte'
  import TurnCard from '../components/agent/TurnCard.svelte'
  import ErrorText from '../components/ErrorText.svelte'
  import { AGENT_MODES } from '../constants'
  import { AgentSessionState } from '../state/agentSession.svelte'

  let { id }: { id: number } = $props()
  // The app recreates this page for another id
  const view = new AgentSessionState(untrack(() => id))
  const { action, change } = view
  const session = $derived(view.session)
</script>

<div class="conversation">
  {#if session}
    <div class="heading">
      <div>
        <h1>{session.title}</h1>
        <p class="muted">{session.workspace}</p>
      </div>
      {#each AGENT_MODES as mode (mode.id)}
        <button
          class={{ active: session.mode === mode.id }}
          aria-pressed={session.mode === mode.id}
          disabled={action.busy || session.state === 'reviewing'}
          onclick={() => change(() => agentApi.setMode(view.id, mode.id))}
        >
          {mode.label}
        </button>
      {/each}
    </div>
    {#each session.turns as turn (turn.id)}
      <TurnCard
        {turn}
        busy={action.busy}
        onapprove={(actionId) => change(() => agentApi.approve(actionId))}
        onreject={(actionId, reason) => change(() => agentApi.reject(actionId, reason))}
        onundo={(actionId) => change(() => agentApi.undo(actionId))}
      />
    {/each}
    {#if view.pendingChanges.length > 1}
      <button class="primary" disabled={action.busy} onclick={() => change(() => agentApi.approveChanges(view.id))}>
        Apply all {view.pendingChanges.length} file changes
      </button>
    {/if}
    {#if session.state === 'waiting_reply'}<ExchangePanel {session} onupdated={view.update} />{/if}
    {#if session.state !== 'reviewing'}
      <MessageBox
        busy={action.busy}
        extra={session.state === 'waiting_reply'}
        onsend={(text) => change(() => agentApi.send(view.id, text))}
      />
    {/if}
  {/if}
  <ErrorText message={action.error} />
</div>
