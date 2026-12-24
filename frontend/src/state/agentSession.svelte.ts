import { agentApi, type AgentSessionDetail } from '../api/agent'
import { FILE_CHANGES } from '../constants'
import { notify } from '../notify'
import { Action } from './action.svelte'

const POLL_MS = 2000

/** One coding session. Create a new instance for another id. */
export class AgentSessionState {
  readonly id: number
  readonly action = new Action()
  session = $state.raw<AgentSessionDetail | null>(null)
  pendingChanges = $derived.by(
    () => this.session?.turns.at(-1)?.actions.filter((a) => a.status === 'pending' && FILE_CHANGES.includes(a.type)) ?? [],
  )

  running = $derived(this.session?.state === 'running')

  constructor(id: number) {
    this.id = id
    this.change(() => agentApi.session(id))
    $effect(() => {
      if (!this.running) return
      const timer = setInterval(this.poll, POLL_MS)
      return () => clearInterval(timer)
    })
  }

  /** Not run as an action, which would disable the buttons every time. A failed poll is simply repeated. */
  private poll = async () => {
    const next = await agentApi.session(this.id).catch(() => null)
    if (!next) return
    if (this.running && next.state !== 'running') notify(next)
    this.update(next)
  }

  update = (next: AgentSessionDetail) => {
    this.session = next
  }

  change = (action: () => Promise<AgentSessionDetail>) => this.action.run(async () => this.update(await action()))
}
