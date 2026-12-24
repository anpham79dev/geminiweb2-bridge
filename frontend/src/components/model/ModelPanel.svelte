<script lang="ts">
  import type { ProjectDetail, Version } from '../../api'
  import CheckReport from './CheckReport.svelte'
  import ModelPreview from './ModelPreview.svelte'
  import PartLocks from './PartLocks.svelte'
  import RenderSheets from './RenderSheets.svelte'

  interface Props {
    project: ProjectDetail
    version: Version
    editable: boolean
    onapprove: () => void
    onlock: (partIds: string[]) => void
  }
  let { project, version, editable, onapprove, onlock }: Props = $props()

  const candidates = $derived(project.versions.filter((v) => v.kind === 'model' && v.status === 'ready'))
  const partIds = $derived(version.report?.metrics.parts.map((p) => p.id) ?? [])
  const criticIssues = $derived.by(() => {
    const steps = project.steps.filter((s) => s.kind === 'critic' && !s.error)
    return steps.filter((s) => s.base_version_id === version.id).at(-1)?.issues ?? []
  })
</script>

{#if version.status === 'building'}
  <p class="card" role="status">Blender is building and rendering v{version.number}…</p>
{:else if version.status === 'failed'}
  <div class="card error">
    <strong>v{version.number} build failed</strong>
    <pre>{version.error}</pre>
  </div>
{:else if version.report}
  <ModelPreview {version} {candidates} canApprove={editable} {onapprove} />
  <CheckReport report={version.report} issues={criticIssues} />
  {#if version.scene}
    <PartLocks {partIds} locked={project.locked_parts} disabled={!editable} onchange={onlock} />
  {/if}
  <RenderSheets versionId={version.id} sheets={version.report.sheets} />
  {#if version.scene}
    <details class="card">
      <summary>Scene JSON</summary>
      <pre class="code">{JSON.stringify(version.scene, null, 2)}</pre>
    </details>
  {/if}
{/if}
