<script lang="ts">
  import type { AgentAction } from '../../api/agent'
  import { ACTION_LABEL, ACTION_STATUS_LABEL } from '../../constants'
  import DiffView from './DiffView.svelte'

  interface Props {
    action: AgentAction
    busy: boolean
    onapprove: () => void
    onreject: (reason: string) => void
    onundo: () => void
  }
  let { action, busy, onapprove, onreject, onundo }: Props = $props()

  let reason = $state('')
  const pending = $derived(action.status === 'pending')
  const target = $derived(action.payload.path ?? action.payload.command ?? action.payload.text)
  const canUndo = $derived(action.status === 'done' && !!action.diff)
</script>

<div class="action action-{action.status}">
  <div class="action-head">
    <span>{ACTION_LABEL[action.type]}</span>
    <code>{target}</code>
    <span class="tag">{ACTION_STATUS_LABEL[action.status]}</span>
  </div>
  {#if action.payload.reason}<p class="muted">{action.payload.reason}</p>{/if}
  {#if action.status === 'failed' && action.diff}<p class="error">{action.result}</p>{/if}
  {#if action.diff}
    <details open={pending}>
      <summary>Changes</summary>
      <DiffView diff={action.diff} />
    </details>
  {:else if action.result}
    <details open={action.type === 'run_command'}>
      <summary>Result</summary>
      <pre class="code">{action.result}</pre>
    </details>
  {/if}
  {#if pending}
    <div class="actions">
      <button class="primary" disabled={busy} onclick={onapprove}>
        {action.type === 'run_command' ? 'Run command' : 'Apply'}
      </button>
      <button disabled={busy} onclick={() => onreject(reason)}>Reject</button>
      <input bind:value={reason} class="reason" placeholder="Reason for rejecting (optional)" aria-label="Reason for rejecting" />
    </div>
  {/if}
  {#if canUndo}<button disabled={busy} onclick={onundo}>Undo</button>{/if}
</div>
