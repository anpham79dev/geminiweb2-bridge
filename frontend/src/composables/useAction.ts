import { ref } from 'vue'

/** Runs an async action, tracking the busy state and error message. */
export function useAction() {
  const busy = ref(false)
  const error = ref('')

  async function run(action: () => Promise<void>) {
    if (busy.value) return
    busy.value = true
    error.value = ''
    try {
      await action()
    } catch (e) {
      error.value = (e as Error).message
    } finally {
      busy.value = false
    }
  }

  return { busy, error, run }
}
