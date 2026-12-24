<script lang="ts">
  import type { Report, Step } from '../../api'

  let { report, issues }: { report: Report; issues: Step['issues'] } = $props()
</script>

<section class="card">
  <h2>Checks</h2>
  <p>
    {report.metrics.size.map((n) => n.toFixed(3)).join(' × ')} m,
    {report.metrics.triangles.toLocaleString('en')} triangles
  </p>
  {#if report.findings.length}
    <ul>
      {#each report.findings as finding}<li class={finding.level}>{finding.message}</li>{/each}
    </ul>
  {:else}
    <p class="ok">No problems found.</p>
  {/if}
  {#if issues.length}
    <h3>Gemini's comments</h3>
    <ul>
      {#each issues as issue}
        <li><strong>{issue.part_id || 'Overall'}:</strong> {issue.problem} {issue.fix}</li>
      {/each}
    </ul>
  {/if}
</section>
