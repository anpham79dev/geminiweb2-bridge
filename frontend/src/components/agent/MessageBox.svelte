<script lang="ts">
  let { busy, extra, onsend }: { busy: boolean; extra: boolean; onsend: (text: string) => void } = $props()
  let text = $state('')

  function send(event: SubmitEvent) {
    event.preventDefault()
    onsend(text.trim())
    text = ''
  }
</script>

<form class="card" onsubmit={send}>
  <label>
    {extra ? 'Add instructions before sending' : 'Send a follow-up'}
    <textarea bind:value={text} rows="2" required></textarea>
  </label>
  <button disabled={busy || !text.trim()}>{extra ? 'Add to prompt' : 'Send'}</button>
</form>
