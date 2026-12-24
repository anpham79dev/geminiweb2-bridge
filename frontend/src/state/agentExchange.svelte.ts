import { agentApi, type AgentSessionDetail } from '../api/agent'
import { Attempt } from './attempt.svelte'
import { Clipboard } from './clipboard.svelte'

/** One exchange with Gemini web: copy the prompt out, paste the reply back. */
export class AgentExchange {
  readonly attempt = new Attempt()
  readonly clipboard = new Clipboard()
  fresh = $state(false)
  prompt = $state('')
  reply = $state('')
  private readonly session: () => AgentSessionDetail
  private readonly onUpdated: (session: AgentSessionDetail) => void
  private readonly inputs = $derived.by(() => {
    const { turns, mode } = this.session()
    return JSON.stringify([turns.length, turns.at(-1)?.user_message, mode, this.fresh])
  })

  constructor(session: () => AgentSessionDetail, onUpdated: (session: AgentSessionDetail) => void) {
    this.session = session
    this.onUpdated = onUpdated
    // The old prompt is stale once the content to send changes
    $effect(() => {
      void this.inputs
      this.prompt = this.clipboard.message = ''
    })
  }

  copyPrompt = () =>
    this.attempt.run(async () => {
      this.prompt = (await agentApi.prompt(this.session().id, this.fresh)).text
      await this.clipboard.copy(this.prompt, 'Copied, now paste into Gemini')
    })

  submit = () =>
    this.attempt.run(async () => {
      const updated = await agentApi.reply(this.session().id, this.reply)
      this.reply = ''
      this.fresh = false
      this.onUpdated(updated)
    })
}
