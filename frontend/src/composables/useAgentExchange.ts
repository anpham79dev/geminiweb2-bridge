import { ref, watch } from 'vue'
import { ApiError } from '../api'
import { agentApi, type AgentSessionDetail } from '../api/agent'
import { useClipboard } from './useClipboard'

/** One exchange with Gemini web: copy the prompt out, paste the reply back. */
export function useAgentExchange(session: () => AgentSessionDetail, onUpdated: (s: AgentSessionDetail) => void) {
  const fresh = ref(false)
  const prompt = ref('')
  const reply = ref('')
  const error = ref('')
  const repairPrompt = ref('')
  const busy = ref(false)
  const { message, copy } = useClipboard()

  async function attempt(action: () => Promise<void>) {
    busy.value = true
    error.value = repairPrompt.value = ''
    try {
      await action()
    } catch (e) {
      error.value = (e as Error).message
      repairPrompt.value = e instanceof ApiError ? e.repairPrompt : ''
    } finally {
      busy.value = false
    }
  }

  const copyPrompt = () =>
    attempt(async () => {
      prompt.value = (await agentApi.prompt(session().id, fresh.value)).text
      await copy(prompt.value, 'Copied, now paste into Gemini')
    })

  const submit = () =>
    attempt(async () => {
      const updated = await agentApi.reply(session().id, reply.value)
      reply.value = ''
      fresh.value = false
      onUpdated(updated)
    })

  // The old prompt is stale once the content to send changes
  watch([() => session().turns.length, () => session().turns.at(-1)?.user_message, () => session().mode, fresh], () => {
    prompt.value = message.value = ''
  })

  return { fresh, prompt, reply, error, repairPrompt, busy, message, copy, copyPrompt, submit }
}
