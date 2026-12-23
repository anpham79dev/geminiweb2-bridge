<script setup lang="ts">
import { reactive } from 'vue'
import { agentApi, type AgentMode, type AgentSession } from '../../api/agent'
import { useAction } from '../../composables/useAction'

defineProps<{ recent: string[] }>()
const emit = defineEmits<{ created: [session: AgentSession] }>()
const { busy, error, run } = useAction()
const draft = reactive({ workspace: '', mode: 'edit' as AgentMode, message: '' })

const create = () => run(async () => emit('created', await agentApi.create(draft)))
</script>

<template>
  <form class="card" @submit.prevent="create">
    <h2>New task</h2>
    <label>
      Project folder
      <input v-model.trim="draft.workspace" required list="recent" placeholder="D:\Code\my-app" spellcheck="false" />
    </label>
    <datalist id="recent"><option v-for="path in recent" :key="path" :value="path" /></datalist>
    <label>
      Mode
      <select v-model="draft.mode">
        <option value="edit">Edit: read and edit code, run commands</option>
        <option value="ask">Ask: only read code and answer</option>
      </select>
    </label>
    <label>
      What do you want to do?
      <textarea v-model.trim="draft.message" required rows="5" placeholder="Add pagination to the product list API" />
    </label>
    <button class="primary" :disabled="busy">Start</button>
    <p v-if="error" class="error" role="alert">{{ error }}</p>
  </form>
</template>
