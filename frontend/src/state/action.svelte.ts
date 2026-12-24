/** Runs an async action, tracking the busy state and error message. */
export class Action {
  busy = $state(false)
  error = $state('')

  run = async (action: () => Promise<void>) => {
    if (this.busy) return
    this.busy = true
    this.error = ''
    try {
      await action()
    } catch (e) {
      this.error = (e as Error).message
    } finally {
      this.busy = false
    }
  }
}
