<script setup lang="ts">
import type { Report, Step } from '../../api'

defineProps<{ report: Report; issues: Step['issues'] }>()
</script>

<template>
  <section class="card">
    <h2>Checks</h2>
    <p>
      {{ report.metrics.size.map((n) => n.toFixed(3)).join(' × ') }} m,
      {{ report.metrics.triangles.toLocaleString('en') }} triangles
    </p>
    <p v-if="!report.findings.length" class="ok">No problems found.</p>
    <ul v-else>
      <li v-for="(finding, i) in report.findings" :key="i" :class="finding.level">{{ finding.message }}</li>
    </ul>
    <template v-if="issues.length">
      <h3>Gemini's comments</h3>
      <ul>
        <li v-for="(issue, i) in issues" :key="i">
          <strong>{{ issue.part_id || 'Overall' }}:</strong> {{ issue.problem }} {{ issue.fix }}
        </li>
      </ul>
    </template>
  </section>
</template>
