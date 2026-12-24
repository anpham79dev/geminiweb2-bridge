<script lang="ts">
  import { agentApi, type AgentSession } from '../api/agent'
  import SessionForm from '../components/agent/SessionForm.svelte'
  import ErrorText from '../components/ErrorText.svelte'
  import { router } from '../router.svelte'
  import { Action } from '../state/action.svelte'

  const action = new Action()
  let sessions = $state.raw<AgentSession[]>([])
  let loaded = $state(false)
  const recent = $derived([...new Set(sessions.map((s) => s.workspace))])

  action.run(async () => {
    sessions = await agentApi.sessions()
    loaded = true
  })
</script>

<div class="columns">
  <SessionForm {recent} oncreated={(session) => router.go(`/sessions/${session.id}`)} />
  <section class="card">
    <h2>Sessions</h2>
    <ErrorText message={action.error} />
    {#if loaded && !sessions.length}<p class="muted">No sessions yet.</p>{/if}
    <ul class="plain">
      {#each sessions as session (session.id)}
        <li>
          <a href="#/sessions/{session.id}" class="row">
            <strong>{session.title}</strong>
            <span class="muted">{session.workspace}</span>
          </a>
        </li>
      {/each}
    </ul>
  </section>
</div>
