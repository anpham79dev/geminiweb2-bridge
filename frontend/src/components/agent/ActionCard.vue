<script setup lang="ts">
import { computed, ref } from 'vue'
import type { AgentAction } from '../../api/agent'
import { ACTION_LABEL, ACTION_STATUS_LABEL } from '../../constants'
import DiffView from './DiffView.vue'

const props = defineProps<{ action: AgentAction; busy: boolean }>()
defineEmits<{ approve: []; reject: [reason: string]; undo: [] }>()

const reason = ref('')
const pending = computed(() => props.action.status === 'pending')
const target = computed(() => props.action.payload.path ?? props.action.payload.command ?? props.action.payload.text)
const canUndo = computed(() => props.action.status === 'done' && !!props.action.diff)
</script>

<template>
  <div class="action" :class="`action-${action.status}`">
    <div class="action-head">
      <span>{{ ACTION_LABEL[action.type] }}</span>
      <code>{{ target }}</code>
      <span class="tag">{{ ACTION_STATUS_LABEL[action.status] }}</span>
    </div>
    <p v-if="action.payload.reason" class="muted">{{ action.payload.reason }}</p>
    <p v-if="action.status === 'failed' && action.diff" class="error">{{ action.result }}</p>
    <details v-if="action.diff" :open="pending">
      <summary>Changes</summary>
      <DiffView :diff="action.diff" />
    </details>
    <details v-else-if="action.result" :open="action.type === 'run_command'">
      <summary>Result</summary>
      <pre class="code">{{ action.result }}</pre>
    </details>
    <div v-if="pending" class="actions">
      <button class="primary" :disabled="busy" @click="$emit('approve')">
        {{ action.type === 'run_command' ? 'Run command' : 'Apply' }}
      </button>
      <button :disabled="busy" @click="$emit('reject', reason)">Reject</button>
      <input v-model="reason" class="reason" placeholder="Reason for rejecting (optional)" aria-label="Reason for rejecting" />
    </div>
    <button v-if="canUndo" :disabled="busy" @click="$emit('undo')">Undo</button>
  </div>
</template>
