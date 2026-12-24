import { ApiError } from '../api'

/** Runs an exchange with Gemini, keeping the error and the prompt that asks Gemini to fix it. */
export class Attempt {
  busy = $state(false)
  error = $state('')
  repairPrompt = $state('')

  run = async (action: () => Promise<void>) => {
    this.busy = true
    this.error = this.repairPrompt = ''
    try {
      await action()
    } catch (e) {
      this.error = (e as Error).message
      this.repairPrompt = e instanceof ApiError ? e.repairPrompt : ''
    } finally {
      this.busy = false
    }
  }
}
