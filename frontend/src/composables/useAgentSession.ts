import { computed, ref, watch } from 'vue'
import { agentApi, type AgentSessionDetail } from '../api/agent'
import { useAction } from './useAction'

const CHANGES = ['edit_file', 'create_file', 'delete_file']

export function useAgentSession(id: () => number) {
  const session = ref<AgentSessionDetail | null>(null)
  const { busy, error, run } = useAction()

  const pendingChanges = computed(
    () => session.value?.turns.at(-1)?.actions.filter((a) => a.status === 'pending' && CHANGES.includes(a.type)) ?? [],
  )

  function update(next: AgentSessionDetail) {
    if (next.id === id()) session.value = next
  }

  const change = (action: () => Promise<AgentSessionDetail>) => run(async () => update(await action()))

  watch(
    id,
    () => {
      session.value = null
      change(() => agentApi.session(id()))
    },
    { immediate: true },
  )

  return { session, busy, error, pendingChanges, change, update }
}
