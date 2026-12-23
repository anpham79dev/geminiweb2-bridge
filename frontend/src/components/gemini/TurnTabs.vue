<script setup lang="ts">
import { computed } from 'vue'
import type { PromptKind } from '../../api'

const props = defineProps<{ canRevise: boolean; canCritic: boolean }>()
const kind = defineModel<PromptKind>({ required: true })

const options = computed<{ id: PromptKind; label: string; enabled: boolean }[]>(() => [
  { id: 'initial', label: 'First turn', enabled: true },
  { id: 'revision', label: 'Revision', enabled: props.canRevise },
  { id: 'critic', label: 'Score', enabled: props.canCritic },
])
</script>

<template>
  <div class="tabs">
    <button
      v-for="option in options"
      :key="option.id"
      :class="{ active: kind === option.id }"
      :aria-pressed="kind === option.id"
      :disabled="!option.enabled"
      @click="kind = option.id"
    >
      {{ option.label }}
    </button>
  </div>
</template>
