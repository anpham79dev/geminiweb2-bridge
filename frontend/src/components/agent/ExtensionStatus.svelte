<script lang="ts">
  import { autoApi } from '../../api/auto'

  const POLL_MS = 5000
  let online = $state<boolean | null>(null)

  $effect(() => {
    const check = async () => (online = (await autoApi.extension().catch(() => null))?.online ?? null)
    check()
    const timer = setInterval(check, POLL_MS)
    return () => clearInterval(timer)
  })
</script>

{#if online}
  <p class="ok">Chrome extension connected.</p>
{:else if online === false}
  <p class="warning">
    The Chrome extension is not connected. Install it from the <code>extension</code> folder (see README), choose the account in
    its popup and switch it on.
  </p>
{/if}
