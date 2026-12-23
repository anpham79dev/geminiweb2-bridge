import { computed, onBeforeUnmount, ref, watch } from 'vue'
import { api, type ProjectDetail, type Version } from '../api'

const POLL_MS = 2000
const RETRY_MS = 5000
const CONCEPT_STATUSES = ['draft', 'waiting_concept_approval']
const CLOSED_STATUSES = ['completed', 'cancelled']

/** State of one project, refreshed automatically while Blender is building. */
export function useProject(id: () => number) {
  const project = ref<ProjectDetail | null>(null)
  const selectedId = ref<number | null>(null)
  const error = ref('')
  let timer: number | undefined
  let alive = true

  const models = computed(() => project.value?.versions.filter((v) => v.kind === 'model') ?? [])
  const selected = computed<Version | null>(() => models.value.find((v) => v.id === selectedId.value) ?? null)
  const building = computed(() => project.value?.status === 'model_processing')
  const closed = computed(() => CLOSED_STATUSES.includes(project.value?.status ?? ''))
  const conceptDone = computed(() => !CONCEPT_STATUSES.includes(project.value?.status ?? 'draft'))

  function schedule(delay: number) {
    clearTimeout(timer)
    if (alive && building.value) timer = window.setTimeout(refresh, delay)
  }

  function update(next: ProjectDetail) {
    if (!alive || next.id !== id()) return
    const previousLast = models.value.at(-1)?.id
    project.value = next
    const last = models.value.at(-1)
    // Switch to a new version when there is one, otherwise keep the user's selection
    if (last && (last.id !== previousLast || !selected.value)) selectedId.value = last.id
    schedule(POLL_MS)
  }

  async function refresh() {
    try {
      const next = await api.project(id())
      error.value = ''
      update(next)
    } catch (e) {
      error.value = (e as Error).message
      schedule(RETRY_MS)
    }
  }

  async function run(action: () => Promise<ProjectDetail>) {
    error.value = ''
    try {
      update(await action())
    } catch (e) {
      error.value = (e as Error).message
    }
  }

  function reset() {
    clearTimeout(timer)
    project.value = null
    selectedId.value = null
    refresh()
  }

  watch(id, reset, { immediate: true })
  onBeforeUnmount(() => {
    alive = false
    clearTimeout(timer)
  })

  return { project, models, selected, selectedId, building, closed, conceptDone, error, update, run }
}
