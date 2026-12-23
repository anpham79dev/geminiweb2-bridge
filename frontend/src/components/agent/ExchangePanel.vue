<script setup lang="ts">
import type { AgentSessionDetail } from '../../api/agent'
import { useAgentExchange } from '../../composables/useAgentExchange'

const props = defineProps<{ session: AgentSessionDetail }>()
const emit = defineEmits<{ updated: [session: AgentSessionDetail] }>()
const { fresh, prompt, reply, error, repairPrompt, busy, message, copy, copyPrompt, submit } = useAgentExchange(
  () => props.session,
  (session) => emit('updated', session),
)
</script>

<template>
  <section class="card exchange">
    <h2>Send to Gemini</h2>
    <label v-if="session.turns.length > 1" class="inline">
      <input v-model="fresh" type="checkbox" /> I opened a new Gemini chat (resend the full context)
    </label>
    <div class="actions">
      <button class="primary" :disabled="busy" @click="copyPrompt">1. Copy prompt</button>
      <a class="button" href="https://gemini.google.com/app" target="_blank" rel="noopener">Open Gemini</a>
      <span class="muted" role="status">{{ message }}</span>
    </div>
    <details v-if="prompt">
      <summary>View prompt</summary>
      <textarea :value="prompt" readonly rows="12" class="code" aria-label="Prompt" />
    </details>
    <form @submit.prevent="submit">
      <label>2. Paste reply<textarea v-model="reply" rows="5" required class="code" /></label>
      <button class="primary" :disabled="busy || !reply.trim()">Submit reply</button>
    </form>
    <div v-if="error" class="error" role="alert">
      <pre>{{ error }}</pre>
      <button v-if="repairPrompt" @click="copy(repairPrompt, 'Fix request copied')">Copy fix request for Gemini</button>
    </div>
  </section>
</template>
