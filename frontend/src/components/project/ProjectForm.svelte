<script lang="ts">
  import { api, type Project } from '../../api'
  import { Action } from '../../state/action.svelte'
  import ErrorText from '../ErrorText.svelte'

  let { oncreated }: { oncreated: (project: Project) => void } = $props()
  const action = new Action()
  let name = $state('')
  let prompt = $state('')
  let kind = $state<Project['kind']>('hard')

  function create(event: SubmitEvent) {
    event.preventDefault()
    const body = { name: name.trim(), prompt: prompt.trim(), kind }
    action.run(async () => oncreated(await api.createProject(body)))
  }
</script>

<form class="card" onsubmit={create}>
  <h2>New model</h2>
  <label>Name<input bind:value={name} required maxlength="120" placeholder="Upholstered wooden chair" /></label>
  <label>
    Requirements
    <textarea
      bind:value={prompt}
      required
      rows="5"
      maxlength="5000"
      placeholder="Oak dining chair, curved tapered legs, beige fabric cushion, 85 cm high, 48 cm wide"
    ></textarea>
  </label>
  <label>
    Type
    <select bind:value={kind}>
      <option value="hard">Hard surface: Gemini describes, Blender builds</option>
      <option value="organic">Organic: upload a GLB from Tripo or Hunyuan</option>
    </select>
  </label>
  <button class="primary" disabled={action.busy}>Create</button>
  <ErrorText message={action.error} />
</form>
