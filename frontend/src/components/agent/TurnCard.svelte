<script lang="ts">
  import type { AgentTurn } from '../../api/agent'
  import ActionCard from './ActionCard.svelte'

  interface Props {
    turn: AgentTurn
    busy: boolean
    onapprove: (actionId: number) => void
    onreject: (actionId: number, reason: string) => void
    onundo: (actionId: number) => void
  }
  let { turn, busy, onapprove, onreject, onundo }: Props = $props()
</script>

{#if turn.user_message}<div class="bubble">{turn.user_message}</div>{/if}
{#if turn.reply_status}
  <article class="card">
    <h2>Gemini <span class="muted">turn {turn.number}</span></h2>
    <p class="message">{turn.reply_message}</p>
    {#if turn.plan.length}
      <details open>
        <summary>Plan</summary>
        <ol>
          {#each turn.plan as step}<li>{step}</li>{/each}
        </ol>
      </details>
    {/if}
    {#each turn.actions as action (action.id)}
      <ActionCard
        {action}
        {busy}
        onapprove={() => onapprove(action.id)}
        onreject={(reason) => onreject(action.id, reason)}
        onundo={() => onundo(action.id)}
      />
    {/each}
  </article>
{/if}
