<script setup lang="ts">
import type { ProjectDetail, Version } from '../../api'
import { useGeminiTurn } from '../../composables/useGeminiTurn'
import PromptAttachments from './PromptAttachments.vue'
import TurnTabs from './TurnTabs.vue'

const props = defineProps<{ project: ProjectDetail; version: Version | null }>()
const emit = defineEmits<{ updated: [project: ProjectDetail] }>()

const { kind, note, reply, bundle, error, repairPrompt, busy, message, canRevise, canCritic, copy, makePrompt, submit } =
  useGeminiTurn(
    () => props.project,
    () => props.version,
    (project) => emit('updated', project),
  )
</script>

<template>
  <section class="card">
    <h2>Gemini</h2>
    <TurnTabs v-model="kind" :can-revise="canRevise" :can-critic="canCritic" />
    <p v-if="kind === 'critic'" class="muted">Open a new chat so Gemini does not favor its own work.</p>
    <p v-else-if="kind === 'revision'" class="muted">Continue revising from v{{ version?.number }}.</p>

    <label v-if="kind !== 'critic'">
      Your feedback
      <textarea v-model="note" rows="2" maxlength="5000" placeholder="Tilt the backrest more, curve the rear legs more" />
    </label>
    <button class="primary" @click="makePrompt">1. Create and copy prompt</button>
    <span class="muted" role="status"> {{ message }}</span>

    <template v-if="bundle">
      <details>
        <summary>View prompt</summary>
        <textarea :value="bundle.text" readonly rows="10" class="code" aria-label="Prompt" />
      </details>
      <PromptAttachments v-if="bundle.attachments.length" :attachments="bundle.attachments" />
    </template>

    <form @submit.prevent="submit">
      <label>
        {{ bundle?.attachments.length ? '3' : '2' }}. Paste Gemini's reply
        <textarea v-model="reply" rows="6" required class="code" />
      </label>
      <button class="primary" :disabled="busy || !reply.trim()">
        {{ kind === 'critic' ? 'Save score' : 'Check and build' }}
      </button>
    </form>

    <div v-if="error" class="error" role="alert">
      <pre>{{ error }}</pre>
      <template v-if="repairPrompt">
        <button @click="copy(repairPrompt, 'Fix request copied')">Copy fix request for Gemini</button>
        <details>
          <summary>View request</summary>
          <pre class="code">{{ repairPrompt }}</pre>
        </details>
      </template>
    </div>
  </section>
</template>
