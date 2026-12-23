import { computed, ref, watch } from 'vue'
import { api, ApiError, type ProjectDetail, type PromptBundle, type PromptKind, type Version } from '../api'
import { useClipboard } from './useClipboard'

/** One manual paste turn: pick the turn type, create the prompt, submit the reply. */
export function useGeminiTurn(
  project: () => ProjectDetail,
  version: () => Version | null,
  onUpdated: (project: ProjectDetail) => void,
) {
  const kind = ref<PromptKind>('initial')
  const note = ref('')
  const reply = ref('')
  const bundle = ref<PromptBundle | null>(null)
  const error = ref('')
  const repairPrompt = ref('')
  const busy = ref(false)
  const { message, copy } = useClipboard()

  const canCritic = computed(() => version()?.status === 'ready')
  const canRevise = computed(() => canCritic.value && version()?.scene != null)
  const baseId = computed(() => (kind.value === 'initial' ? null : (version()?.id ?? null)))

  function resetKind() {
    kind.value = canRevise.value ? 'revision' : 'initial'
  }

  function clearPrompt() {
    bundle.value = null
    message.value = ''
  }

  function showError(e: unknown) {
    error.value = (e as Error).message
    repairPrompt.value = e instanceof ApiError ? e.repairPrompt : ''
  }

  async function makePrompt() {
    error.value = ''
    try {
      bundle.value = await api.prompt(project().id, kind.value, baseId.value, note.value)
      await copy(bundle.value.text, 'Prompt copied')
    } catch (e) {
      showError(e)
    }
  }

  async function submit() {
    busy.value = true
    error.value = repairPrompt.value = ''
    try {
      const updated = await api.reply(project().id, kind.value, baseId.value, reply.value)
      reply.value = note.value = ''
      onUpdated(updated)
      resetKind()
    } catch (e) {
      showError(e)
    } finally {
      busy.value = false
    }
  }

  watch([() => version()?.id, () => version()?.status], resetKind, { immediate: true })
  // The old prompt is stale once its inputs change
  watch([kind, note, baseId, () => project().stage, () => project().locked_parts.join()], clearPrompt)

  return { kind, note, reply, bundle, error, repairPrompt, busy, message, canRevise, canCritic, copy, makePrompt, submit }
}
