<script setup lang="ts">
import { computed } from 'vue'
import type { ProjectDetail, Version } from '../../api'
import CheckReport from './CheckReport.vue'
import ModelPreview from './ModelPreview.vue'
import PartLocks from './PartLocks.vue'
import RenderSheets from './RenderSheets.vue'

const props = defineProps<{ project: ProjectDetail; version: Version; editable: boolean }>()
defineEmits<{ approve: []; lock: [partIds: string[]] }>()

const candidates = computed(() => props.project.versions.filter((v) => v.kind === 'model' && v.status === 'ready'))
const partIds = computed(() => props.version.report?.metrics.parts.map((p) => p.id) ?? [])
const criticIssues = computed(() => {
  const steps = props.project.steps.filter((s) => s.kind === 'critic' && !s.error)
  return steps.filter((s) => s.base_version_id === props.version.id).at(-1)?.issues ?? []
})
</script>

<template>
  <p v-if="version.status === 'building'" class="card" role="status">Blender is building and rendering v{{ version.number }}…</p>
  <div v-else-if="version.status === 'failed'" class="card error">
    <strong>v{{ version.number }} build failed</strong>
    <pre>{{ version.error }}</pre>
  </div>
  <template v-else-if="version.report">
    <ModelPreview :version="version" :candidates="candidates" :can-approve="editable" @approve="$emit('approve')" />
    <CheckReport :report="version.report" :issues="criticIssues" />
    <PartLocks
      v-if="version.scene"
      :part-ids="partIds"
      :locked="project.locked_parts"
      :disabled="!editable"
      @change="$emit('lock', $event)"
    />
    <RenderSheets :version-id="version.id" :sheets="version.report.sheets" />
    <details v-if="version.scene" class="card">
      <summary>Scene JSON</summary>
      <pre class="code">{{ JSON.stringify(version.scene, null, 2) }}</pre>
    </details>
  </template>
</template>
