<script setup lang="ts">
import type { ProjectDetail } from '../../api'
import { STATUS_LABEL } from '../../constants'

defineProps<{ project: ProjectDetail; closed: boolean; building: boolean }>()
defineEmits<{ reopen: []; cancel: [] }>()
</script>

<template>
  <div class="heading">
    <div>
      <h1>{{ project.name }}</h1>
      <p class="muted">{{ project.prompt }}</p>
    </div>
    <span class="tag" role="status">{{ STATUS_LABEL[project.status] }}</span>
    <button v-if="closed" @click="$emit('reopen')">Reopen</button>
    <button v-else :disabled="building" @click="$emit('cancel')">Cancel</button>
  </div>
</template>
