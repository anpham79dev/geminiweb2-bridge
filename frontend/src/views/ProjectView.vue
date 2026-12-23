<script setup lang="ts">
import { computed } from 'vue'
import { api } from '../api'
import GeminiPanel from '../components/gemini/GeminiPanel.vue'
import ModelPanel from '../components/model/ModelPanel.vue'
import VersionBar from '../components/model/VersionBar.vue'
import ConceptPanel from '../components/project/ConceptPanel.vue'
import GlbImport from '../components/project/GlbImport.vue'
import ProjectHeader from '../components/project/ProjectHeader.vue'
import StageTabs from '../components/project/StageTabs.vue'
import { useProject } from '../composables/useProject'

const props = defineProps<{ id: number }>()
const { project, models, selected, selectedId, building, closed, conceptDone, error, update, run } = useProject(
  () => props.id,
)
const editable = computed(() => !closed.value && !building.value)
</script>

<template>
  <p v-if="error" class="error" role="alert">{{ error }}</p>
  <template v-if="project">
    <ProjectHeader
      :project="project"
      :closed="closed"
      :building="building"
      @reopen="run(() => api.action(id, 'reopen'))"
      @cancel="run(() => api.action(id, 'cancel'))"
    />
    <StageTabs
      v-if="project.kind === 'hard'"
      :stage="project.stage"
      :disabled="!editable"
      @change="(stage) => run(() => api.patch(id, { stage }))"
    />
    <p v-if="project.stalled" class="banner">
      The last three turns brought no improvement. Go back to the best version, give more specific feedback or change stage.
    </p>

    <div class="workspace">
      <div>
        <ConceptPanel :project="project" @updated="update" />
        <template v-if="conceptDone && editable">
          <GeminiPanel v-if="project.kind === 'hard'" :project="project" :version="selected" @updated="update" />
          <GlbImport v-else :project="project" @updated="update" />
        </template>
      </div>
      <div>
        <VersionBar
          v-if="models.length"
          :versions="models"
          :selected-id="selectedId"
          :best-id="project.best_version_id"
          @select="selectedId = $event"
        />
        <ModelPanel
          v-if="selected"
          :project="project"
          :version="selected"
          :editable="editable"
          @approve="run(() => api.decide(id, selected!.id, true))"
          @lock="(locked_parts) => run(() => api.patch(id, { locked_parts }))"
        />
        <p v-else class="card muted">No model yet. Complete the step on the left to build the first version.</p>
      </div>
    </div>
  </template>
</template>
