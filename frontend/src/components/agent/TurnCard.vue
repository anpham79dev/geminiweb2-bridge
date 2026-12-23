<script setup lang="ts">
import type { AgentTurn } from '../../api/agent'
import ActionCard from './ActionCard.vue'

defineProps<{ turn: AgentTurn; busy: boolean }>()
defineEmits<{ approve: [id: number]; reject: [id: number, reason: string]; undo: [id: number] }>()
</script>

<template>
  <div v-if="turn.user_message" class="bubble">{{ turn.user_message }}</div>
  <article v-if="turn.reply_status" class="card">
    <h2>Gemini <span class="muted">turn {{ turn.number }}</span></h2>
    <p class="message">{{ turn.reply_message }}</p>
    <details v-if="turn.plan.length" open>
      <summary>Plan</summary>
      <ol>
        <li v-for="(step, i) in turn.plan" :key="i">{{ step }}</li>
      </ol>
    </details>
    <ActionCard
      v-for="action in turn.actions"
      :key="action.id"
      :action="action"
      :busy="busy"
      @approve="$emit('approve', action.id)"
      @reject="$emit('reject', action.id, $event)"
      @undo="$emit('undo', action.id)"
    />
  </article>
</template>
