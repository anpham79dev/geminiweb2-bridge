<script lang="ts">
  import type { ProjectDetail, Version } from '../../api'
  import { GeminiTurn } from '../../state/geminiTurn.svelte'
  import ReplyError from '../ReplyError.svelte'
  import PromptAttachments from './PromptAttachments.svelte'
  import TurnTabs from './TurnTabs.svelte'

  interface Props {
    project: ProjectDetail
    version: Version | null
    onupdated: (project: ProjectDetail) => void
  }
  let { project, version, onupdated }: Props = $props()

  const turn = new GeminiTurn({
    project: () => project,
    version: () => version,
    onUpdated: (next) => onupdated(next),
  })
  const { attempt, clipboard } = turn

  function submit(event: SubmitEvent) {
    event.preventDefault()
    turn.submit()
  }
</script>

<section class="card">
  <h2>Gemini</h2>
  <TurnTabs bind:kind={turn.kind} canRevise={turn.canRevise} canCritic={turn.canCritic} />
  {#if turn.kind === 'critic'}
    <p class="muted">Open a new chat so Gemini does not favor its own work.</p>
  {:else if turn.kind === 'revision'}
    <p class="muted">Continue revising from v{version?.number}.</p>
  {/if}

  {#if turn.kind !== 'critic'}
    <label>
      Your feedback
      <textarea
        bind:value={turn.note}
        rows="2"
        maxlength="5000"
        placeholder="Tilt the backrest more, curve the rear legs more"
      ></textarea>
    </label>
  {/if}
  <button class="primary" onclick={turn.makePrompt}>1. Create and copy prompt</button>
  <span class="muted" role="status"> {clipboard.message}</span>

  {#if turn.bundle}
    <details>
      <summary>View prompt</summary>
      <textarea value={turn.bundle.text} readonly rows="10" class="code" aria-label="Prompt"></textarea>
    </details>
    {#if turn.bundle.attachments.length}<PromptAttachments attachments={turn.bundle.attachments} />{/if}
  {/if}

  <form onsubmit={submit}>
    <label>
      {turn.bundle?.attachments.length ? '3' : '2'}. Paste Gemini's reply
      <textarea bind:value={turn.reply} rows="6" required class="code"></textarea>
    </label>
    <button class="primary" disabled={attempt.busy || !turn.reply.trim()}>
      {turn.kind === 'critic' ? 'Save score' : 'Check and build'}
    </button>
  </form>

  <ReplyError {attempt} {clipboard} />
</section>
