<script setup lang="ts">
import type { Version } from '../../api'

defineProps<{ versions: Version[]; selectedId: number | null; bestId: number | null }>()
defineEmits<{ select: [id: number] }>()

function summary(version: Version) {
  if (version.status === 'building') return 'building'
  if (version.status === 'failed') return 'failed'
  return version.critic_score === null ? `${version.score}` : `${version.score} / ${version.critic_score}`
}
</script>

<template>
  <section class="card">
    <div class="versions">
      <button
        v-for="v in versions"
        :key="v.id"
        :class="{ active: v.id === selectedId }"
        :aria-pressed="v.id === selectedId"
        @click="$emit('select', v.id)"
      >
        v{{ v.number }}
        <span v-if="v.id === bestId" title="Highest score">★</span>
        <span v-if="v.approved" title="Approved">✓</span>
        <small>{{ summary(v) }}</small>
      </button>
    </div>
    <p class="muted">Score from code checks / score from Gemini. ★ marks the highest score.</p>
  </section>
</template>
