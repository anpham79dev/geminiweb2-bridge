import { api, type ProjectDetail, type Version } from '../api'

const POLL_MS = 2000
const RETRY_MS = 5000
const CONCEPT_STATUSES = ['draft', 'waiting_concept_approval']
const CLOSED_STATUSES = ['completed', 'cancelled']

/** State of one project, refreshed automatically while Blender is building. Call stop() when leaving the page. */
export class ProjectState {
  readonly id: number
  project = $state.raw<ProjectDetail | null>(null)
  selectedId = $state<number | null>(null)
  error = $state('')
  models = $derived.by(() => this.project?.versions.filter((v) => v.kind === 'model') ?? [])
  selected = $derived.by<Version | null>(() => this.models.find((v) => v.id === this.selectedId) ?? null)
  building = $derived.by(() => this.project?.status === 'model_processing')
  closed = $derived.by(() => CLOSED_STATUSES.includes(this.project?.status ?? ''))
  conceptDone = $derived.by(() => !CONCEPT_STATUSES.includes(this.project?.status ?? 'draft'))
  editable = $derived.by(() => !this.closed && !this.building)
  private timer: number | undefined
  private alive = true

  constructor(id: number) {
    this.id = id
    this.refresh()
  }

  update = (next: ProjectDetail) => {
    if (!this.alive) return
    const previousLast = this.models.at(-1)?.id
    this.project = next
    const last = this.models.at(-1)
    // Switch to a new version when there is one, otherwise keep the user's selection
    if (last && (last.id !== previousLast || !this.selected)) this.selectedId = last.id
    this.schedule(POLL_MS)
  }

  run = async (action: () => Promise<ProjectDetail>) => {
    this.error = ''
    try {
      this.update(await action())
    } catch (e) {
      this.error = (e as Error).message
    }
  }

  stop = () => {
    this.alive = false
    clearTimeout(this.timer)
  }

  private refresh = async () => {
    try {
      const next = await api.project(this.id)
      this.error = ''
      this.update(next)
    } catch (e) {
      this.error = (e as Error).message
      this.schedule(RETRY_MS)
    }
  }

  private schedule(delay: number) {
    clearTimeout(this.timer)
    if (this.alive && this.building) this.timer = window.setTimeout(this.refresh, delay)
  }
}
