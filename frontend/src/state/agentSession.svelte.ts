import { agentApi, type AgentSessionDetail } from '../api/agent'
import { Action } from './action.svelte'

const CHANGES = ['edit_file', 'create_file', 'delete_file']

/** One coding session. Create a new instance for another id. */
export class AgentSessionState {
  readonly id: number
  readonly action = new Action()
  session = $state.raw<AgentSessionDetail | null>(null)
  pendingChanges = $derived.by(
    () => this.session?.turns.at(-1)?.actions.filter((a) => a.status === 'pending' && CHANGES.includes(a.type)) ?? [],
  )

  constructor(id: number) {
    this.id = id
    this.change(() => agentApi.session(id))
  }

  update = (next: AgentSessionDetail) => {
    this.session = next
  }

  change = (action: () => Promise<AgentSessionDetail>) => this.action.run(async () => this.update(await action()))
}
