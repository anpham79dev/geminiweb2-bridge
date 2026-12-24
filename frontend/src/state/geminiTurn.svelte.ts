import { untrack } from 'svelte'
import { api, type ProjectDetail, type PromptBundle, type PromptKind, type Version } from '../api'
import { Attempt } from './attempt.svelte'
import { Clipboard } from './clipboard.svelte'

interface Source {
  project: () => ProjectDetail
  version: () => Version | null
  onUpdated: (project: ProjectDetail) => void
}

/** One manual paste turn: pick the turn type, create the prompt, submit the reply. */
export class GeminiTurn {
  readonly attempt = new Attempt()
  readonly clipboard = new Clipboard()
  kind = $state<PromptKind>('initial')
  note = $state('')
  reply = $state('')
  bundle = $state.raw<PromptBundle | null>(null)
  canCritic = $derived.by(() => this.source.version()?.status === 'ready')
  canRevise = $derived.by(() => this.canCritic && this.source.version()?.scene != null)
  private readonly source: Source
  private readonly baseId = $derived.by(() => (this.kind === 'initial' ? null : (this.source.version()?.id ?? null)))
  // Text keys, so that a refreshed project with the same values does not count as a change
  private readonly versionKey = $derived.by(() => {
    const version = this.source.version()
    return `${version?.id} ${version?.status}`
  })
  private readonly inputs = $derived.by(() => {
    const { stage, locked_parts } = this.source.project()
    return JSON.stringify([this.kind, this.note, this.baseId, stage, locked_parts])
  })

  constructor(source: Source) {
    this.source = source
    $effect.pre(() => {
      void this.versionKey
      untrack(this.resetKind)
    })
    // The old prompt is stale once its inputs change
    $effect(() => {
      void this.inputs
      this.bundle = null
      this.clipboard.message = ''
    })
  }

  makePrompt = () =>
    this.attempt.run(async () => {
      this.bundle = await api.prompt(this.source.project().id, this.kind, this.baseId, this.note)
      await this.clipboard.copy(this.bundle.text, 'Prompt copied')
    })

  submit = () =>
    this.attempt.run(async () => {
      const updated = await api.reply(this.source.project().id, this.kind, this.baseId, this.reply)
      this.reply = this.note = ''
      this.source.onUpdated(updated)
      this.resetKind()
    })

  private resetKind = () => {
    this.kind = this.canRevise ? 'revision' : 'initial'
  }
}
