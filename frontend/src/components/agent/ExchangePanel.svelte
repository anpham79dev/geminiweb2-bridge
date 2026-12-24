<script lang="ts">
  import type { AgentSessionDetail } from '../../api/agent'
  import { AgentExchange } from '../../state/agentExchange.svelte'
  import ReplyError from '../ReplyError.svelte'

  interface Props {
    session: AgentSessionDetail
    onupdated: (session: AgentSessionDetail) => void
  }
  let { session, onupdated }: Props = $props()

  const exchange = new AgentExchange(
    () => session,
    (next) => onupdated(next),
  )
  const { attempt, clipboard } = exchange

  function submit(event: SubmitEvent) {
    event.preventDefault()
    exchange.submit()
  }
</script>

<section class="card exchange">
  <h2>Send to Gemini</h2>
  {#if session.turns.length > 1}
    <label class="inline">
      <input bind:checked={exchange.fresh} type="checkbox" /> I opened a new Gemini chat (resend the full context)
    </label>
  {/if}
  <div class="actions">
    <button class="primary" disabled={attempt.busy} onclick={exchange.copyPrompt}>1. Copy prompt</button>
    <a class="button" href="https://gemini.google.com/app" target="_blank" rel="noopener">Open Gemini</a>
    <span class="muted" role="status">{clipboard.message}</span>
  </div>
  {#if exchange.prompt}
    <details>
      <summary>View prompt</summary>
      <textarea value={exchange.prompt} readonly rows="12" class="code" aria-label="Prompt"></textarea>
    </details>
  {/if}
  <form onsubmit={submit}>
    <label>2. Paste reply<textarea bind:value={exchange.reply} rows="5" required class="code"></textarea></label>
    <button class="primary" disabled={attempt.busy || !exchange.reply.trim()}>Submit reply</button>
  </form>
  <ReplyError {attempt} {clipboard} />
</section>
