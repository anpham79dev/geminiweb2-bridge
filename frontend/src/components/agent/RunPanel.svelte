<script lang="ts">
  import type { AgentSessionDetail, AutoRun } from '../../api/agent'
  import { autoApi } from '../../api/auto'
  import { RUN_REASON, RUN_STATUS_LABEL } from '../../constants'
  import RunResult from './RunResult.svelte'

  interface Props {
    session: AgentSessionDetail
    run: AutoRun
    busy: boolean
    onchange: (action: () => Promise<AgentSessionDetail>) => Promise<void>
  }
  let { session, run, busy, onchange }: Props = $props()

  const turns = $derived(session.turns.filter((turn) => turn.number >= run.first_turn))
  const answer = $derived(turns.filter((turn) => turn.reply_status).at(-1)?.reply_message)
  const running = $derived(run.status === 'running')
  const resume = (sendAgain: boolean) => onchange(() => autoApi.resume(session.id, sendAgain))
</script>

<section class="card run run-{run.status}">
  <div class="action-head">
    <h2 role="status">{RUN_STATUS_LABEL[run.status]}{running && run.phase === 'review' ? ': checking its own changes' : ''}</h2>
    <span class="tag">{run.sends} of at most {run.max_sends} messages</span>
  </div>
  {#if turns[0]?.user_message}<p class="message muted">{turns[0].user_message}</p>{/if}
  {#if run.reason}<p class="warning">{RUN_REASON[run.reason] ?? run.reason}</p>{/if}
  {#if run.detail}
    <details>
      <summary>Details</summary>
      <pre class="code">{run.detail}</pre>
    </details>
  {/if}
  {#if running && !run.extension_online}<p class="warning">{RUN_REASON.extension_lost}</p>{/if}
  {#if answer}<p class="message">{answer}</p>{/if}
  <div class="actions">
    {#if run.status === 'paused'}
      <button class="primary" disabled={busy} onclick={() => resume(false)}>
        {run.maybe_sent ? 'Look for the reply' : 'Resume'}
      </button>
      {#if run.maybe_sent}<button disabled={busy} onclick={() => resume(true)}>Send the message again</button>{/if}
    {/if}
    {#if run.status === 'locked'}
      <button disabled={busy} onclick={() => onchange(() => autoApi.unlock(session.id))}>I have checked Gemini, unlock</button>
    {/if}
    {#if running || run.status === 'paused'}
      <button disabled={busy} onclick={() => onchange(() => autoApi.stop(session.id))}>Stop</button>
    {/if}
  </div>
  {#if !running}
    {#key `${run.id} ${run.status} ${turns.length}`}<RunResult {session} {run} {turns} {busy} {onchange} />{/key}
  {/if}
</section>
