<script setup lang="ts">
import type { Stage } from '../../api'
import { STAGES } from '../../constants'

defineProps<{ stage: Stage; disabled: boolean }>()
defineEmits<{ change: [stage: Stage] }>()
</script>

<template>
  <div class="tabs">
    <button
      v-for="(item, index) in STAGES"
      :key="item.id"
      :class="{ active: stage === item.id }"
      :aria-pressed="stage === item.id"
      :disabled="disabled"
      @click="$emit('change', item.id)"
    >
      {{ index + 1 }}. {{ item.label }}
    </button>
  </div>
</template>
