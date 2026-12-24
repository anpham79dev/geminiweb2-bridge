<script lang="ts">
  interface Props {
    partIds: string[]
    locked: string[]
    disabled: boolean
    onchange: (locked: string[]) => void
  }
  let { partIds, locked, disabled, onchange }: Props = $props()

  const toggle = (id: string) => onchange(locked.includes(id) ? locked.filter((x) => x !== id) : [...locked, id])
</script>

<section class="card">
  <h2>Lock finished parts</h2>
  <p class="muted">Gemini cannot change locked parts.</p>
  <div class="chips">
    {#each partIds as id (id)}
      <label><input type="checkbox" checked={locked.includes(id)} {disabled} onchange={() => toggle(id)} /> {id}</label>
    {/each}
  </div>
</section>
