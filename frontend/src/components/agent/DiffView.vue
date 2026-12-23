<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{ diff: string }>()

function kind(line: string, index: number) {
  if (index < 2) return 'diff-file'
  if (line.startsWith('@@')) return 'diff-hunk'
  if (line.startsWith('+')) return 'diff-add'
  return line.startsWith('-') ? 'diff-remove' : ''
}
const lines = computed(() => props.diff.split('\n').map((text, i) => ({ text, kind: kind(text, i) })))
</script>

<template>
  <pre class="diff"><span v-for="(line, i) in lines" :key="i" :class="line.kind">{{ line.text || ' ' }}</span></pre>
</template>
