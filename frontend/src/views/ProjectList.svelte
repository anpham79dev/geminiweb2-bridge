<script lang="ts">
  import { api, type Project } from '../api'
  import ErrorText from '../components/ErrorText.svelte'
  import ProjectForm from '../components/project/ProjectForm.svelte'
  import { STATUS_LABEL } from '../constants'
  import { router } from '../router.svelte'
  import { Action } from '../state/action.svelte'

  const action = new Action()
  let projects = $state.raw<Project[]>([])
  let loaded = $state(false)

  action.run(async () => {
    projects = await api.projects()
    loaded = true
  })
</script>

<div class="columns">
  <ProjectForm oncreated={(project) => router.go(`/projects/${project.id}`)} />
  <section class="card">
    <h2>Models</h2>
    <ErrorText message={action.error} />
    {#if loaded && !projects.length}<p class="muted">No models yet.</p>{/if}
    <ul class="plain">
      {#each projects as project (project.id)}
        <li>
          <a href="#/projects/{project.id}" class="row">
            <strong>{project.name}</strong>
            <span class="tag">{STATUS_LABEL[project.status]}</span>
          </a>
        </li>
      {/each}
    </ul>
  </section>
</div>
